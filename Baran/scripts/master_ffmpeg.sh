#!/usr/bin/env bash
# master_ffmpeg.sh - FFmpeg-only first master: tone shaping + mono low end + 2-pass loudness + true-peak limit
# usage: ./master_ffmpeg.sh premaster.wav master.wav [target_LUFS]   (default -14 = Spotify/YouTube/Apple)
set -euo pipefail
in="$1"; out="$2"; I="${3:--14}"
tone="highpass=f=25:poles=2,equalizer=f=50:t=q:w=1.6:g=-3,equalizer=f=300:t=q:w=1:g=-1,equalizer=f=3200:t=q:w=0.8:g=0.8,highshelf=f=10000:g=2,\
acompressor=threshold=-18dB:ratio=1.8:attack=30:release=180"
# keep the low end mono: split at 150 Hz, mono-ise the lows, recombine
lows="asplit=2[a][b];[a]lowpass=f=150:poles=2,pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1[lo];[b]highpass=f=150:poles=2[hi];[lo][hi]amix=inputs=2:normalize=0"
stats=$(ffmpeg -hide_banner -nostats -i "$in" -filter_complex "[0:a]${tone},${lows},loudnorm=I=${I}:TP=-1.0:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
get(){ echo "$stats" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -hide_banner -loglevel error -y -i "$in" -filter_complex "[0:a]${tone},${lows},\
loudnorm=I=${I}:TP=-1.0:LRA=9:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true,\
alimiter=limit=0.86:attack=5:release=60:level=disabled" -ar 44100 -c:a pcm_s24le "$out"
ffmpeg -hide_banner -nostats -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -A20 Summary | grep -E "I:|Peak:"
