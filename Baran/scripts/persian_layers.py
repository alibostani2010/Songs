#!/usr/bin/env python3
"""
persian_layers.py - free, offline Persian colour layers rendered from a General-MIDI soundfont
(FluidR3_GM: `apt install fluid-soundfont-gm fluidsynth`; pip install pretty_midi pyfluidsynth pedalboard)

Renders on the SONG'S OWN BEAT GRID (beats.npy = beat times in seconds, e.g. from librosa.beat.beat_track):
  p_ney.wav     ney-style end-blown flute lead: breath noise, tekiyeh grace notes, slow vibrato,
                and a Shur-style koron turn (2nd degree ~3/4-tone above the tonic) on long G# cadences
  p_santur.wav  soft santur tremolo on chord dyads (intro / soft chorus / break)
  p_daf.wav     synthesised daf (frame drum body + ring jingles), Sufi 4/4 pattern, final choruses
  p_drone.wav   bowed open-fifth drone on G# (G#2-D#3-G#3) - the "mystic" bed for intro/break/outro
Melodies are written in G# Dorian against this song's A#m <-> G#m loop: change the note lists for another key.
"""
import numpy as np,pretty_midi as pm,soundfile as sf
from pedalboard import Pedalboard,HighpassFilter,LowpassFilter
rng=np.random.default_rng(11); SR=44100
bt=np.load('beats.npy'); idx=np.arange(len(bt)); T=lambda b: float(np.interp(b,idx,bt,left=bt[0]+(b)*0.5108))
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; PB=4096
N=int(234*SR)
R=lambda lst,b0:[(b0+n[0],)+tuple(n[1:]) for n in lst]
# ---- NEY (absolute beat numbers) ----
old=[(0.5,3,77,90,1),(3.5,.5,75,78,0),(4,.5,73,80,0),(4.5,3.5,70,92,1),(8,1,73,84,0),(9,3,75,92,2),
(12.5,.5,78,82,0),(13,1,80,92,0),(14,.25,78,80,0),(14.25,.25,80,84,0),(14.5,.5,78,82,0),(15,3,75,90,2),
(18,1,73,84,0),(19,.5,75,84,0),(19.5,.5,78,88,0),(20,4,80,100,2),
(24,.25,83,92,0),(24.25,.25,82,88,0),(24.5,.25,83,92,0),(24.75,.25,82,88,0),(25,1,80,98,0),(26,.5,78,88,0),(26.5,.5,75,86,0),(27,1,78,90,2),(28,4,75,94,0),
(33,.5,71,80,0),(33.5,.5,73,84,0),(34,2,75,90,2),(36,2,71,84,1),
(38.5,.5,73,84,0),(39,3,77,96,1),(42,.5,75,84,0),(42.5,.5,73,82,0),(43,4,70,92,1),
(47,.25,73,84,0),(47.25,.25,75,86,0),(47.5,.5,73,84,0),(48,1,70,86,0),(49,2,75,90,2),
(51,1,71,86,0),(52,.5,70,80,0),(52.5,.5,71,82,0),(53,4,68,92,2),
# new: break solo (116.5-124.9s) climbing then resolving into verse 2
(58.5,.5,73,86,0),(59,.5,75,90,0),(59.5,.5,77,94,0),(60,2.5,80,108,2),(62.5,.25,82,98,0),(62.75,.25,80,96,0),(63,1,77,98,0),(64,.5,75,90,0),(64.5,.5,73,88,0),(65,2,77,100,1),
(67,.5,75,90,0),(67.5,.5,73,88,0),(68,1.5,75,96,2),(69.5,.5,71,86,0),(70,.5,73,88,0),(70.5,.5,71,86,0),(71,3.6,68,94,2)]
intro=[(5.5,.5,70,80,0),(6,2,73,88,2),(8,3,75,96,2),(11,.5,73,84,0),(11.5,.5,71,82,0),(12,1,73,88,0),(13,2.8,68,90,2)]
outro=[(398,3,77,96,1),(401,.5,75,84,0),(401.5,.5,73,82,0),(402,3,70,92,1),(405,.5,71,82,0),(405.5,.5,73,84,0),(406,2,75,92,2),
(408,.25,77,88,0),(408.25,.25,75,86,0),(408.5,.5,73,84,0),(409,3,70,90,0),(412.5,.5,73,84,0),(413,3,77,98,1),(416,.5,75,86,0),(416.5,.5,73,84,0),(417,2,71,86,0),(419,5,68,92,2)]
ney=R(old,161)+intro+outro
m=pm.PrettyMIDI(); ins=pm.Instrument(program=77); env=np.zeros(N,'float32')
for b,d,p,v,gr in ney:
    s=T(b)+rng.normal(0,0.012); e=T(b+d)-0.04; L=e-s
    ins.notes.append(pm.Note(velocity=v,pitch=p,start=s,end=e))
    for t in np.arange(s,e,0.01):
        r=t-s; pb=0.0
        if gr: pb+=gr*PB*(1.0 if r<0.07 else max(0,1-(r-0.07)/0.03))
        if p%12==8 and d>=2.5 and 0.35<r<0.75:      # Shur colour: dip up to the koron 2nd (+1.35 st) and back
            pb+=1.35*PB*np.sin(np.pi*(r-0.35)/0.4)**2
        if L>0.8 and r>0.45: pb+=0.16*PB*min(1,(r-0.45)/0.5)*np.sin(2*np.pi*4.6*r)
        ins.pitch_bends.append(pm.PitchBend(int(np.clip(pb,-8191,8191)),t))
        ex=0.55+0.45*np.sin(np.pi*min(r/L,1))**0.6 if L>0.6 else 0.85
        ins.control_changes.append(pm.ControlChange(11,int(127*ex),t))
    ins.pitch_bends.append(pm.PitchBend(0,e+0.005))
    i0,i1=int(s*SR),int(e*SR); n=i1-i0; tt=np.arange(n)/SR
    env[i0:i1]+=(0.35*np.exp(-tt/0.06)+0.12*np.sin(np.pi*tt/(n/SR))).astype('float32')*v/100
m.instruments.append(ins); a=m.fluidsynth(fs=SR,sf2_path=SF)[:N]; a=np.pad(a,(0,N-len(a)))
nz=Pedalboard([HighpassFilter(1200),LowpassFilter(6000)])((rng.normal(0,1,N).astype('float32')*env)[None],SR)[0]
a=a/np.abs(a).max()+0.10*nz/np.abs(nz).max(); sf.write('p_ney.wav',a,SR)
# ---- SANTUR ----
ch=[(0,8,(58,65)),(8,16,(56,63)),(161,169,(58,65)),(169,179,(56,63)),(179,185,(54,61)),(185,199,(56,63)),(199,212,(58,65)),(212,220,(56,63)),(220,228,(58,65)),(228,236,(56,63))]
m2=pm.PrettyMIDI(); s2=pm.Instrument(program=15)
for c0,c1,(lo,hi) in ch:
    pat=[lo+12,hi+12,lo+24,hi+12]
    for k,q in enumerate(np.arange(c0,c1,0.25)):
        v=int(np.clip((70 if (q%1)==0 else 52)+rng.normal(0,6),35,90)); st=T(q)+rng.normal(0,0.006)
        s2.notes.append(pm.Note(velocity=v,pitch=pat[k%4],start=st,end=st+0.45))
m2.instruments.append(s2); sa=m2.fluidsynth(fs=SR,sf2_path=SF)[:N]; sa=np.pad(sa,(0,N-len(sa))); sf.write('p_santur.wav',sa/np.abs(sa).max(),SR)
# ---- DAF (synthesised frame drum with ring jingles) ----
def dum(v):
    n=int(0.6*SR); t=np.arange(n)/SR; f=70+45*np.exp(-t/0.03); ph=2*np.pi*np.cumsum(f)/SR
    body=np.sin(ph)*np.exp(-t/0.22); slap=Pedalboard([LowpassFilter(900)])(rng.normal(0,1,n).astype('float32')[None],SR)[0]*np.exp(-t/0.02)
    return v*(body+0.4*slap)
def tek(v):
    n=int(0.3*SR); t=np.arange(n)/SR
    return v*Pedalboard([HighpassFilter(900),LowpassFilter(7000)])(rng.normal(0,1,n).astype('float32')[None],SR)[0]*np.exp(-t/0.025)*0.8
def jingle(v):
    n=int(0.5*SR); t=np.arange(n)/SR; out=np.zeros(n)
    for f in rng.uniform(3500,9500,9): out+=np.sin(2*np.pi*f*t+rng.uniform(0,6))*np.exp(-t/rng.uniform(0.08,0.22))*rng.uniform(.3,1)
    sh=Pedalboard([HighpassFilter(5000)])(rng.normal(0,1,n).astype('float32')[None],SR)[0]*np.exp(-t/0.06)
    return v*(0.08*out+0.25*sh)
daf=np.zeros(N,'float32')
start=int(np.ceil((157-bt[0])/0.5108)); start-=start%4
for bar in range(start,396,4):
    fade=min(1,(bar-start)/8+0.3)
    for pos,kind,v in [(0,'D',1),(1.5,'T',.6),(2,'D',.8),(3,'T',.55),(3.5,'T',.7)]:
        t0=int((T(bar+pos)+rng.normal(0,0.005))*SR); vv=v*fade*rng.uniform(.85,1.05)
        hit=(dum(vv) if kind=='D' else tek(vv)); j=jingle(vv*0.9)
        daf[t0:t0+len(hit)]+=hit[:N-t0]; daf[t0:t0+len(j)]+=j[:N-t0]
sf.write('p_daf.wav',daf/np.abs(daf).max(),SR); 
# ---- DRONE (bowed strings, open fifth on G#) for intro, soft chorus, break, outro ----
m3=pm.PrettyMIDI(); dr=pm.Instrument(program=49)
for b0,b1 in [(0,16),(161,236),(348,424)]:
    for p in (44,51,56):
        dr.notes.append(pm.Note(velocity=58,pitch=p,start=T(b0)-0.3,end=T(b1)+1.5))
    for t in np.arange(T(b0)-0.3,T(b1)+1.5,0.05):       # slow swell in / out
        x=min(1,(t-T(b0)+0.3)/3.0,(T(b1)+1.5-t)/2.5); dr.control_changes.append(pm.ControlChange(11,int(127*max(0.05,x)),t))
m3.instruments.append(dr); d3=m3.fluidsynth(fs=SR,sf2_path=SF)[:N]; d3=np.pad(d3,(0,N-len(d3)))
d3=Pedalboard([LowpassFilter(2500)])(d3[None].astype('float32'),SR)[0]; sf.write('p_drone.wav',d3/np.abs(d3).max(),SR)
print('parts ok')
