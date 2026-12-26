#!/usr/bin/env bash
# Join Gemini/Veo clips and real Archi Studio cards into one Instagram-ready Reel (1080x1920, 30 fps, AAC).
#
#   social/ugc/make_ad.sh PART [PART...] -o out.mp4 [--tight] [--split N:CARD] [--board N] [--sketch N]
#                         [--screen N] [--no-end]
#
# A PART is a video clip from Gemini, or a real card shown full screen for 4.5 s:
#   card:board   the real sample's loose sheets, then the A1 board Archi Studio made from them
#   card:sketch  the real sample's pencil sketch, then the hero view Archi Studio made from it
#   card:screen  the live archistudioai.com home page, scrolling from "Drop your sheets here" to the board
# (The board and sketch cards say "Real sample: ... shared with permission" on them.)
#
#   --split N:CARD  split screen for clip N: the CARD (board, sketch or screen) fills the top half for the whole
#                   clip, the clip fills the bottom half (cropped to the face). Like Show It Better's tutorials.
#   --tight         cut the silence at the start and end of every clip (keeps ~0.15 s before the first word and
#                   ~0.25 s after the last). Gemini clips often open with a second of nothing. Don't use it on a
#                   silent "studio moment" clip (it has no words to find).
#   --board N / --sketch N / --screen N
#                   older style: float the card over the top of clip N for ~4 s instead of a split screen.
#   --no-end        leave off the 3.5 s end card (logo, four checked facts, archistudioai.com).
#   --end-ai        use the end card without "characters are fictional" (Reels with no characters).
#
# Examples:
#   make_ad.sh clip1.mp4 clip2.mp4 --tight --split 2:board -o ad-01.mp4     (selfie story)
#   make_ad.sh moment.mp4 card:board -o ad-02.mp4                           (studio moment)
#   make_ad.sh talk.mp4 --tight --split 1:screen -o ad-05.mp4               (split screen)
#
# Needs ffmpeg (brew install ffmpeg). Clips can be any size: they are scaled and cropped to fill the frame.
# Captions and on-screen text are not burned in: add them in Instagram or the free Edits app (native look).
# The cards come from build_cards.sh (re-run it when the site or prices change).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ASSETS="$HERE/assets"
PAPER="0xFFF6EA"
OUT=""; ENDF=end-card.mp4; BOARD=0; SKETCH=0; SCREEN=0; SPLIT_N=0; SPLIT_CARD=""; END=1; TIGHT=0; PARTS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -o) OUT="$2"; shift 2 ;;
    --board) BOARD="$2"; shift 2 ;;
    --sketch) SKETCH="$2"; shift 2 ;;
    --screen) SCREEN="$2"; shift 2 ;;
    --split) SPLIT_N="${2%%:*}"; SPLIT_CARD="${2#*:}"; shift 2 ;;
    --no-end) END=0; shift ;;
    --end-ai) ENDF=end-card-ai.mp4; shift ;;
    --tight) TIGHT=1; shift ;;
    -h|--help) sed -n 2,30p "$0"; exit 0 ;;
    *) PARTS+=("$1"); shift ;;
  esac
done
[[ ${#PARTS[@]} -ge 1 && -n "$OUT" ]] || { sed -n 2,30p "$0"; exit 1; }
for f in end-card.mp4 end-card-ai.mp4 board-before.png board-after.png sketch-before.png sketch-after.png screen-card.mp4; do
  [[ -f "$ASSETS/$f" ]] || { echo "Missing $ASSETS/$f: run social/ugc/build_cards.sh first"; exit 1; }
done
case "$SPLIT_CARD" in ""|board|sketch|screen) ;; *) echo "--split needs board, sketch or screen"; exit 1 ;; esac

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
LIST="$TMP/list.txt"; : > "$LIST"
VF="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
ENC=(-c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -ac 2)

# card_graph KIND W H FIT FIRST: filter text that draws KIND on a paper panel W x H, starting at input FIRST.
# board/sketch: before card, then the after card fading in at 2.3 s. screen: the scrolling site, then holds.
card_graph() {
  local kind=$1 w=$2 h=$3 fit=$4 i=$5
  if [[ $kind == screen ]]; then
    echo "color=c=$PAPER:s=${w}x${h}:r=30[pp];[$i:v]$fit,tpad=stop_mode=clone:stop_duration=60,setsar=1[sc];[pp][sc]overlay=(W-w)/2:(H-h)/2:shortest=1[panel]"
  else
    echo "color=c=$PAPER:s=${w}x${h}:r=30[pp];[$i:v]format=rgba,$fit[b];[$((i+1)):v]format=rgba,$fit,fade=in:st=2.3:d=0.3:alpha=1[a];[pp][b]overlay=(W-w)/2:(H-h)/2:shortest=1[pb];[pb][a]overlay=(W-w)/2:(H-h)/2:enable='gte(t,2.3)'[panel]"
  fi
}
card_inputs() { # KIND SECONDS
  if [[ $1 == screen ]]; then echo "-i $ASSETS/screen-card.mp4"
  else echo "-loop 1 -framerate 30 -t $2 -i $ASSETS/$1-before.png -loop 1 -framerate 30 -t $2 -i $ASSETS/$1-after.png"; fi
}

i=0
for part in "${PARTS[@]}"; do
  i=$((i+1)); norm="$TMP/part$i.mp4"
  if [[ $part == card:* ]]; then
    # A full-screen card, 4.5 s, silent (music is added in Instagram).
    kind=${part#card:}; case $kind in board|sketch|screen) ;; *) echo "Unknown $part"; exit 1 ;; esac
    if [[ $kind == screen ]]; then fit="scale=900:-2"; else fit="scale=960:-2"; fi
    # shellcheck disable=SC2046
    ffmpeg -v error -y $(card_inputs "$kind" 4.5) -f lavfi -t 4.5 -i anullsrc=r=48000:cl=stereo \
      -filter_complex "$(card_graph "$kind" 1080 1920 "$fit" 0);[panel]trim=duration=4.5,format=yuv420p[v]" \
      -map "[v]" -map "$([[ $kind == screen ]] && echo 1 || echo 2):a" -t 4.5 "${ENC[@]}" "$norm"
    echo "file '$norm'" >> "$LIST"; echo "part $i: $kind card, 4.5 s"; continue
  fi

  clip=$part
  has_audio=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$clip" | head -1)
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$clip")
  trim=()
  if [[ "$TIGHT" == 1 && -n "$has_audio" ]]; then
    # Try a quiet threshold first; a noisy room (a cafe, a busy studio) needs a louder one before any silence shows.
    for db in -35 -30 -25; do
      read -r start len < <(ffmpeg -v info -i "$clip" -af silencedetect=n=${db}dB:d=0.3 -f null - 2>&1 | awk -v d="$dur" '
        /silence_start/ { s=$NF+0 }
        /silence_end/   { e=$5+0; if (s < 0.05) lead=e; if (e >= d-0.05) tail=s }
        END { if (tail == "") tail=d; a=lead-0.15; if (a<0) a=0; b=tail+0.25; if (b>d) b=d; printf "%.2f %.2f\n", a, b-a }')
      awk -v a="$start" -v l="$len" -v d="$dur" 'BEGIN { exit !(a > 0 || l < d - 0.3) }' && break
    done
    trim=(-ss "$start" -t "$len"); dur=$len
    echo "clip $i: keeping ${start}s + ${len}s"
  fi
  inputs=(${trim[@]+"${trim[@]}"} -i "$clip"); n=1
  if [[ "$SPLIT_N" == "$i" ]]; then
    # Top half: the real card for the whole clip. Bottom half: the clip, cropped around the face.
    # shellcheck disable=SC2207
    inputs+=($(card_inputs "$SPLIT_CARD" 60))
    if [[ $SPLIT_CARD == screen ]]; then n=2; fit="scale=-2:920"; else n=3; fit="scale=-2:900"; fi
    graph="[0:v]$VF,crop=1080:960:0:150[low];$(card_graph "$SPLIT_CARD" 1080 960 "$fit" 1);[panel][low]vstack=shortest=1,format=yuv420p[v]"
  elif [[ "$BOARD" == "$i" || "$SKETCH" == "$i" ]]; then
    kind=board; [[ "$SKETCH" == "$i" ]] && kind=sketch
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
    inputs+=(-f lavfi -i anullsrc=r=48000:cl=stereo); amap=(-map "$n:a")
  fi
  ffmpeg -v error -y "${inputs[@]}" -filter_complex "$graph" -map "[v]" "${amap[@]}" -t "$dur" "${ENC[@]}" "$norm"
  echo "file '$norm'" >> "$LIST"
done
[[ "$END" == 1 ]] && echo "file '$ASSETS/$ENDF'" >> "$LIST"
ffmpeg -v error -y -f concat -safe 0 -i "$LIST" "${ENC[@]}" -movflags +faststart "$OUT"
echo "Made $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" | cut -c1-5) s)"
