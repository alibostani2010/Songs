#!/usr/bin/env bash
# vocal_over_beat.sh - FFmpeg-only rough mix: vocal on top, beat ducks under it (sidechain), plate-ish reverb
# usage: ./vocal_over_beat.sh beat.wav vocal.wav out.wav [vocal_offset_seconds] [vocal_gain_dB]
#   vocal_offset_seconds: where the vocal file starts in the beat (default 0)
#   vocal_gain_dB: +/- trim (default 0). Aim: vocal 2-3 LU above the beat in verses & choruses.
set -euo pipefail
beat="$1"; voc="$2"; out="$3"; off="${4:-0}"; g="${5:-0}"
ms=$(awk -v o="$off" 'BEGIN{printf "%d", o*1000}')
ffmpeg -hide_banner -loglevel error -y -i "$beat" -i "$voc" -filter_complex "\
[1:a]adelay=${ms}|${ms},volume=${g}dB,aformat=channel_layouts=stereo,asplit=3[v][vsc][vfx];\
[vfx]highpass=f=300,aecho=0.8:0.6:60|95:0.25|0.18,lowpass=f=8000,volume=-11dB[verb];\
[0:a]equalizer=f=2800:t=q:w=0.8:g=-1.5,aformat=channel_layouts=stereo[b];\
[b][vsc]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=250:makeup=1[bduck];\
[bduck][v][verb]amix=inputs=3:normalize=0[mix]" -map "[mix]" -c:a pcm_s24le "$out"
echo "wrote $out"
