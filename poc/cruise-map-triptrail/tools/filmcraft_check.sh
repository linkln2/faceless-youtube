#!/bin/zsh
# Import an MP4 into a throwaway FilmCraft project (headless), build a sequence from it,
# and render a few frames. Touches nothing outside out/filmcraft-check/.
# Usage: tools/filmcraft_check.sh out/<name>.mp4
set -eu
F=${1:A}; D=${0:A:h}/../out/filmcraft-check; mkdir -p $D; D=${D:A}
N=${F:t:r}; P=$D/$N.fcproj; rm -f $P
filmcraft-cli --compact probe "$F" > $D/$N.probe.json
cat > $D/$N.jsonl <<J
{"id":"file.newProject","params":{"name":"$N-import-check"}}
{"id":"file.import","params":{"paths":["$F"]}}
{"id":"file.newSequenceFromClip","params":{"items":[1]}}
J
filmcraft-cli --compact --save-as $P run $D/$N.jsonl
filmcraft-cli --compact --project $P inspect sequence | python3 -c "import sys,json; d=json.load(sys.stdin); s=d.get('settings',d); print(json.dumps({'durationFrames':d.get('durationFrames'),'fps':s.get('frame_rate'),'size':[s.get('width'),s.get('height')],'color':s.get('color'),'preset':s.get('preset')}))" > $D/$N.sequence.json
for s in "$@[2,-1]" 2 20 40; do [[ -n $s ]] && filmcraft-cli --project $P render --seconds $s --out $D/$N-frame-$s.png --scale 0.25 | tail -1; done
filmcraft-cli bench-decode "$F" | tail -2
cat $D/$N.sequence.json
