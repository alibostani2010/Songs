#!/usr/bin/env python3
"""
master_chain.py - free mastering chain (pip install numpy scipy soundfile pyloudnorm pedalboard)
  python3 master_chain.py TARGET_LUFS OUT.wav IN.wav       e.g.  python3 master_chain.py -14 master.wav premaster.wav
Chain: -8 dB headroom -> mid/side EQ (mid: 25 Hz HPF, tame 50 Hz boom, -1 dB 300 Hz mud, -1 dB 700 Hz box,
+0.8 dB 3.2 kHz presence, +2.5 dB air @10 kHz; side: everything below 150 Hz mono, -2.5 dB 250 Hz, +1.5 dB air)
-> glue compressor 1.8:1 -> 4x-oversampled limiter, iterated until integrated loudness = TARGET and true peak <= -1 dBTP.
"""
import sys
import numpy as np,soundfile as sf,pyloudnorm as pyln,scipy.signal as ss
from pedalboard import Pedalboard,HighpassFilter,PeakFilter,LowShelfFilter,HighShelfFilter,Compressor,Limiter,Gain
x,sr=sf.read(__import__('sys').argv[3] if len(__import__('sys').argv)>3 else sys.exit(__doc__),dtype='float32'); x=x*10**(-8/20)
M=(x[:,0]+x[:,1])/2; S=(x[:,0]-x[:,1])/2
# Mid (vocal + bass + kick): fix 50 Hz boom, clean mud, bring vocal forward
mid=Pedalboard([HighpassFilter(25),HighpassFilter(25),
  PeakFilter(50,-3.0,1.6),
  PeakFilter(300,-1.5,1.0),PeakFilter(700,-1.0,1.0),PeakFilter(3200,0.8,0.8),
  PeakFilter(6500,-0.8,3.0),  # gentle de-ess region guard
  HighShelfFilter(10000,2.5,0.7)])
# Side: wide content only above ~150 Hz (mono-compatible low end), less low-mid mud, a bit more air
sb,sa=ss.butter(4,150/(sr/2),'high')
side=Pedalboard([PeakFilter(250,-2.5,0.8),HighShelfFilter(4000,1.5,0.7)])
M=mid(M[None,:],sr)[0]; S=ss.sosfilt(ss.butter(4,150/(sr/2),'high',output='sos'),side(S[None,:],sr)[0]).astype('float32')
y=np.stack([M+S,M-S],1).T.astype('float32')
# Glue compression, then oversampled limiter
y=Pedalboard([Compressor(threshold_db=-20,ratio=1.8,attack_ms=30,release_ms=180)])(y,sr)
meter=pyln.Meter(sr); target=float(__import__('sys').argv[1]); out=__import__('sys').argv[2]
up=ss.resample_poly(y,4,1,axis=1).astype('float32')
drive=4.0;trim=-1.5
for _ in range(15):
  z=Pedalboard([Limiter(threshold_db=-drive,release_ms=120),Gain(trim)])(up,sr*4)
  d=ss.resample_poly(z,1,4,axis=1)
  tp=20*np.log10(np.abs(ss.resample_poly(d,4,1,axis=1)).max())
  L=meter.integrated_loudness(d.T); print(round(L,2),round(tp,2),round(drive,2),round(trim,2))
  ok_tp=tp<=-1.0
  if abs(target-L)<0.1 and ok_tp: break
  if not ok_tp: trim-=(tp+1.0)+0.05
  else: drive+=target-L
sf.write(out,d.T,sr,subtype='PCM_24'); print('LUFS',L)
