#!/usr/bin/env python3
"""
prep_vocals.py - clean, tune and cut raw vocal takes into phrases (free tools only).

What it does, per take:
  1. picks the cleanest channel (phone recordings are stereo with a small offset -> summing = dull, phasey)
  2. removes rumble + mains hum (100/200/300 Hz notches) and light broadband noise
  3. splits the take into sung phrases at the silences
  4. measures how far each phrase is from the song key (default G# Dorian / G# minor)
     and shifts it back in tune with Rubber Band (formants preserved), via FFmpeg
  5. writes one WAV per phrase + phrases.json (start, length, shift) for the arranger

Needs: python3, numpy, scipy, soundfile, librosa, and ffmpeg built with --enable-librubberband
  pip install numpy scipy soundfile librosa

Usage:
  python3 prep_vocals.py OUTDIR name1=take1.m4a name2=take2.m4a ...
  e.g. python3 prep_vocals.py prepped chorus="Baran chorus.m4a" verse1=v1.m4a verse2=v2.m4a
Options (env vars): KEY_PCS="8,10,11,1,3,5,6"  (pitch classes of the scale, default G# Dorian)
"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf, scipy.signal as ss, librosa

SR = 44100
SCALE = np.array([int(x) for x in os.environ.get("KEY_PCS", "8,10,11,1,3,5,6").split(",")])


def load_best_channel(path):
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", path, "-ar", str(SR), tmp], check=True)
    x, _ = sf.read(tmp, dtype="float32"); os.remove(tmp)
    if x.ndim == 1:
        return x
    hf = []
    for c in range(x.shape[1]):
        f, p = ss.welch(x[:, c], SR, nperseg=4096)
        hf.append(p[f > 3000].sum() / p.sum() * np.std(x[:, c]))
    return x[:, int(np.argmax(hf))]


def clean(x):
    x = ss.sosfiltfilt(ss.butter(2, 80, "high", fs=SR, output="sos"), x)
    for f0 in (100, 200, 300):                       # mains hum (50 Hz grid harmonics)
        b, a = ss.iirnotch(f0, 30, SR); x = ss.filtfilt(b, a, x)
    # gentle downward expander between phrases (keeps breaths, removes room/hum floor)
    env = np.sqrt(ss.sosfilt(ss.butter(2, 20, fs=SR, output="sos"), x ** 2).clip(1e-12))
    thr = 10 ** (-48 / 20)
    g = np.where(env < thr, (env / thr) ** 1.0, 1.0)
    g = ss.sosfiltfilt(ss.butter(1, 15, fs=SR, output="sos"), g)
    return (x * g).astype("float32")


def phrases(x, min_len=1.0, merge_gap=0.6):
    iv = librosa.effects.split(x, top_db=35, frame_length=2048, hop_length=512)
    out = []
    for a, b in iv:
        if out and a / SR - out[-1][1] < merge_gap:
            out[-1][1] = b / SR
        else:
            out.append([a / SR, b / SR])
    return [(max(0, a - 0.08), b + 0.15) for a, b in out if b - a >= min_len]


def key_shift(seg, center=0.0, span=1.5):
    """best shift (semitones) that puts the sung notes on the scale, searched in center +/- span"""
    y = librosa.resample(seg, orig_sr=SR, target_sr=22050)
    f0, v, _ = librosa.pyin(y, fmin=80, fmax=900, sr=22050, frame_length=2048, hop_length=256)
    m = librosa.hz_to_midi(f0[v])
    if len(m) < 20:
        return center, 0.0
    best = (0, center)
    for sh in np.arange(center - span, center + span + 1e-3, 0.05):
        d = (m + sh) % 12
        dist = np.min(np.abs(((d[:, None] - SCALE[None, :]) + 6) % 12 - 6), axis=1)
        sc = np.mean(dist < 0.3)
        if sc > best[0]:
            best = (sc, sh)
    return float(best[1]), float(best[0])


def rubberband(seg, semitones):
    if abs(semitones) < 0.08:
        return seg
    a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".wav")
    sf.write(a, seg, SR, subtype="FLOAT")
    ratio = 2 ** (semitones / 12)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a, "-af",
                    f"rubberband=pitch={ratio:.6f}:formant=preserved:pitchq=quality:transients=smooth", b], check=True)
    y, _ = sf.read(b, dtype="float32"); os.remove(a); os.remove(b)
    return y[: len(seg)] if len(y) >= len(seg) else np.pad(y, (0, len(seg) - len(y)))


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    report = {}
    for arg in sys.argv[2:]:
        name, path = arg.split("=", 1)
        x = clean(load_best_channel(path))
        sf.write(os.path.join(out, f"{name}_clean_full.wav"), x, SR, subtype="PCM_24")
        items = []
        ph = phrases(x)
        # whole-take offset first (robust), then allow only small drift per phrase -> no 2-semitone mode confusions
        g, _ = key_shift(np.concatenate([x[int(a * SR): int(b * SR)] for a, b in ph]), 0.0, 1.5)
        print(f"{name}: overall offset {g:+.2f} st")
        for k, (a, b) in enumerate(ph):
            seg = x[int(a * SR): int(b * SR)]
            sh, fit = key_shift(seg, g, 0.45)
            fixed = rubberband(seg, sh)
            fn = f"{name}_p{k + 1:02d}.wav"
            n = len(fixed); fade = int(0.01 * SR)
            fixed[:fade] *= np.linspace(0, 1, fade); fixed[-fade:] *= np.linspace(1, 0, fade)
            sf.write(os.path.join(out, fn), fixed, SR, subtype="PCM_24")
            items.append(dict(file=fn, start=round(a, 3), length=round(n / SR, 3), shift_semitones=round(sh, 2), scale_fit=round(fit, 2)))
            print(f"{name} phrase {k + 1}: {a:6.2f}s  len {n / SR:5.2f}s  shift {sh:+.2f} st  (fit {fit:.2f})")
        report[name] = items
    with open(os.path.join(out, "phrases.json"), "w") as f:
        json.dump(report, f, indent=1)


if __name__ == "__main__":
    main()
