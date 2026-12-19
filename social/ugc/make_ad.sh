#!/usr/bin/env bash
# Join Gemini/Veo clips into one Instagram-ready Archi Studio ad (1080x1920, 30 fps, AAC).
#
#   social/ugc/make_ad.sh clip1.mp4 clip2.mp4 [more clips...] -o out.mp4 [--tight] [--board N] [--sketch N]
#                         [--screen N] [--no-end]
#
#   --tight     cut the silence at the start and end of every clip (keeps ~0.15 s before the first word and
#               ~0.25 s after the last). Gemini clips often open with a second of nothing: that kills a hook.
#   --board N   float the real sample over the top of clip N (0.5-4.5 s): loose sheets, then the A1 board
#               Archi Studio made from them. The card says it's a sample project shared with permission.
#   --sketch N  same, with the sample's pencil sketch, then the hero view Archi Studio made from it.
#   --screen N  float the real archistudioai.com home page over clip N (0.5-4 s), scrolling from
#               "Drop your sheets here" down to the finished board.
#   --no-end    leave off the 2.5 s end card (logo, archistudioai.com, "A1 board + jury deck from $6.49").
#
# Use one card per clip. Needs ffmpeg (brew install ffmpeg). Clips can be any size or aspect: they are scaled and
# cropped to fill 9:16. Captions are not burned in: add them with Instagram's auto-captions or the Edits app.
# The cards come from build_cards.sh (re-run it when the site or prices change).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ASSETS="$HERE/assets"
OUT=""; BOARD=0; SKETCH=0; SCREEN=0; END=1; TIGHT=0; CLIPS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -o) OUT="$2"; shift 2 ;;
    --board) BOARD="$2"; shift 2 ;;
    --sketch) SKETCH="$2"; shift 2 ;;
    --screen) SCREEN="$2"; shift 2 ;;
    --no-end) END=0; shift ;;
    --tight) TIGHT=1; shift ;;
    -h|--help) sed -n 2,19p "$0"; exit 0 ;;
    *) CLIPS+=("$1"); shift ;;
  esac
done
[[ ${#CLIPS[@]} -ge 1 && -n "$OUT" ]] || { sed -n 2,19p "$0"; exit 1; }
for f in end-card.mp4 board-before.png board-after.png sketch-before.png sketch-after.png screen-card.mp4; do
  [[ -f "$ASSETS/$f" ]] || { echo "Missing $ASSETS/$f: run social/ugc/build_cards.sh first"; exit 1; }
done

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
LIST="$TMP/list.txt"; : > "$LIST"
VF="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
i=0
for clip in "${CLIPS[@]}"; do
  i=$((i+1)); norm="$TMP/part$i.mp4"
  has_audio=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$clip" | head -1)
  trim=()
  if [[ "$TIGHT" == 1 && -n "$has_audio" ]]; then
    dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$clip")
    # Try a quiet threshold first; a noisy room (a cafe, a busy studio) needs a louder one before any silence shows.
    for db in -35 -30 -25; do
      read -r start len < <(ffmpeg -v info -i "$clip" -af silencedetect=n=${db}dB:d=0.3 -f null - 2>&1 | awk -v d="$dur" '
        /silence_start/ { s=$NF+0 }
        /silence_end/   { e=$5+0; if (s < 0.05) lead=e; if (e >= d-0.05) tail=s }
        END { if (tail == "") tail=d; a=lead-0.15; if (a<0) a=0; b=tail+0.25; if (b>d) b=d; printf "%.2f %.2f\n", a, b-a }')
      awk -v a="$start" -v l="$len" -v d="$dur" 'BEGIN { exit !(a > 0 || l < d - 0.3) }' && break
    done
    trim=(-ss "$start" -t "$len")
    echo "clip $i: keeping ${start}s + ${len}s of ${dur%.*}s"
  fi
  inputs=(${trim[@]+"${trim[@]}"} -i "$clip"); n=1
  if [[ "$BOARD" == "$i" || "$SKETCH" == "$i" ]]; then
    kind=board; [[ "$SKETCH" == "$i" ]] && kind=sketch
    # Before card 0.5-2.6 s, after card fades in over it at 2.3 s and stays to 4.5 s. Centred, 180 px from the top.
    inputs+=(-loop 1 -framerate 30 -t 5 -i "$ASSETS/$kind-before.png" -loop 1 -framerate 30 -t 5 -i "$ASSETS/$kind-after.png"); n=3
    graph="[0:v]$VF[base];"
    graph+="[1:v]format=rgba,fade=in:st=0:d=0.2:alpha=1,fade=out:st=2.0:d=0.1:alpha=1,setpts=PTS-STARTPTS+0.5/TB[b];"
    graph+="[2:v]format=rgba,fade=in:st=1.8:d=0.3:alpha=1,fade=out:st=3.8:d=0.2:alpha=1,setpts=PTS-STARTPTS+0.5/TB[a];"
    graph+="[base][b]overlay=(W-w)/2:180:enable='between(t,0.5,2.6)':eof_action=pass[t1];"
    graph+="[t1][a]overlay=(W-w)/2:180:enable='between(t,2.3,4.5)':eof_action=pass,format=yuv420p[v]"
  elif [[ "$SCREEN" == "$i" ]]; then
    inputs+=(-i "$ASSETS/screen-card.mp4"); n=2
    graph="[0:v]$VF[base];[1:v]setpts=PTS-STARTPTS+0.5/TB[card];[base][card]overlay=(W-w)/2:180:enable='between(t,0.5,4.0)':eof_action=pass,format=yuv420p[v]"
  else
    graph="[0:v]$VF,format=yuv420p[v]"
  fi
  if [[ -n "$has_audio" ]]; then
    amap=(-map 0:a:0)
  else
    inputs+=(-f lavfi -i anullsrc=r=48000:cl=stereo); amap=(-map "$n:a" -shortest)
  fi
  ffmpeg -v error -y "${inputs[@]}" -filter_complex "$graph" -map "[v]" "${amap[@]}" \
    -c:v libx264 -preset medium -crf 19 -c:a aac -b:a 160k -ar 48000 -ac 2 "$norm"
  echo "file '$norm'" >> "$LIST"
done
[[ "$END" == 1 ]] && echo "file '$ASSETS/end-card.mp4'" >> "$LIST"
ffmpeg -v error -y -f concat -safe 0 -i "$LIST" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -ar 48000 -ac 2 -movflags +faststart "$OUT"
echo "Made $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" | cut -c1-5) s)"
