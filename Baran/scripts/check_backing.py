#!/usr/bin/env python3
"""
check_backing.py - is this AI-generated backing track usable with the Baran vocals?
  python3 check_backing.py backing.wav [more.wav ...]
pip install numpy scipy soundfile librosa pyloudnorm

Reports, per file:
  tempo           must be ~117.5 BPM (the vocal takes were sung at 117-118); 115-120 can be stretched
  key fit         correlation with the G# minor key profile (G# Dorian/minor) (the key the vocals were tuned to), and
                  the best-fitting key if it is something else (then transpose the backing, not the voice)
  loudness / LRA  integrated LUFS and loudness range
  low end         % of energy below 60 Hz and 60-120 Hz (your first mix had 43% below 60 Hz = boomy)
  vocal band      how busy 1-5 kHz is in the centre: a crowded centre fights the lead vocal
  stereo          L/R correlation (0.3-0.8 healthy; <0.2 phasey; >0.9 narrow)
"""
import sys, numpy as np, soundfile as sf, scipy.signal as ss, librosa, pyloudnorm as pyln

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])   # Krumhansl key profiles
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
TARGET = 8                                                          # G#

for path in sys.argv[1:]:
    x, sr = sf.read(path, dtype='float32')
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    m = x.mean(1); s = (x[:, 0] - x[:, 1]) / 2
    y = librosa.resample(m, orig_sr=sr, target_sr=22050)
    tempo = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=22050, start_bpm=117)[0])[0])
    chroma = librosa.feature.chroma_cqt(y=librosa.effects.harmonic(y), sr=22050).mean(1)
    chroma = chroma / chroma.sum()
    fits = [(float(np.corrcoef(np.roll(MIN, k), chroma)[0, 1]), k, 'minor') for k in range(12)] + \
           [(float(np.corrcoef(np.roll(MAJ, k), chroma)[0, 1]), (k + 9) % 12, 'major(rel.)') for k in range(12)]
    best = max(fits); target = max(f for f in fits if f[1] == TARGET)   # relative major counts as the same key
    lufs = pyln.Meter(sr).integrated_loudness(x)
    f, p = ss.welch(m, sr, nperseg=8192); tot = p[f > 20].sum()
    sh = lambda a, b: 100 * p[(f >= a) & (f < b)].sum() / tot
    corr = np.corrcoef(x[:, 0], x[:, 1])[0, 1]
    print(f"\n== {path}")
    print(f"  tempo        {tempo:6.1f} BPM   {'OK' if abs(tempo - 117.45) < 1.5 else 'STRETCH/REGENERATE (vocals are at 117.45)'}")
    print(f"  key fit      G# minor/Dorian {target[0]:.2f}   best: {NAMES[best[1]]} minor {best[0]:.2f}"
          + ("   OK" if best[1] == TARGET or best[0] - target[0] < 0.05 else
             f"   -> transpose backing by {((TARGET - best[1] + 6) % 12) - 6:+d} semitones"))
    print(f"  loudness     {lufs:6.1f} LUFS")
    print(f"  low end      <60 Hz {sh(20, 60):4.1f}%   60-120 Hz {sh(60, 120):4.1f}%   (aim roughly 15-25% / 12-20%)")
    print(f"  vocal band   1-5 kHz share {sh(1000, 5000):4.1f}%  (lower = more room for the voice)")
    print(f"  stereo       L/R correlation {corr:.2f}")
