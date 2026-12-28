# Cruise map animation: evaluation of four GitHub projects

Date: 2026-11-20
Reference video: `~/Downloads/Cruise in Japan & South Korea with MSC Bellissima … (720p, h264).mp4`. It is 720×1280, 30 fps and 29.9 s long. It shows satellite imagery, a thick red route, a top-down ship sprite, a km counter, a ship-name label, pill-shaped port labels and flag icons.

## Recommendation

**Use TripTrail (Fangyuan025/triptrail) as the engine, with a thin override layer.** No new engine is needed.

The PoC works with no installs. It renders **1080×1920, H.264 High, 60 fps** with headless Chrome:
- Video: [poc/cruise-map-triptrail/out/poc-tokyo-muroran-sakata.mp4](../poc/cruise-map-triptrail/out/poc-tokyo-muroran-sakata.mp4) (16.3 s, 976 frames, 12.5 Mb/s, rendered in about 1–2 minutes)
- Frames: [poc-contact-sheet.jpg](../poc/cruise-map-triptrail/out/poc-contact-sheet.jpg), [poc-detail-crops.jpg](../poc/cruise-map-triptrail/out/poc-detail-crops.jpg)

TripTrail's built-in sea routing is **not** accurate enough for Japanese coastal cruises. The PoC replaces it with curated waypoints for each leg (see "Ship routing").

## The four repositories

| | TripTrail | MapMotion Studio | Route Animator | Travel-Animator |
|---|---|---|---|---|
| Repo | Fangyuan025/triptrail | ThanbirTamim/map_motion_studio | WEBGRS/route-animator | arshadakl/Travel-Animator |
| License | **MIT** | **none** | **none** | **none** |
| Activity | 22 commits, last 2026-10-29, 23★ | 50 commits, all on 2026-09-27, 0★ | 12 commits, last 2026-10-15, 0★ | 15 commits, all on 2026-02-19, 0★ |
| Stack | Vanilla JS, one file (2.2k lines), MapLibre 5 from CDN; **no build step** | React/TS/Vite/Zustand; needs `npm install` | Single `index.html`, MapLibre 5, Turf | Next.js 16, React 19, three.js, ~55 deps; needs `pnpm install` |
| Satellite | Esri World Imagery | Esri raster | Esri World Imagery | MapLibre basemaps |
| Ship routing | **Automatic**: Dijkstra over Eurostat SeaRoute network (coarse, see below) | Hand-placed waypoints only ("no free marine routing") | Great-circle arc with a bend (crosses land) | Great circle (`lib/routing.ts`; crosses land) |
| Camera | Scripted, deterministic: look-ahead tracking, zoom arc mid-leg, punch-in on arrival, overview pullback | Keyframes, follow mode, easing | Auto-cinematic zoom per leg, zoom rate limited to 3 levels/s | Basic follow |
| Export | **Offline frame-by-frame WebCodecs → MP4, constant 30/60 fps**, waits for tiles on every frame | Realtime MediaRecorder (drops frames when tiles are slow) | Realtime MediaRecorder | Realtime MediaRecorder, WebM only |
| Vertical 9:16 | Yes | Yes | Yes | No preset |
| Ship artwork | Side-view sailboat glyph, not rotated | Top-down vector ship that rotates | Top-down canvas ship; custom PNG/SVG upload per leg | Simple three.js 3D ship |
| Scriptable | Yes: global functions plus GeoJSON trip format; easy to drive headless | JSON project import, UI-driven | UI only | UI only |
| Extras | Trip file import/export, music muxed as AAC, notes and photos | Text overlays, explosion effects | Flag labels (Twemoji), altitude effect for flights | — |

**Closest to the reference:** TripTrail. It has the satellite look, the red trail, labels that appear on arrival and smooth camera tracking. It is also the only one with deterministic 60 fps MP4 output, an open license and real sea routing. Route Animator looks good too (flag labels, custom icons), but it has no license, records in realtime and draws sea legs as arcs.

**Licensing:** only TripTrail is MIT. The other three have no license file, so by default we have no right to reuse their code.

## TripTrail check results

### Ship routing (point 3)
I ran TripTrail's own `seaRoute` code in Node over the full itinerary. The bundled network has only about 115 vertices in the whole Japan/Korea area, and ports snap to network nodes **18–253 km away**. Results:

| Leg | TripTrail km | Problem |
|---|---|---|
| Tokyo → Muroran | 939 | First segment cuts across the Bōsō Peninsula |
| Muroran → Sakata | 638 | Coarse, but roughly through the Tsugaru Strait |
| Sakata → Kanazawa | **1,763** | Goes around through Kyushu and the Seto Inland Sea, then crosses Honshu by land from Kobe to Kanazawa |
| Kanazawa → Busan | 878 | Crosses Honshu by land (Kanazawa → Kobe) |
| Busan → Yatsushiro | 442 | Last 134 km is a straight line, likely over Amakusa |
| Yatsushiro → Kochi | 686 | Crosses Kyushu, then Shikoku by land to Kochi |
| Kochi → Osaka | 383 | Crosses Shikoku by land |
| Osaka → Tokyo | 829 | Plausible, but the last segment crosses land |

**Fix used in the PoC:** each leg in the itinerary JSON gets an optional `via` list of water waypoints. The override smooths them into a curve (Catmull-Rom, about every 2.5 km). A leg without `via` falls back to TripTrail's router. Drawing about 10–16 waypoints per leg takes a few minutes per new cruise, and the itinerary file can then be reused. In the rendered PoC, both legs stay on water, including the Tokyo Bay exit, the Tsugaru Strait and the approach to Muroran in Uchiura Bay.

A better automatic option would need approval. The `searoute` Python package and Eurostat's denser 5 km / 10 km marine networks would cut the hand work. That means a new download or install, so I didn't try it.

### Camera (point 3)
- The whole video is a pure function of time: intro overview → approach → travel → arrival punch-in → pullback.
- During a leg the camera leads the ship by up to 20% of the leg and pulls back 0.4 zoom levels mid-leg. Approach and arrival moves use ease-in-out.
- In the PoC frames I saw no jumps.
- Zoom per leg is fitted automatically to the leg's bounding box. There is no per-leg zoom override, so changing that needs another small override.

### Export quality (point 3)
- WebCodecs H.264 High at 60 fps, 1080×1920, about 12.5 Mb/s, no watermark, no UI in the frame.
- Each frame waits for map tiles before encoding, and a tile pre-warm pass runs first, so the output doesn't stutter.
- Pixel format is yuv420p. The MP4 carries no colour tags; FilmCraft should treat it as Rec.709.

### Custom cruise ship model (point 4)
- TripTrail itself has no custom-icon support, and its boat glyph is a side-view sailboat that doesn't rotate.
- The PoC adds a `ship` mode with an original top-down cruise-ship vector. It rotates with heading and stays flat on the water (no plane-style "altitude" growth). It has a drop shadow and outline.
- **Custom image support:** set `"shipImage": "path/to/ship.png"` in the itinerary `settings`. Use a top-down PNG or SVG, bow pointing up, transparent background. The outline and shadow silhouettes are generated from its alpha channel. This is 2D only; a real 3D model would need a different renderer.

### Automation (point 5)
Driven entirely by configuration, with no UI clicks and no installs:

```sh
cd poc/cruise-map-triptrail
./render.sh poc-tokyo-muroran-sakata      # reads itineraries/<name>.json → out/<name>.mp4
```

`render.sh` starts a local stdlib Python server and launches headless Chrome with a temporary profile. `poc-overrides.js` loads the itinerary, renders offline and uploads the MP4 back to the server. The output MP4 can be imported into FilmCraft as a normal clip, under or beside the Google Flow influencer footage. The same pattern works for flights and road trips, because TripTrail's other modes still work.

## Visual limitations

1. **Sea routing needs curated `via` waypoints** for coastal Japanese itineraries (see above). Only the two PoC legs have been drawn so far. The other six legs in [itineraries/japan-korea-cruise.json](../poc/cruise-map-triptrail/itineraries/japan-korea-cruise.json) have no `via` yet and would render across land.
2. **The ship is smaller than in the reference**: about 68 px long at 1080 wide, against about 90 px in the reference at the same scale. The size is hard-coded in TripTrail's `drawScene`; changing it means overriding that function (about 40 lines).
3. **Missing elements from the reference:** km counter, ship-name label, flag icons, light-coloured label pills. These would be canvas overlays in the override file, or they could be added in FilmCraft as titles. Flags would need an approved flag image source.
4. **Satellite imagery:** Esri World Imagery is sharp at regional zooms and soft when zoomed close into ports. Its terms of use for commercial or monetised video should be checked; credit "Imagery © Esri, Maxar, Earthstar Geographics".
5. **Fonts** use system-ui (San Francisco on macOS). The glyph server is MapLibre's demo server, but no map text layers are used.
6. **Pacing:** the intro holds a static overview for about 2.5 s, and each leg lasts 2.2–7 s depending on distance. At pace 0.8 the full 8-leg cruise should come out around 45–55 s; this estimate hasn't been rendered.
7. There's no country-border or sea-name overlay like the reference's "East Sea / Sea of Japan" text, which comes from the reference app's basemap labels.

## Dependencies

Nothing was installed. Runtime needs:
- Google Chrome (already installed), Python 3 stdlib, ffprobe (already installed).
- Network access to Esri tiles, unpkg (MapLibre 5.6.0), jsDelivr (mp4-muxer 5.2.1) and the MapLibre demo glyphs. Offline use would mean vendoring MapLibre and mp4-muxer locally (both small).
- Optional and needing approval: `searoute` / Eurostat 5 km marine network for automatic routing.

## Files

- [poc/cruise-map-triptrail/triptrail/](../poc/cruise-map-triptrail/triptrail/): TripTrail @ `a6ce96e`, vendored unmodified (MIT). The only addition is `poc.html`, which is `index.html` plus one script tag.
- [poc/cruise-map-triptrail/poc-overrides.js](../poc/cruise-map-triptrail/poc-overrides.js): ship mode, curated routing, layout, automation.
- [poc/cruise-map-triptrail/itineraries/](../poc/cruise-map-triptrail/itineraries/): itinerary configs.
- [poc/cruise-map-triptrail/render.sh](../poc/cruise-map-triptrail/render.sh), [serve.py](../poc/cruise-map-triptrail/serve.py): headless render.

FilmCraft production files and video folders were not touched.

## Suggested next steps

1. Draw `via` waypoints for the remaining six legs and check them on a rendered contact sheet.
2. Add the overlays: larger ship, km counter, ship name, light label pills, and optionally flags.
3. Render the full itinerary at 60 fps and import it into a FilmCraft project with the influencer footage.
