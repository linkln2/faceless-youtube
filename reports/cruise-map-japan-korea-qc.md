# Japan & South Korea cruise map: final render and QC

Date: 2026-11-20 · Builds on [cruise-map-animation-evaluation.md](cruise-map-animation-evaluation.md)

## Deliverables

| | |
|---|---|
| Final MP4 | [poc/cruise-map-triptrail/out/japan-korea-cruise.mp4](../poc/cruise-map-triptrail/out/japan-korea-cruise.mp4) (51.5 s, 1080×1920, 60 fps, H.264 High, Rec.709, 12.5 Mb/s, no audio). Revision 2 removes the Landsat striping |
| Itinerary (reusable) | [itineraries/japan-korea-cruise.json](../poc/cruise-map-triptrail/itineraries/japan-korea-cruise.json) |
| Render command | `cd poc/cruise-map-triptrail && ./render.sh japan-korea-cruise` (about 15 min) |
| Contact sheet | [out/qc/japan-korea-cruise/contact-sheet.jpg](../poc/cruise-map-triptrail/out/qc/japan-korea-cruise/contact-sheet.jpg) (every 2 s) |
| Port sheet | [out/qc/japan-korea-cruise/ports-sheet.jpg](../poc/cruise-map-triptrail/out/qc/japan-korea-cruise/ports-sheet.jpg) (each arrival) |
| QC data | [qc.json](../poc/cruise-map-triptrail/out/qc/japan-korea-cruise/qc.json), [telemetry](../poc/cruise-map-triptrail/out/japan-korea-cruise.telemetry.json) (every frame: camera, ship, heading, km) |
| Route checks | [out/routecheck/](../poc/cruise-map-triptrail/out/routecheck/) (leg overviews plus close-ups of Tokyo/Uraga, Muroran, Nagashima/Yatsushiro, Osaka) |

TripTrail's upstream files are unchanged. No FilmCraft project or production export was touched; the FilmCraft test used a throwaway project in `out/filmcraft-check/`.

## Routes

Every leg uses curated water waypoints. They are checked every 200 m against NASA GIBS's OpenStreetMap land/water mask (about 200 m per pixel), right up to each berth. **Result: 0 land samples on all 8 legs.**

| Leg | km | Notable passages |
|---|---|---|
| Tokyo → Muroran | 1,041 | Tokyo port channel, east of Haneda runway D, Uraga Channel west of the Futtsu sea forts, around Cape Nojima, Pacific coast, Uchiura Bay, Muroran harbour from the west |
| Muroran → Sakata | 464 | Tsugaru Strait |
| Sakata → Kanazawa | 464 | East of Awashima and Sado, round the tip of the Noto Peninsula |
| Kanazawa → Busan | 771 | Sea of Japan, Korea Strait, Busan cruise terminal (Yeongdo) |
| Busan → Yatsushiro | 451 | East of Tsushima, west of Iki and Hirado, Nagashima Strait, west of Shishijima, east of Goshoura, Yatsushiro Sea |
| Yatsushiro → Kochi | 722 | Same strait outbound, round Cape Sata and Cape Ashizuri, Tosa Bay |
| Kochi → Osaka | 286 | South of Cape Muroto, Kitan Strait, Osaka Bay, Tempozan through the breakwater gap |
| Osaka → Tokyo | 706 | Kii Channel, Cape Shionomisaki, Enshu-nada, south of Irozaki, between Izu and Izu Oshima, Uraga Channel |
| **Total** | **4,906** | Calculated along the drawn route; this is what the km counter shows |

The Amakusa/Yatsushiro entrance was routed through the Nagashima Strait, which has no bridge; the bridged Kuronoseto and Amakusa passages were avoided. Port pins sit at the cruise terminals or harbour basins, so treat them as close approximations, not exact berths.

## Visual changes against the PoC

- **Ship:** 25% larger (85 px), top-down, with a drop shadow. Its heading follows the route's local direction (±4 km), eased and capped at 220°/s, and it settles into its docking direction on arrival. It no longer disappears between legs.
- **Route:** bright red (`#ff1a1a`), 5 px core with a casing and glow, revealed progressively. Full geometry, with no simplification in narrow straits.
- **Port labels:** white pills with dark 40 px bold text and the country flag. Each pops in on arrival; earlier ports stay smaller. Labels are kept inside safe margins for the Shorts UI (top 150 px, bottom 380 px, right-hand button column).
- **Flags:** a rail at the top left. Japan shows from the start; South Korea is added on arrival at Busan. Both are drawn in code from the official proportions; no third-party artwork.
- **Ship name and km counter:** "MSC Bellissima" with a red counter pill, both under the ship. The counter runs 0 → 4,906 km from the measured route.
- **Camera:** overview, then a dive into Tokyo with a short hold. For each leg: pull out, track the ship, ease in on arrival, hold about 0.85 s. Finale: pull back to the full loop with every port labelled. The whole camera path is Gaussian-smoothed (σ 0.26 s), with no pitch or rotation.

## Imagery and licensing

| Source | Terms | Used |
|---|---|---|
| Esri World Imagery (TripTrail default) | Esri's FAQ: needs Esri software or an **ArcGIS Online subscription**; Living Atlas content may not be used commercially without contacting Esri | **No.** Still available as `imagery: "esri"` for internal previews only |
| EOX Sentinel-2 cloudless | As of June 2026, commercial use needs a **paid EOX commercial licence** (all years) | No |
| **NASA GIBS: Blue Marble (colour, land and sea), ASTER GDEM 30 m hillshade (land relief), OSM land/water mask** | NASA and METI ASTER data is free to use with credit. The mask derives from OpenStreetMap data (ODbL, credit required) | **Yes** |
| Landsat WELD (used in revision 1) | Public domain | **Dropped**: Landsat 7 sensor artefacts showed as diagonal stripes, for example near Muroran |

Suggested description credit: *"Imagery: NASA Blue Marble; terrain: NASA/METI ASTER GDEM; via NASA GIBS. Coastline mask © OpenStreetMap contributors."*

**Sharpness:** the map previously used blurry tiles upscaled 2× on the high-density canvas. Imagery now loads one zoom level deeper, so it's never upscaled on the 1080×1920 frame. Colour comes from 500 m Blue Marble everywhere, which is seamless and stripe-free. Land sharpness comes from 30 m ASTER terrain shading, so mountains and valleys stay crisp at port zoom. The sea keeps Blue Marble's ocean-floor relief.

## QC results (`tools/qc.py`)

| Check | Result |
|---|---|
| Resolution, frame rate, codec | 1080×1920, 60/1 fps, H.264 High, yuv420p, tagged BT.709 ✅ |
| Frame count | 3,088 decoded = 3,088 expected from the timeline ✅ |
| Dropped frames / timing | All frame steps exactly 1/60 s, 0 irregular ✅ |
| Duplicate frames | No frames repeated in time. 15 frames are identical in content at 0.28–0.52 s, because the opening overview holds still for a quarter of a second ✅ |
| Blank or black frames | Luma 46.2–70.2, largest frame-to-frame jump 1.14, 0 dark frames ✅ |
| Missing map tiles | 0 blank tile blocks in 206 scanned frames; 0 tile-wait timeouts; 0 upstream failures; 0 fallback tiles ✅ |
| Port order | Tokyo 1.3 s → Muroran 7.8 → Sakata 13.0 → Kanazawa 18.2 → Busan 24.1 → Yatsushiro 29.2 → Kochi 35.0 → Osaka 40.0 → Tokyo 45.9 ✅ |
| Route on water | 0 land samples (route checker) ✅ |
| km counter | 0 → 4,906.2 km, never decreases, equals the route total ✅ |
| Camera pan | Peak 0.56 screen heights/s; acceleration peak 0.73/s² ✅ |
| Camera zoom | Peak 2.5 zoom levels/s; moves between legs now last long enough for their zoom change (about 1.8 levels/s) ✅ |
| Ship turning | Peak 220°/s (the cap), reached in tight harbour turns; no snaps ✅ |
| FilmCraft | `probe` OK (Rec.709, 60 fps); imported headlessly; *Sequence From Clip* gives a 1080×1920 60 fps Rec.709 sequence of 3,088 frames; frames at 2, 20 and 40 s render ✅ |

## Remaining limitations

1. **Colour resolution:** colour is 500 m Blue Marble, so land detail at close zoom comes from the terrain shading, not photographic detail. Cities and fields show as broad tones; there are no buildings or roads. This is the trade-off for stripe-free, commercially safe imagery.
2. **Coastline at close zoom:** the land mask is about 200 m per pixel, so the edge of the terrain shading is slightly soft in tight harbour views. It isn't noticeable at normal zoom.
3. **Harbour accuracy:** the land check uses a mask of about 200 m per pixel. Breakwaters narrower than that aren't resolved, and the last few hundred metres into a berth are an approximation. They're invisible at the video's zoom levels.
5. **Static credit:** the imagery credit isn't drawn on screen. Put it in the video description.
6. **No audio track:** music and SFX are to be added in FilmCraft.
7. **Ship model:** the ship is an original 2D illustration. A custom top-down PNG can replace it (`settings.shipImage`); 3D models aren't supported.
8. **Online sources:** the renderer needs internet access for MapLibre (unpkg), mp4-muxer (jsDelivr) and NASA GIBS on the first render. Tiles are cached afterwards in `out/.tilecache`.
