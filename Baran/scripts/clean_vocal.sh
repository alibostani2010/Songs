#!/usr/bin/env bash
# clean_vocal.sh - FFmpeg-only vocal cleanup + "upfront pop vocal" chain (free; works on Windows/Mac/Linux)
# usage: ./clean_vocal.sh input.m4a output.wav [semitones]
#   semitones (optional): pitch correction, e.g. -0.9 for the chorus take, -0.5 for verse 2 (formants preserved)
# chain: left channel only (phone stereo = phasey) -> 80 Hz high-pass -> 100/200/300 Hz hum notches ->
#        FFT denoise -> mud cut 250 Hz -> presence +3 dB 3 kHz -> air shelf +5 dB 8 kHz -> de-esser ->
#        2-stage compression -> loudness to -16 LUFS (leaves room for mixing)
set -euo pipefail
in="$1"; out="$2"; st="${3:-0}"
ratio=$(awk -v s="$st" 'BEGIN{printf "%.6f", 2^(s/12)}')
pitch=""; [ "$st" != "0" ] && pitch="rubberband=pitch=${ratio}:formant=preserved:pitchq=quality,"
ffmpeg -hide_banner -loglevel error -y -i "$in" -af "\
pan=mono|c0=c0,\
highpass=f=80:poles=2,\
bandreject=f=100:width_type=q:w=30,bandreject=f=200:width_type=q:w=30,bandreject=f=300:width_type=q:w=30,\
afftdn=nr=10:nf=-55:tn=1,\
${pitch}\
equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=0.8:g=3,highshelf=f=8000:g=5,\
deesser=i=0.5:m=0.5:f=0.5,\
acompressor=threshold=-28dB:ratio=3.5:attack=5:release=90:makeup=6dB,\
acompressor=threshold=-12dB:ratio=6:attack=1:release=40,\
loudnorm=I=-16:TP=-2:LRA=7" -ar 44100 -c:a pcm_s24le "$out"
echo "wrote $out"
