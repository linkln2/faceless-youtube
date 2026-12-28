#!/bin/zsh
# v018: audio the spec cannot express (shortkit places video without source audio).
# Adds to videos/v018-cruis-ship/v018-cruise-vlog-ep1.fcproj (headless, saves the project):
#   A3  ambience-boarding.wav @45.4 s (-2 dB) (corridor ambience removed 2026-11-20: hiss/white noise)  (extracted copies of the source clips' audio)
#   (sea-waves-bed.wav removed 2026-11-20 at the owner's request: it read as white noise)
#   Mix hard limiter ceiling from spec style.mix.limiter_ceiling_db (-7.5 dB)
#   A4  'Seagulls Sound Effect - Sound Effect Direct.mp3' (provided by the owner) under the opening (0-7.4 s) and the
#       sunset deck (58.4-66.3 s), -12 dB, soft fades
# Her opening dialogue is in the spec as a narration entry (audio/talk-dialogue.wav).
# Run once after shortkit-skeleton.py: zsh scripts/v018-add-ambience.sh
set -eu
V=${0:A:h}/../videos/v018-cruis-ship; V=${V:A}; P=$V/v018-cruise-vlog-ep1.fcproj
fc() { filmcraft-cli --compact --project $P --save exec "$@"; }
T() { python3 -c "print(round($1*254016000000))"; }
items=$(fc file.import "{\"paths\":[\"$V/audio/ambience-boarding.wav\"]}" | python3 -c "import sys,json; print(' '.join(map(str,json.load(sys.stdin)['items'])))")
set -- ${=items}; B=$1
cb=$(fc timeline.place "{\"item\":$B,\"track\":\"A3\",\"time\":$(T 45.4),\"insert\":false,\"video\":false,\"duration\":{\"frame\":330}}" | python3 -c "import sys,json; print(json.load(sys.stdin)['clips'][0])")
fc clip.audioGain "{\"clips\":[$cb],\"mode\":\"set\",\"db\":-2}" >/dev/null
fc sequence.applyAudioTransition "{\"clip\":$cb,\"effect\":\"constant_power\",\"edge\":\"in\",\"frames\":24,\"align\":\"start\"}" >/dev/null
fc sequence.applyAudioTransition "{\"clip\":$cb,\"effect\":\"constant_power\",\"edge\":\"out\",\"frames\":24,\"align\":\"end\"}" >/dev/null
fc clip.rename "{\"clip\":$cb,\"name\":\"ambience boarding (from source clip)\"}" >/dev/null

G="$V/Seagulls Sound Effect - Sound Effect Direct.mp3"
gi=$(fc file.import "{\"paths\":[\"$G\"]}" | python3 -c "import sys,json; print(json.load(sys.stdin)['items'][0])")
fc sequence.addTracks '{"video":0,"audio":1}' >/dev/null
g1=$(fc timeline.place "{\"item\":$gi,\"track\":\"A4\",\"time\":0,\"insert\":false,\"video\":false,\"sourceIn\":{\"seconds\":1.0},\"duration\":{\"frame\":444}}" | python3 -c "import sys,json; print(json.load(sys.stdin)['clips'][0])")
g2=$(fc timeline.place "{\"item\":$gi,\"track\":\"A4\",\"time\":$(T 58.4),\"insert\":false,\"video\":false,\"sourceIn\":{\"seconds\":0.5},\"duration\":{\"frame\":474}}" | python3 -c "import sys,json; print(json.load(sys.stdin)['clips'][0])")
for g in $g1 $g2; do
  fc clip.audioGain "{\"clips\":[$g],\"mode\":\"set\",\"db\":-12}" >/dev/null
  fc sequence.applyAudioTransition "{\"clip\":$g,\"effect\":\"constant_power\",\"edge\":\"in\",\"frames\":24,\"align\":\"start\"}" >/dev/null
  fc sequence.applyAudioTransition "{\"clip\":$g,\"effect\":\"constant_power\",\"edge\":\"out\",\"frames\":45,\"align\":\"end\"}" >/dev/null
  fc clip.rename "{\"clip\":$g,\"name\":\"seagulls (Sound Effect Direct)\"}" >/dev/null
done
echo "seagulls: $g1 $g2"
