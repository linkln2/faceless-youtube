# Cruise map renderer (TripTrail + overrides)

Renders an itinerary to a 1080×1920, 60 fps, Rec.709 H.264 MP4 with headless Chrome. Nothing needs installing beyond Chrome, Python 3 with Pillow, and ffmpeg.

```sh
./render.sh japan-korea-cruise            # full cruise -> out/japan-korea-cruise.mp4  (~15 min)
./render.sh japan-korea-cruise 0-2        # quick test: stops 0..2 only
python3 tools/route_check.py itineraries/japan-korea-cruise.json --port-km 0 --img out/routecheck   # land check
python3 tools/qc.py out/japan-korea-cruise.mp4                                                       # technical QC + sheets
tools/filmcraft_check.sh out/japan-korea-cruise.mp4                                                  # headless FilmCraft import test
```

## Itinerary format (`itineraries/*.json`)

- `vessel`: the ship name shown under the ship.
- `stops[]`: `name`, `country` (`JP` or `KR` have flags), `lng`, `lat`, `mode: "ship"`. Each stop also has a `via` list of `[lng, lat]` water waypoints for the leg *arriving* at that stop. The route is smoothed with centripetal Catmull-Rom; the same maths is used in `poc-overrides.js` and `tools/route_check.py`.
- `settings` fields:
  - `pace`: higher is faster, 1 is about 50 s for 8 legs
  - `accent`: route colour
  - `fps`: 30 or 60
  - `imagery`: `nasa` (default, commercial-safe) or `esri` (TripTrail default; **not cleared for monetised use**)
  - `shipImage`: optional top-down PNG with the bow pointing up

New cruise: copy the JSON and add ports and draft `via` points. Then run `route_check.py` until it reports `land samples 0`. Use `tools/ascii_mask.py <lng> <lat>` to see the land/water mask around a harbour.

## Layout
- `triptrail/`: upstream TripTrail @ a6ce96e (MIT), unmodified. `poc.html` is index.html plus one script tag.
- `poc-overrides.js`: routing, ship, labels, flags, km counter, timeline, camera smoothing, automation.
- `serve.py`: local server. Builds the NASA imagery tiles (Blue Marble colour + ASTER 30 m terrain shading on land, split by the OSM land mask) and receives the MP4.
- `tools/`: tile helpers, route checker, ASCII mask, QC, FilmCraft check.
- `out/`: renders, telemetry, QC (`out/qc/<name>/`), route-check images, tile cache (`out/.tilecache`, safe to delete).
