#!/usr/bin/env bash
# Web-encode clips for a portfolio grid: 540x960 (vertical) or 540-wide (other), H.264 CRF 27,
# faststart, AAC 96k, plus a WebP poster frame. ~0.7–1.4 MB per 10 s clip.
# Usage: encode_media.sh <out_dir> <name>=<src.mp4>[@poster_seconds] ...
set -e; OUT=$1; shift; mkdir -p "$OUT"
for spec in "$@"; do
  name=${spec%%=*}; rest=${spec#*=}; src=${rest%@*}; t=3; [[ $rest == *@* ]] && t=${rest##*@}
  IFS=, read w h < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$src")
  if (( h > w )); then vf="scale=540:960:force_original_aspect_ratio=increase,crop=540:960,fps=24"; else vf="scale=540:-2,fps=24"; fi
  ffmpeg -nostdin -v error -y -i "$src" -vf "$vf" -c:v libx264 -pix_fmt yuv420p -crf 27 -preset slow -movflags +faststart -c:a aac -b:a 96k -ac 2 "$OUT/$name.mp4"
  ffmpeg -nostdin -v error -y -ss "$t" -i "$src" -frames:v 1 -vf scale=540:-2 -c:v libwebp -quality 78 "$OUT/$name-poster.webp"
  echo "$name  $(du -h "$OUT/$name.mp4" | cut -f1)"
done
