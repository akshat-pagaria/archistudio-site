#!/usr/bin/env bash
# Rebuild the cards make_ad.sh uses, from the real site and the real Law Garden sample. Run it after the site's
# home page, prices or brand change. Needs Google Chrome, ffmpeg and an internet connection (Google Fonts).
#
#   social/ugc/build_cards.sh
#
# Makes, in social/ugc/assets/:
#   end-card.png/.mp4, end-card-ai.*  3.5 s close: logo, four checked facts, archistudioai.com
#   board-before.png, board-after.png  floating card: loose sheets -> the A1 board (make_ad.sh --board N)
#   sketch-before.png, sketch-after.png floating card: pencil sketch -> hero view   (make_ad.sh --sketch N)
#   site-home.jpg, screen-card.mp4     the live home page at phone width, scrolling from upload to board (--screen N)
#
# Nothing here uses AI: it screenshots HTML and the site, and moves real images.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SITE="$(cd "$HERE/../.." && pwd)"
A="$HERE/assets"; mkdir -p "$A"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
shot() { # url out width height [transparent]
  local bg=(); [[ "${5:-}" == t ]] && bg=(--default-background-color=00000000)
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --blink-settings=preferredColorScheme=1 \
    --force-device-scale-factor=1 --window-size="$3,$4" --virtual-time-budget=6000 ${bg[@]+"${bg[@]}"} \
    --screenshot="$2" "$1" >/dev/null 2>&1
}

# 1. End card (opaque, 1080 x 1920) and its 2.5 s video with silent audio.
#    end-card: "Characters are fictional · video made with AI" (Reels with Lena or Theo).
#    end-card-ai: "Video made with AI" only (founder, FAQ, tips and top-down Reels with no characters).
for v in end-card:"" end-card-ai:"?fine=ai"; do
  name=${v%%:*}; q=${v#*:}; q=${q//\"/}
  shot "file://$HERE/cards/end-card.html$q" "$A/$name.png" 1080 1920
  ffmpeg -v error -y -loop 1 -framerate 30 -t 3.5 -i "$A/$name.png" -f lavfi -t 3.5 -i anullsrc=r=48000:cl=stereo \
    -vf "scale=1080:1920,format=yuv420p" -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 160k -shortest "$A/$name.mp4"
done

# 2. Before / after cards, transparent PNGs (card + its offset shadow).
for kind in board sketch; do
  case $kind in board) W=824; H=1064 ;; sketch) W=884; H=844 ;; esac
  for state in before after; do
    shot "file://$HERE/cards/compare.html?kind=$kind&state=$state" "$A/$kind-$state.png" "$W" "$H" t
  done
done

# 3. The real home page at phone width (500 px is the narrowest headless Chrome lays out), then a 3.5 s scroll
#    from the headline and "Drop your sheets here" down to "After · your A1 board", with an ink border.
PORT=8797
(cd "$SITE" && python3 -m http.server "$PORT" >/dev/null 2>&1) & SRV=$!
trap 'kill $SRV 2>/dev/null || true' EXIT
sleep 1
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --blink-settings=preferredColorScheme=1 \
  --force-device-scale-factor=2 --window-size=500,2600 --virtual-time-budget=8000 \
  --screenshot="$A/site-home.png" "http://localhost:$PORT/" >/dev/null 2>&1
sips -s format jpeg -s formatOptions 85 "$A/site-home.png" --out "$A/site-home.jpg" >/dev/null && rm "$A/site-home.png"
# 1000 px wide page -> 760 px; a 760 x 980 window eases down 1330 px (0 to 1750 px on the full-size shot).
ffmpeg -v error -y -loop 1 -framerate 30 -t 3.5 -i "$A/site-home.jpg" -filter_complex \
  "[0:v]scale=760:-1,crop=760:980:0:'1330*(0.5-0.5*cos(PI*min(max((t-0.4)/2.6,0),1)))',pad=774:994:7:7:0x1B1A17,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -preset medium -crf 22 -an "$A/screen-card.mp4"
echo "Cards rebuilt in $A"
