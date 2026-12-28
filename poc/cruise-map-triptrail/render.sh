#!/bin/zsh
# Render an itinerary to a 1080x1920 MP4 with headless Chrome (no installs).
# Usage: [PACE=1.5] ./render.sh <itinerary-name> [stop-range e.g. 0-2] [timeout-seconds]   (PACE overrides settings.pace)
#   itinerary-name = file in itineraries/ without .json; output: out/<name>[-stops].mp4
set -u
DIR=${0:A:h}
IT=${1:?itinerary name}
RANGE=${2:-}
TIMEOUT=${3:-2400}
PORT=8742
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE=$(mktemp -d -t cruisemap-chrome)
PACE=${PACE:-}
NAME=$IT${RANGE:+-stops$RANGE}${PACE:+-pace$PACE}
OUTFILE="$DIR/out/$NAME.mp4"
mkdir -p "$DIR/out"; rm -f "$OUTFILE" "$DIR/out/render.log"
QUERY="it=$IT&out=$NAME${RANGE:+&stops=$RANGE}${PACE:+&pace=$PACE}"

python3 "$DIR/serve.py" $PORT & SERVER=$!
sleep 1
START=$(date +%s)
"$CHROME" --headless=new --user-data-dir="$PROFILE" --no-first-run --no-default-browser-check \
  --window-size=1400,1200 --force-device-scale-factor=1 --use-angle=metal --ignore-gpu-blocklist \
  --disable-background-timer-throttling --disable-renderer-backgrounding \
  "http://127.0.0.1:$PORT/triptrail/poc.html?$QUERY" >/dev/null 2>&1 & CHR=$!

cleanup() { kill $CHR $SERVER 2>/dev/null; wait $CHR 2>/dev/null; rm -rf "$PROFILE"; }
trap cleanup EXIT
for i in $(seq $TIMEOUT); do
  grep -q '^DONE' "$DIR/out/render.log" 2>/dev/null && break
  grep -qE '^(autorun failed|upload failed|error )' "$DIR/out/render.log" 2>/dev/null && { echo "render failed:"; cat "$DIR/out/render.log"; exit 1; }
  sleep 1
done
[[ -s "$OUTFILE" ]] || { echo "no output after ${TIMEOUT}s"; exit 1; }
# lossless retag: Chrome writes sRGB transfer; FilmCraft sequences are Rec.709
ffmpeg -v error -y -i "$OUTFILE" -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -movflags +faststart "$OUTFILE.tmp.mp4" && mv "$OUTFILE.tmp.mp4" "$OUTFILE"
curl -s "http://127.0.0.1:$PORT/stats" > "$DIR/out/$NAME.tilestats.json"
cp "$DIR/out/render.log" "$DIR/out/$NAME.render.log"
echo "render time: $(( $(date +%s) - START )) s"
cat "$DIR/out/render.log"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate,nb_frames,codec_name,profile,pix_fmt -of compact "$OUTFILE"
