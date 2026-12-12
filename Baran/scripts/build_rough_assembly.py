#!/usr/bin/env python3
"""
build_rough_assembly.py - rough "rain-soaked mystic Persian pop" assembly of Baran from free tools.

Inputs (run from the working folder that holds them):
  sep/inst.wav, sep/vocal.wav   instrumental + original vocal, split from the old mix with
                                 `audio-separator old_mix.wav -m UVR-MDX-NET-Inst_HQ_3.onnx`
  beats.npy                      beat times of the old mix (librosa.beat.beat_track)
  song_vpitch.npy                pitch track of sep/vocal.wav (50 fps) - used as the timing guide
  prepped/*.wav, phrases.json    tuned phrases from prep_vocals.py
  p_ney/p_santur/p_daf/p_drone   from persian_layers.py
Output: assembly_premaster.wav (+ stems/), then master with master_chain.py

Arrangement it builds (times are the new timeline):
  intro "rain hook"  rain + thunder, filtered beat opening up, drone, santur, ney call
  verse 1            new verse-1 take, every phrase snapped to where the original line sat
  build 1            2-bar riser, high-pass sweep, daf roll, half-beat drop-out, impact
  chorus 1           new chorus take (tuned), full beat
  soft chorus        chorus take again, distant/ethereal, ney answers in the gaps
  rain drop (break)  ney hook + daf + rain swell
  verse 2 (+8 bars)  beat extended by 8 bars so the extra verse-2 line fits
  build 2            bigger riser into the final chorus
  final chorus       chorus take + double-track + daf + wider/louder beat
  soft chorus/outro  ethereal vocal, ney closing phrase, rain fades out
"""
import json, numpy as np, soundfile as sf, scipy.signal as ss, pyloudnorm as pyln, librosa
from pedalboard import (Pedalboard, HighpassFilter, LowpassFilter, PeakFilter, HighShelfFilter, Compressor,
                        Reverb, Delay, Distortion, Gain)

SR = 44100
rng = np.random.default_rng(5)
bt = np.load("beats.npy"); BEAT = float(np.median(np.diff(bt)))
P = np.load("song_vpitch.npy"); FPS = 50
J = json.load(open("prepped/phrases.json"))


def rd(f):
    a, _ = sf.read(f, dtype="float32"); return a.T if a.ndim == 2 else np.stack([a, a])


def mono(f):
    a, _ = sf.read(f, dtype="float32"); return a.mean(1) if a.ndim == 2 else a


def st(m, pan=0.0):
    return np.stack([m * np.sqrt(1 - pan), m * np.sqrt(1 + pan)])


def ramp(n, a, b):
    return np.linspace(a, b, n, dtype="float32")


# ------------------------------------------------------------------ 1. extend the beat by 8 bars before the final chorus
K = int(np.argmin(np.abs(bt - (156.76 - 0.45))))          # beat where the old 3rd chorus starts
INS_BEATS = 32
t_k, t_src = bt[K], bt[K - INS_BEATS]
INS = t_k - t_src                                          # seconds inserted (~16.3 s)


def extend(x):
    """x: (ch, n) on the OLD timeline -> new timeline with bars [K-32, K) repeated at K (20 ms crossfades)."""
    a, b = int(t_src * SR), int(t_k * SR); f = int(0.02 * SR)
    head, block, tail = x[:, :b].copy(), x[:, a:b].copy(), x[:, b:].copy()
    def xf(u, v):
        u[:, -f:] = u[:, -f:] * ramp(f, 1, 0) + v[:, :f] * ramp(f, 0, 1); return np.concatenate([u, v[:, f:]], 1)
    return xf(xf(head, block), tail)


def T_new(t_old):
    return t_old if t_old < t_k else t_old + INS


inst = extend(rd("sep/inst.wav"))
N = inst.shape[1]; tt = np.arange(N) / SR


def mask(regs, fade=1.0):
    m = np.zeros(N, "float32")
    for a, b in regs:
        m = np.maximum(m, np.clip(np.minimum((tt - a) / fade + 1, (b - tt) / fade + 1), 0, 1))
    return m


CH1, SOFT1, BREAK, V2 = 58.8, 85.3, 111.2, 124.5
CH3 = T_new(156.4); SOFT2 = T_new(183.0); OUTRO = T_new(208.2)

# ------------------------------------------------------------------ 2. vocal: place tuned phrases on the guide
def pitch(x):
    y = librosa.resample(x, orig_sr=SR, target_sr=22050)
    f0, v, _ = librosa.pyin(y, fmin=80, fmax=900, sr=22050, frame_length=2048, hop_length=441)
    m = librosa.hz_to_midi(f0); m[~v] = np.nan; return m


def best_offset(q, t_guess, span):
    best = (-1.0, t_guess)
    for d in range(int(-span * FPS), int(span * FPS) + 1):
        s = int(t_guess * FPS) + d
        if s < 0:
            continue
        a = P[s:s + len(q)]; n = min(len(a), len(q)); ok = np.isfinite(a[:n]) & np.isfinite(q[:n])
        if ok.sum() < 15:
            continue
        diff = (a[:n][ok] - q[:n][ok] + 6) % 12 - 6
        sc = np.mean(np.abs(diff) < 0.5) * min(1, ok.sum() / (0.5 * len(q)))
        if sc > best[0]:
            best = (sc, s / FPS)
    return best


def split_long(x, max_len=8.5):
    """split a long phrase at its deepest pause in the middle third -> list of (offset_s, audio)"""
    if len(x) / SR <= max_len:
        return [(0.0, x)]
    hop = int(0.02 * SR)
    e = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    e = np.convolve(e, np.ones(8) / 8, "same"); n = len(e)
    k = n // 4 + int(np.argmin(e[n // 4: 3 * n // 4])); cut = k * hop
    return split_long(x[:cut], max_len) + [(cut / SR + o, y) for o, y in split_long(x[cut:], max_len)]


lead = np.zeros(N, "float32"); dbl = np.zeros(N, "float32"); soft = np.zeros(N, "float32")
placed = []


def put(buf, x, t):
    i = int(t * SR); n = min(len(x), N - i); buf[i:i + n] += x[:n]


def place_phrase(file, t_guess_old, span=1.0, not_before=0.0, not_after=1e9, buf=None, guide=True):
    x = mono("prepped/" + file)
    out = []
    for off, y in split_long(x):
        tg = t_guess_old + off
        if guide:
            sc, t_old = best_offset(pitch(y), tg, span)
        else:
            sc, t_old = 0.0, tg
        t_old = float(np.clip(t_old, not_before, not_after - len(y) / SR))
        put(buf if buf is not None else lead, y, T_new(t_old))
        not_before = t_old + len(y) / SR - 0.05
        out.append((file, round(T_new(t_old), 2), round(sc, 2)))
    placed.extend(out)
    return not_before


# verse 1 (guide positions found by matching melodies to the original vocal)
nb = 8.0
for f, g in zip([p["file"] for p in J["verse1"]], [9.28, 17.86, 26.34, 33.0, 36.58, 42.86, 47.86]):
    nb = place_phrase(f, g, 0.8, nb, CH1 + 0.35)
# verse 2: lines 1-4 on the original positions, the extra long line in the inserted 8 bars
v2 = [p["file"] for p in J["verse2"]]
nb = 122.0
for f, g in zip(v2[:4], [124.04, 132.32, 141.2, 149.32]):
    nb = place_phrase(f, g, 0.8, nb, t_k)
x5 = mono("prepped/" + v2[4]); t5 = t_k + 1.1                       # same spot in its block as line 3 had
put(lead, x5, t5); placed.append((v2[4], round(t5, 2), "in inserted bars"))
# verse2_p06 (2.8 s fragment) is left out: it would run into the final chorus - see guide


def chorus_at(t0_old, buf):
    """place the whole chorus take with its own internal timing at the best global offset, then nudge phrases"""
    full = mono("prepped/chorus_clean_full.wav")
    sc, t_take = best_offset(pitch(full), t0_old, 1.2)
    nbb = t_take
    for p in J["chorus"]:
        nbb = place_phrase(p["file"], t_take + p["start"], 0.35, nbb, 1e9, buf)
    return t_take


# chorus 1 is aligned on the guide; the later choruses are exact repeats of it in the original
# (offsets measured by matching the original vocal: +25.04 s, +97.68 s, +122.72 s), so reuse its timing.
n0 = len(placed)
chorus_at(59.0, lead)
ch1 = [(p[0], p[1]) for p in placed[n0:]]          # (file, new-time == old-time here, before the insert)
for delta, buf in [(25.04, soft), (97.68, lead), (122.72, soft)]:
    for f, t in ch1:
        y = mono("prepped/" + f); put(buf, y, T_new(t + delta)); placed.append((f, round(T_new(t + delta), 2), "repeat of chorus 1"))

# final chorus "double": two slowly modulated delays (ADT-style, 18-32 ms) -> width + thickness without phasing
a, b = int(CH3 * SR), int(SOFT2 * SR)
src = lead[a:b]; n = len(src); idx = np.arange(n)
for k, (base, depth, rate) in enumerate([(0.018, 0.004, 0.31), (0.026, 0.005, 0.23)]):
    dly = (base + depth * np.sin(2 * np.pi * rate * idx / SR + k)) * SR
    dbl_k = np.interp(idx - dly, idx, src, left=0.0).astype("float32")
    if k == 0: dblL = dbl_k
    else: dblR = dbl_k
dbl = np.zeros((2, N), "float32"); dbl[0, a:b] = dblL; dbl[1, a:b] = dblR

# ------------------------------------------------------------------ 3. vocal chain
def vchain(v):
    v = Pedalboard([HighpassFilter(90), PeakFilter(250, -2.0, 1.0), PeakFilter(500, -1.0, 1.2),
                    PeakFilter(3000, 3.0, 0.8), HighShelfFilter(8000, 5.0, 0.7)])(v[None], SR)[0]
    sos = ss.butter(4, [5000, 9500], "band", fs=SR, output="sos"); band = ss.sosfiltfilt(sos, v)   # de-esser
    env = np.sqrt(ss.sosfilt(ss.butter(2, 40, fs=SR, output="sos"), band ** 2).clip(0)) + 1e-9
    thr = np.percentile(env[env > 1e-5], 80); v = v - band + band * np.minimum(1, (thr / env) ** 0.7)
    v = Pedalboard([Compressor(-28, 3.5, 5, 90), Compressor(-14, 6, 1, 40)])(v[None], SR)[0]
    v = v + 0.10 * Pedalboard([HighpassFilter(900), Distortion(8), LowpassFilter(10000)])(v[None], SR)[0]
    return v.astype("float32")


L, S = vchain(lead), vchain(soft); D = np.stack([vchain(dbl[0]), vchain(dbl[1])])
plate = Pedalboard([HighpassFilter(300), Reverb(room_size=0.42, damping=0.6, wet_level=1, dry_level=0, width=0.9), LowpassFilter(8000)])
hall = Pedalboard([HighpassFilter(300), Reverb(room_size=0.93, damping=0.4, wet_level=1, dry_level=0, width=1), LowpassFilter(7000)])
dl = Pedalboard([HighpassFilter(500), LowpassFilter(4500)])(L[None], SR)[0]
throws = np.stack([Pedalboard([Delay(BEAT, 0.28, 1)])(dl[None], SR)[0], Pedalboard([Delay(BEAT * 1.5, 0.28, 1)])(dl[None], SR)[0]])
vocal = st(L) + 0.12 * plate(np.stack([L, L]), SR) + 0.07 * throws
vocal += st(S) * 1.0 + 0.45 * hall(np.stack([S, S]), SR)            # ethereal soft choruses
vocal += 0.32 * D + 0.10 * plate(D, SR)                                  # doubles sit -10 dB, panned hard L/R

# ------------------------------------------------------------------ 4. beat: intro filter, builds, drops, vocal pocket
M = (inst[0] + inst[1]) / 2; Sd = (inst[0] - inst[1]) / 2
venv = ss.sosfilt(ss.butter(1, 5, fs=SR, output="sos"), np.abs(L + S)); venv = np.clip(venv / np.percentile(venv, 97), 0, 1)
band = ss.sosfiltfilt(ss.butter(2, [900, 5000], "band", fs=SR, output="sos"), M)
M = M - band + band * (1 - 0.35 * venv)                                 # dynamic EQ: ~-3.5 dB in the vocal band while singing
M = Pedalboard([PeakFilter(2800, -1.5, 0.8)])(M[None], SR)[0]
beat = np.stack([M + Sd * 1.1, M - Sd * 1.1])
# intro: low-pass opening from 350 Hz to full over the first 9 s (block-wise filter sweep)
blk = int(0.05 * SR); out = beat.copy()
for i in range(0, int(9.3 * SR), blk):
    fc = 350 * (18000 / 350) ** ((i / SR) / 9.3) ** 2
    sos = ss.butter(2, min(fc, 18000), fs=SR, output="sos")
    out[:, i:i + blk] = ss.sosfilt(sos, beat[:, max(0, i - 4096):i + blk])[:, -blk:]
beat = out
builds = [(CH1, 8), (CH3, 16)]                                          # (downbeat, build length in beats)
riser = np.zeros(N, "float32"); impact = np.zeros(N, "float32"); roll = np.zeros(N, "float32")
for t_drop, nbeats in builds:
    t0 = t_drop - nbeats * BEAT; i0, i1 = int(t0 * SR), int(t_drop * SR)
    # high-pass sweep on the beat (20 Hz -> 600 Hz) + half-beat drop-out before the downbeat
    for i in range(i0, i1, blk):
        fc = 20 * (600 / 20) ** ((i - i0) / (i1 - i0)) ** 2
        beat[:, i:i + blk] = ss.sosfilt(ss.butter(2, fc, "high", fs=SR, output="sos"), beat[:, max(0, i - 4096):i + blk])[:, -blk:]
    g0 = int((t_drop - 0.5 * BEAT) * SR); beat[:, g0:i1] *= ramp(i1 - g0, 1, 0.05)
    # noise riser (band-pass sweeping up)
    n = i1 - i0; noise = rng.normal(0, 1, n).astype("float32"); r = np.zeros(n, "float32")
    for j in range(0, n, blk):
        fc = 300 * (9000 / 300) ** (j / n); lo, hi = fc * 0.7, min(fc * 1.4, 20000)
        r[j:j + blk] = ss.sosfilt(ss.butter(2, [lo, hi], "band", fs=SR, output="sos"), noise[max(0, j - 2048):j + blk])[-len(r[j:j + blk]):]
    riser[i0:i1] += r * ramp(n, 0, 1) ** 2
    # daf/snare-style roll: 8ths -> 16ths -> 32nds
    t = t0
    while t < t_drop - 0.02:
        pos = (t - t0) / (t_drop - t0); step = BEAT / (2 if pos < 0.5 else 4 if pos < 0.85 else 8)
        k = int(t * SR); m = int(0.08 * SR); e = np.exp(-np.arange(m) / SR / 0.02)
        hit = Pedalboard([HighpassFilter(700), LowpassFilter(6000)])(rng.normal(0, 1, m).astype("float32")[None], SR)[0] * e
        roll[k:k + m] += hit[: len(roll[k:k + m])] * (0.3 + 0.7 * pos); t += step
    # impact on the downbeat: sub boom + noise crash
    m = int(2.0 * SR); e = np.exp(-np.arange(m) / SR / 0.5); f = 55 * np.exp(-np.arange(m) / SR / 0.4) + 38
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * e
    crash = Pedalboard([HighpassFilter(3000)])(rng.normal(0, 1, m).astype("float32")[None], SR)[0] * np.exp(-np.arange(m) / SR / 0.7)
    impact[i1:i1 + m] += (boom + 0.25 * crash)[: len(impact[i1:i1 + m])]
beat *= (1 + 0.12 * mask([(CH3, SOFT2)], 0.3))                           # final chorus a touch bigger

# ------------------------------------------------------------------ 5. rain + thunder
def rain(n):
    w = rng.normal(0, 1, (2, n)).astype("float32")
    bed = Pedalboard([HighpassFilter(500), LowpassFilter(9000), PeakFilter(3000, 3, 0.7)])(w, SR)
    gust = 0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(rng.uniform(0.02, 0.08, n)) / SR)
    drops = np.zeros((2, n), "float32")
    for k in rng.integers(0, n - 2000, int(n / SR * 260)):
        m = rng.integers(200, 900); f = rng.uniform(1800, 6500); a = rng.uniform(0.2, 1) ** 2
        c = rng.integers(0, 2); drops[c, k:k + m] += a * np.sin(2 * np.pi * f * np.arange(m) / SR) * np.exp(-np.arange(m) / (m / 5))
    return 0.25 * bed * gust + 0.6 * drops


def thunder(n):
    t = np.arange(n) / SR; env = (1 - np.exp(-t / 0.4)) * np.exp(-t / 2.2)
    x = Pedalboard([LowpassFilter(160)])(rng.normal(0, 1, (2, n)).astype("float32"), SR)
    crack = Pedalboard([LowpassFilter(1500)])(rng.normal(0, 1, (2, n)).astype("float32"), SR) * np.exp(-t / 0.25)
    return (x * env * (0.8 + 0.4 * np.abs(np.sin(2 * np.pi * 1.3 * t))) + 0.15 * crack).astype("float32")


R = rain(N)
rain_lvl = (0.10 + 0.9 * mask([(0, 10.5), (BREAK, V2 + 0.5), (OUTRO, N / SR)], 2.0)
            + 0.35 * mask([(SOFT1, BREAK), (SOFT2, OUTRO)], 2.0))
R *= np.clip(rain_lvl, 0, 1) * (1 - 0.5 * venv)
TH = np.zeros((2, N), "float32")
for t0 in (0.3, BREAK - 0.2, OUTRO + 4):
    th = thunder(int(7 * SR)); i = int(t0 * SR); TH[:, i:i + th.shape[1]] += th[:, : N - i]

# ------------------------------------------------------------------ 6. Persian layers (rendered on the old grid -> extend)
duck = np.clip(1 - 0.7 * np.clip(venv * 1.6, 0, 1), 0.25, 1).astype("float32")
def layer(f):
    return extend(np.stack([mono(f)[: len(mono("sep/inst.wav"))]] * 2)[:, :])[0][:N]
ney = layer("p_ney.wav"); san = layer("p_santur.wav"); daf = layer("p_daf.wav"); drn = layer("p_drone.wav")
ney = Pedalboard([HighpassFilter(180), PeakFilter(500, -2, 1), PeakFilter(1500, 1.5, 1), HighShelfFilter(7000, 1.5, 0.7),
                  Compressor(-24, 2.5, 15, 200)])(ney[None], SR)[0] * duck
neyfx = st(ney) + 0.42 * hall(np.stack([ney, ney]), SR) + 0.15 * st(Pedalboard([Delay(BEAT * 1.5, 0.35, 1), HighpassFilter(400), LowpassFilter(3500)])(ney[None], SR)[0], 0.35)
san = Pedalboard([HighpassFilter(150), PeakFilter(3000, 2, 1), Compressor(-20, 2, 5, 120)])(san[None], SR)[0] * np.sqrt(duck)
d = int(0.012 * SR); santur = np.stack([san, np.roll(san, d)]); santur += 0.35 * Pedalboard([Reverb(room_size=0.8, wet_level=1, dry_level=0)])(santur, SR)
dafm = Pedalboard([HighpassFilter(55), Compressor(-18, 2, 3, 80)])(daf[None], SR)[0]
dafx = st(dafm, -0.25) + 0.18 * Pedalboard([Reverb(room_size=0.6, wet_level=1, dry_level=0)])(np.stack([dafm, dafm]), SR)
drone = Pedalboard([HighpassFilter(70), Reverb(room_size=0.9, wet_level=0.5, dry_level=0.7, width=1)])(np.stack([drn, np.roll(drn, 300)]), SR)
drone *= np.sqrt(duck)

# ------------------------------------------------------------------ 7. levels by loudness (vocal-dominant targets)
meter = pyln.Meter(SR)
def LU(x, a, b):
    return meter.integrated_loudness(x[:, int(a * SR):int(b * SR)].T)
def gain_to(x, ref, a, b, target):
    return 10 ** ((LU(ref, a, b) + target - LU(x, a, b)) / 20)
secs = [(0, 9.3, None), (9.3, CH1, (12, 56, 2.5)), (CH1, SOFT1, (60, 84, 2.5)), (SOFT1, BREAK, (86, 110, 0.5)),
        (BREAK, V2, None), (V2, CH3, (126, 170, 2.5)), (CH3, SOFT2, (CH3 + 1, SOFT2 - 1, 2.5)),
        (SOFT2, OUTRO, (SOFT2 + 1, OUTRO - 1, 0.5)), (OUTRO, N / SR, None)]
curve = np.zeros(N, "float32"); last = 0.0
for a, b, m in secs:
    if m:
        last = 20 * np.log10(gain_to(vocal, beat, m[0], m[1], m[2]))
    curve[int(a * SR):int(b * SR)] = last
curve = ss.sosfiltfilt(ss.butter(1, 0.5, fs=SR, output="sos"), curve)
vocal = vocal * 10 ** (curve / 20)
ref = LU(vocal, 60, 84)
def lvl(x, a, b, rel):
    return x * 10 ** ((ref + rel - LU(x, a, b)) / 20)
neyfx = lvl(neyfx, BREAK + 4, V2, -3.0); santur = lvl(santur, BREAK, V2, -13); dafx = lvl(dafx, CH3 + 1, SOFT2, -12)
drone = lvl(drone, 1, 9, -14); R = lvl(R, 1, 9, -12); TH = lvl(TH, 0.3, 6, -10)
riser = st(riser) * 10 ** ((ref - 6 - 20 * np.log10(np.sqrt(np.mean(riser[riser != 0] ** 2)) + 1e-9) + 3) / 20) * 0.5
riser *= 0.5; roll = st(roll, 0.2) * 0.07; impact = st(impact) * 0.3
dafx *= (1 - 0.37 * mask([(SOFT2, N / SR)], 1.0))                       # daf lighter in the last soft chorus

mix = beat + vocal + neyfx + santur + dafx + drone + R + TH + riser + roll + impact
sf.write("assembly_premaster.wav", mix.T, SR, subtype="FLOAT")
import os; os.makedirs("stems", exist_ok=True)
for nm, a in [("vocal", vocal), ("beat", beat), ("ney", neyfx), ("santur", santur), ("daf", dafx), ("drone", drone),
              ("rain_thunder", R + TH), ("fx_builds", riser + roll + impact)]:
    sf.write(f"stems/{nm}.wav", a.T, SR, subtype="PCM_24")
print(f"inserted {INS:.2f}s of beat at {t_k:.2f}s; new length {N / SR:.1f}s")
print("sections (new timeline): chorus1 %.1f | soft %.1f | break %.1f | verse2 %.1f | final chorus %.1f | soft2 %.1f | outro %.1f" % (CH1, SOFT1, BREAK, V2, CH3, SOFT2, OUTRO))
for p in placed:
    print("  placed", p)
