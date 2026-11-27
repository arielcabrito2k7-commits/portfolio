#!/usr/bin/env bash
# Assemble a GitHub Pages site: main version at /, extra versions in subfolders sharing ../media.
# Usage: assemble_site.sh <out_dir> <main_dir> <media_dir> [sub=version_dir ...]
# e.g.   assemble_site.sh site v1 media timeline=v2 scene=v3
set -e; OUT=$1; MAIN=$2; MEDIA=$3; shift 3
rm -rf "$OUT"; mkdir -p "$OUT"; cp -r "$MAIN"/. "$OUT"/; rm -rf "$OUT/dist" "$OUT/media"; cp -r "$MEDIA" "$OUT/media"; touch "$OUT/.nojekyll"
for spec in "$@"; do sub=${spec%%=*}; src=${spec#*=}; mkdir -p "$OUT/$sub"; cp "$src/index.html" "$OUT/$sub/"
  for f in "$src"/*.webp "$src"/*.png "$src"/*.jpg; do [ -f "$f" ] && cp --update=none "$f" "$OUT/"; done
  sed -i -E 's#(src|poster|data-video|data-src)="media/#\1="../media/#g; s#url\(media/#url(../media/#g; s#src="([a-z0-9_-]+\.(webp|png|jpg))"#src="../\1"#g' "$OUT/$sub/index.html"
done; du -sh "$OUT"
