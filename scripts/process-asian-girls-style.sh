#!/usr/bin/env bash
set -euo pipefail

# Reusable first-pass pipeline for one Asian Girls Style source.
# It preserves the source, creates a native FilmCraft project, transcribes locally,
# exports a clean master, adds short native graphic captions, and exports a captioned master.

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 '/absolute/or/relative/path/to/source.mp4'" >&2
  exit 2
fi

source_path=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
series_dir=$(cd "$(dirname "$0")/../Assets-New/Asian Girls Style" && pwd)
exports_dir="$series_dir/exports"
analysis_dir="$series_dir/.analysis"
filmcraft_cli=/Users/georgeyovchev/.local/bin/filmcraft-cli
whisper_model=/Users/georgeyovchev/.cache/hyperframes/whisper/models/ggml-small.en.bin
base_name=$(basename "$source_path" .mp4)
slug=$(printf '%s' "$base_name" | tr '[:upper:]_' '[:lower:]-')
project_path="$series_dir/$slug.fcproj"
clean_path="$exports_dir/$slug-clean.mp4"
captioned_path="$exports_dir/$slug-captioned.mp4"
audio_path="$analysis_dir/audio/$base_name.wav"
transcript_base="$analysis_dir/transcripts/$base_name"

for tool in ffmpeg ffprobe whisper-cli jq; do
  command -v "$tool" >/dev/null || { echo "Missing required tool: $tool" >&2; exit 1; }
done
[[ -x "$filmcraft_cli" ]] || { echo "Missing FilmCraft CLI: $filmcraft_cli" >&2; exit 1; }
[[ -f "$whisper_model" ]] || { echo "Missing local Whisper model: $whisper_model" >&2; exit 1; }
[[ -f "$source_path" ]] || { echo "Source not found: $source_path" >&2; exit 1; }
for output_path in "$project_path" "$clean_path" "$captioned_path"; do
  [[ ! -e "$output_path" ]] || { echo "Refusing to overwrite existing output: $output_path" >&2; exit 1; }
done

mkdir -p "$exports_dir" "$analysis_dir/audio" "$analysis_dir/transcripts"

ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate,sample_rate,channels -of json "$source_path" > "$analysis_dir/$base_name-probe.json"
ffmpeg -hide_banner -loglevel error -y -i "$source_path" -vn -ac 1 -ar 16000 "$audio_path"
whisper-cli -ng -m "$whisper_model" -l en -f "$audio_path" -otxt -osrt -ojf -of "$transcript_base" -np

duration=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$source_path")
fps=$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of default=nw=1:nk=1 "$source_path" | awk -F/ '{ if ($2 == 0) print 24; else printf "%.6f", $1/$2 }')

"$filmcraft_cli" --save-as "$project_path" exec file.newProject "{\"name\":\"$slug\"}" >/dev/null
"$filmcraft_cli" --project "$project_path" --save exec file.newSequence "{\"name\":\"$slug\",\"width\":1080,\"height\":1920,\"fps\":$fps,\"sampleRate\":48000,\"video\":3,\"audio\":2,\"mix\":\"Stereo\"}" >/dev/null
import_result=$("$filmcraft_cli" --project "$project_path" --save import "$source_path")
item_id=$(printf '%s' "$import_result" | jq -r '.items[0]')
"$filmcraft_cli" --project "$project_path" --save exec timeline.place "{\"item\":$item_id,\"track\":\"V1\",\"audioTrack\":\"A1\",\"seconds\":0,\"insert\":false,\"video\":true,\"audio\":true,\"matchSequence\":false}" >/dev/null
video_clip=$("$filmcraft_cli" --project "$project_path" inspect sequence | jq -r '.video[0].items[0].clip')
"$filmcraft_cli" --project "$project_path" --save exec clip.fillFrame "{\"clips\":[$video_clip]}" >/dev/null

export_settings=$(jq -nc --argjson fps "$fps" '{format:"h264",audioCodec:"aac",width:1080,height:1920,fps:$fps,bitrateKbps:14000,bitrateMode:"vbr1Pass",h264Profile:"high",hardwareEncoding:"auto",audio:true,loudnessLufs:-16,range:"entire",wait:true}')
"$filmcraft_cli" --project "$project_path" export "$clean_path" --format h264 --settings "$export_settings"

# Build two-to-three-word caption groups from Whisper word timestamps.
groups_path="$analysis_dir/transcripts/$base_name-groups.tsv"
jq -r '[.transcription[].tokens[] | select(.text | startswith("[_") | not) | select(.text | test("^[[:punct:]]+$") | not) | {word:(.text|gsub("^ +";"")),start:(.offsets.from/1000),end:(.offsets.to/1000)}] | to_entries[] | [.key,.value.word,.value.start,.value.end] | @tsv' "$transcript_base.json" \
  | awk -F '\t' 'BEGIN{OFS="\t"} {if(n==0){start=$3;text=$2}else{text=text" "$2};end=$4;n++;if(n==3){print start,end,text; n=0}} END{if(n>0) print start,end,text}' > "$groups_path"

color_index=0
while IFS=$'\t' read -r start end text; do
  [[ -n "$text" ]] || continue
  caption_duration=$(awk -v s="$start" -v e="$end" 'BEGIN{d=e-s; if(d<0.34)d=0.34; printf "%.3f",d}')
  ticks=$(awk -v s="$start" 'BEGIN{printf "%.0f",s*254016000000}')
  graphic_result=$("$filmcraft_cli" --project "$project_path" --save exec graphics.newText "{\"text\":$(jq -Rn --arg v "${text^^}" '$v'),\"position\":[540,1450],\"size\":76,\"font\":\"Inter\",\"fontStyle\":\"Bold\",\"seconds\":$caption_duration,\"track\":1,\"time\":$ticks}")
  graphic_clip=$(printf '%s' "$graphic_result" | jq -r '.clip')
  case $((color_index % 4)) in
    1) accent='#FF5DAE' ;;
    2) accent='#A7F432' ;;
    3) accent='#37E6FF' ;;
    *) accent='#FFFFFF' ;;
  esac
  "$filmcraft_cli" --project "$project_path" --save exec graphics.set "{\"clip\":$graphic_clip,\"layer\":0,\"props\":{\"font\":\"Inter\",\"font_style\":\"Bold\",\"size\":76,\"align\":\"center\",\"fill_color\":\"$accent\",\"stroke\":true,\"stroke_width\":8,\"stroke_color\":\"#000000\",\"shadow\":true,\"position\":[540,1450]}}" >/dev/null
  mid_ticks=$(awk -v s="$start" 'BEGIN{printf "%.0f",(s+0.083333)*254016000000}')
  end_ticks=$(awk -v s="$start" 'BEGIN{printf "%.0f",(s+0.166667)*254016000000}')
  "$filmcraft_cli" --project "$project_path" --save exec graphics.set "{\"clip\":$graphic_clip,\"layer\":0,\"props\":{\"scale\":88,\"opacity\":0},\"time\":$ticks,\"keyframe\":true}" >/dev/null
  "$filmcraft_cli" --project "$project_path" --save exec graphics.set "{\"clip\":$graphic_clip,\"layer\":0,\"props\":{\"scale\":104,\"opacity\":100},\"time\":$mid_ticks,\"keyframe\":true}" >/dev/null
  "$filmcraft_cli" --project "$project_path" --save exec graphics.set "{\"clip\":$graphic_clip,\"layer\":0,\"props\":{\"scale\":100,\"opacity\":100},\"time\":$end_ticks,\"keyframe\":true}" >/dev/null
  color_index=$((color_index + 1))
done < "$groups_path"

"$filmcraft_cli" --project "$project_path" export "$captioned_path" --format h264 --settings "$export_settings"

printf 'Project: %s\nClean: %s\nCaptioned: %s\nSRT: %s.srt\nTranscript: %s.txt\nDuration: %ss\n' "$project_path" "$clean_path" "$captioned_path" "$transcript_base" "$transcript_base" "$duration"
