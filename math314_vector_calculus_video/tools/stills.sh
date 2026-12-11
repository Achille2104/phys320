#!/bin/bash
# usage: tools/stills.sh video.mp4 outdir [every_seconds]
# Writes contact sheets (2x3 frames each) of frames taken every N seconds.
set -e
v=$1; out=$2; every=${3:-5}
mkdir -p "$out"; rm -f "$out"/sheet*.png
ffmpeg -loglevel error -y -i "$v" -vf "fps=1/$every,scale=640:-1,drawtext=text='%{pts\:hms}':x=8:y=8:fontcolor=yellow:fontsize=18,tile=2x3:padding=4:color=gray" "$out/sheet%02d.png"
ls "$out"
