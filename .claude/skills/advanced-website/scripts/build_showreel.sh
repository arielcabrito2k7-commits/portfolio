#!/usr/bin/env bash
# Cut a 16:9 1280x720 silent showreel from vertical clips. Write a plan file, one shot per line:
#   card  <dur> <bg hex> <title> | <subtitle>          title card (fades in)
#   tri   <dur> <a.mp4> <start> <b.mp4> <start> <c.mp4> <start> <LABEL> | <sub>   three verticals side by side
#   one   <dur> <src.mp4> <start> <LABEL> | <sub>      one vertical over its own blurred fill
#   wide  <dur> <src.mp4> <start> <LABEL> | <sub>      a 16:9 source, cropped
# Usage: build_showreel.sh <plan.txt> <src_dir> <out.mp4>
# Put ads/commercial work FIRST if the client sells commercial edits. Keep shots 1.8–2.4 s.
set -e; PLAN=$1; SRC=$2; OUT=$3; W="${OUT%.mp4}_work"; rm -rf "$W"; mkdir -p "$W"
FB=${FONT_BOLD:-/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf}; FM=${FONT_MED:-/usr/share/fonts/opentype/inter/Inter-Medium.otf}
ACC=${ACCENT:-0xe1131b}; SUBC=${SUBCOLOR:-0xffb4ae}
ENC="-c:v libx264 -pix_fmt yuv420p -r 24 -crf 25 -preset medium -an"
lab(){ printf '%s' "$1" > "$W/l$n.txt"; printf '%s' "$2" > "$W/s$n.txt"; echo "drawbox=x=48:y=ih-96:w=6:h=44:color=$ACC@1:t=fill,drawtext=fontfile=$FB:textfile=$W/l$n.txt:x=66:y=h-98:fontsize=30:fontcolor=white:shadowcolor=black@0.6:shadowy=2,drawtext=fontfile=$FM:textfile=$W/s$n.txt:x=66:y=h-64:fontsize=18:fontcolor=$SUBC:shadowcolor=black@0.6:shadowy=2"; }
n=0; : > "$W/list.txt"
while IFS= read -r line; do
  [[ -z "$line" || "$line" == \#* ]] && continue; n=$((n+1)); o="$W/$(printf %03d $n).mp4"
  main=${line%%|*}; sub=""; [[ "$line" == *"|"* ]] && sub=$(echo "${line#*|}" | sed 's/^ *//')
  read -r kind dur rest <<< "$main"
  case $kind in
    card) read -r bg title <<< "$rest"; sc=$ACC; [[ "${bg,,}" == "${ACC,,}" ]] && sc=0x140405; printf '%s' "$(echo $title)" > "$W/t$n.txt"; printf '%s' "$sub" > "$W/u$n.txt"
      ffmpeg -nostdin -v error -y -f lavfi -i color=c=$bg:s=1280x720:d=$dur:r=24 -vf "drawtext=fontfile=$FB:textfile=$W/t$n.txt:fontsize=78:fontcolor=white:x=(w-tw)/2:y=(h-th)/2-24:alpha='min(1,t*3)',drawtext=fontfile=$FM:textfile=$W/u$n.txt:fontsize=22:fontcolor=$sc:x=(w-tw)/2:y=h/2+44:alpha='min(1,t*3)'" $ENC "$o";;
    tri) read -r a sa b sb c sc label <<< "$rest"
      ffmpeg -nostdin -v error -y -ss $sa -t $dur -i "$SRC/$a" -ss $sb -t $dur -i "$SRC/$b" -ss $sc -t $dur -i "$SRC/$c" -filter_complex "[0:v]scale=426:720:force_original_aspect_ratio=increase,crop=426:720,setsar=1,fps=24[a];[1:v]scale=428:720:force_original_aspect_ratio=increase,crop=428:720,setsar=1,fps=24[b];[2:v]scale=426:720:force_original_aspect_ratio=increase,crop=426:720,setsar=1,fps=24[c];[a][b][c]hstack=3,drawbox=x=425:y=0:w=3:h=720:color=black:t=fill,drawbox=x=852:y=0:w=3:h=720:color=black:t=fill,$(lab "$label" "$sub")[v]" -map "[v]" -t $dur $ENC "$o";;
    one) read -r s st label <<< "$rest"
      ffmpeg -nostdin -v error -y -ss $st -t $dur -i "$SRC/$s" -filter_complex "[0:v]fps=24,split[x][y];[x]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,boxblur=30:2,eq=brightness=-0.2:saturation=1.2[bg];[y]scale=-2:720,setsar=1[fg];[bg][fg]overlay=(W-w)/2:0,$(lab "$label" "$sub")[v]" -map "[v]" -t $dur $ENC "$o";;
    wide) read -r s st label <<< "$rest"
      ffmpeg -nostdin -v error -y -ss $st -t $dur -i "$SRC/$s" -vf "fps=24,scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,$(lab "$label" "$sub")" -t $dur $ENC "$o";;
  esac
  echo "file '$o'" >> "$W/list.txt"
done < "$PLAN"
ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$W/list.txt" -c:v libx264 -pix_fmt yuv420p -crf 27 -preset slow -movflags +faststart "$OUT"
ffmpeg -nostdin -v error -y -ss 4 -i "$OUT" -frames:v 1 -c:v libwebp -quality 80 "${OUT%.mp4}-poster.webp"
echo "$OUT $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s $(du -h "$OUT" | cut -f1)"; rm -rf "$W"
