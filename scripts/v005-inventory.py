#!/usr/bin/env python3
"""Inventory every v005 media asset (ffprobe + visual description from frame review)
and record where each one is used in the FilmCraft timeline.

Writes production/asset-inventory.json and production/contact-sheets/*.jpg
Usage: python3 scripts/v005-inventory.py <sequence.json from `inspect sequence`>
"""
import glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "videos", "v005-november-17-blackout")
PROD = os.path.join(VID, "production")
TPS = 254016000000

# What each file actually shows (from reviewing frames at start/middle/end), not its filename.
SEEN = {
    "Blackout_spreading_across_Manhattan_074945cd.mp4": "Aerial Manhattan at blue hour, Empire State Building; city lit, then large parts dim over ~8 s. Real blackout progression.",
    "Citywide_blackout_spreads_across…_74b737e2.mp4": "High aerial over a dense lit grid city; from ~2.5 s the right half of the city goes dark while the left stays lit. Best 'cascading failure' shot.",
    "Drone_flying_over_dark_city_d81e5b73.mp4": "Storm clouds and lightning over a fully lit skyline. Despite the name the city is lit: used as the ominous opening.",
    "Family_gathered_around_table_ind…_c6d9c10e.mp4": "Parents and child at a table with candles, bottled water, cans and a portable radio. Warm candlelight.",
    "Nurse_wheels_bed_down_corridor_bf95a2ff.mp4": "Hospital corridor under red emergency exit lights; nurse pushes a bed, doctor with clipboard.",
    "Passengers_waiting_in_dark_airport_4f689925.mp4": "Dim airport hall, departure boards still lit, passengers waiting on benches with phones.",
    "Pedestrians_crossing_wet_interse…_7a722ebc.mp4": "Busy wet intersection at night, neon shop signs fully lit, traffic and pedestrians. Normal (pre-blackout) city.",
    "Shoppers_in_supermarket_aisle_44920959.mp4": "Supermarket aisle in low light, shoppers with flashlights carrying water packs.",
    "Traffic_navigating_flooded_rainy…_4b435558.mp4": "Rainy neon street with Chinese-language signage, taxis and umbrellas; fully lit. NOT identifiably Tokyo.",
    "Blackout.png": "Storm over a dark Manhattan-style skyline, only scattered lights.",
    "city-blackout.jpeg": "Aerial city at night, mostly dark with a lit district. Looks photographic; possible real news photo - removed from edit.",
    "traffic-disruption.jpeg": "Dark Manhattan intersection, pedestrians, headlights. Looks like a real news photo - removed from edit.",
    "dark-streets.png": "Wet dark street with traffic and people using flashlights.",
    "gas-station.png": "Night fuel station, queue of cars, worried drivers, storm sky.",
    "hospital.png": "Hospital corridor with red emergency light, nurse with bed.",
    "life-no-electricity.jpeg": "Family on living-room floor with flashlights and a radio, rain on window.",
    "no-electricity.png": "Family at table with flashlight, candles, radio, bottled water, canned food, first-aid kit.",
    "office-tower-airtraffic.png": "Operations/control room with a world network map on the wall, operators at screens.",
    "phones-no-power-no-signal.png": "People in the dark looking at phones; low battery and no signal visible.",
    "supermarket.png": "Dark supermarket, people grabbing bottled water, emergency light.",
    "airport.png": "Dark airport terminal, stranded passengers sitting on the floor.",
    "scene_01.jpg": "Duplicate of Blackout.png (storm skyline).",
    "scene_02.jpg": "Duplicate of no-electricity.png (family with radio and candles).",
    "scene_03.jpg": "Duplicate of hospital.png.",
    "scene_04.jpg": "Duplicate of airport.png.",
    "scene_05.jpg": "Duplicate of supermarket.png.",
    "scene_06.jpg": "Duplicate of dark-streets.png.",
    "scene_07.jpg": "Duplicate of office-tower-airtraffic.png.",
    "scene_08.jpg": "Duplicate of phones-no-power-no-signal.png.",
    "scene_09.jpg": "Duplicate of gas-station.png.",
    "scene_10.jpg": "Hopeful dawn over a city, people on a balcony wrapped in blankets.",
    "scene_11.jpg": "Night street crowd with phone flashlights, dark buildings.",
    "scene_12.jpg": "Dark urban street, crowd and headlights.",
    "scene_13.jpg": "Gas station at night, line of cars, single canopy light.",
    "scene_14.jpg": "Dark street with police lights in the distance, crowd.",
    "scene_15.jpg": "Wide aerial of a dark skyline under storm clouds, river reflections.",
    "scene_16.jpg": "Crowded dark supermarket, people loading carts with water.",
    "scene_17.jpg": "Dark airport terminal with crowds, red exit light.",
    "scene_18.jpg": "Operating room: surgeons working under the surgical light, red emergency light.",
    "scene_19.jpg": "Operating room, second angle.",
    "scene_20.jpg": "Dim hall with people lit by phones (station/terminal).",
    "scene_21.jpg": "People with phones and flashlights in a dark terminal.",
    "scene_22.jpg": "Apartment stairwell, neighbors with flashlights and a candle.",
    "scene_23.jpg": "Emergency room in red light, staff around a patient.",
    "scene_24.jpg": "Dark city skyline under blue-grey sky, few lights.",
    "scene_25.jpg": "Dark supermarket checkout, people with flashlights.",
    "scene_26.jpg": "Daytime queue of cars at a fuel station, overcast.",
    "scene_27.jpg": "Family at table with lantern, first-aid kit and supplies.",
    "scene_28.jpg": "Dark terminal, people waiting with luggage.",
}


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,format_name:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
                        "-of", "json", p], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    out = {"format": d.get("format", {}).get("format_name"), "duration": float(d.get("format", {}).get("duration", 0) or 0)}
    for s in d.get("streams", []):
        if s["codec_type"] == "video":
            w, h = s.get("width"), s.get("height")
            num, den = (s.get("r_frame_rate") or "0/1").split("/")
            out.update(video_codec=s.get("codec_name"), width=w, height=h,
                       fps=round(int(num) / int(den), 3) if int(den) else None,
                       aspect=f"{w}:{h}" if w and h else None)
        elif s["codec_type"] == "audio":
            out.update(audio_codec=s.get("codec_name"), sample_rate=s.get("sample_rate"), channels=s.get("channels"))
    if out.get("format") in ("png_pipe", "image2", "jpeg_pipe", "webp_pipe"):
        out["duration"] = None
    return out


def main():
    seq = json.load(open(sys.argv[1]))
    usage = {}
    for t in seq["video"] + seq["audio"]:
        for c in t["items"]:
            usage.setdefault(c.get("source") or c.get("name"), []).append(
                {"track": t["name"], "clip": c["name"], "start": round(c["start"] / TPS, 2), "end": round(c["end"] / TPS, 2)})
    # clip names carry the slot and asset key; map asset key -> filename via the placement scripts
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("pm", os.path.join(ROOT, "scripts", "v005-place-media.py"))
    pm = importlib.util.module_from_spec(spec); spec.loader.exec_module(pm)
    key2file = {**{k: v for k, v in pm.V.items()}, **{k: v for k, v in pm.I.items()}}
    used = {}
    for t in seq["video"]:
        for c in t["items"]:
            parts = c["name"].split()
            if parts[0] in ("VID", "IMG") and len(parts) >= 3:
                f = key2file.get(parts[2], parts[2])
                used.setdefault(f, []).append({"slot": parts[1], "start": round(c["start"] / TPS, 2),
                                               "end": round(c["end"] / TPS, 2), "reverse": "rev" in parts})
            elif parts[0] == "GFX":
                used.setdefault(f"gfx_{parts[1]}.mp4", []).append({"slot": parts[1], "start": round(c["start"] / TPS, 2)})
            else:
                used.setdefault(c["name"], []).append({"track": t["name"], "start": round(c["start"] / TPS, 2)})
    for t in seq["audio"]:
        for c in t["items"]:
            used.setdefault(c["name"], []).append({"track": t["name"], "start": round(c["start"] / TPS, 2)})

    groups = {
        "ai_video": sorted(glob.glob(os.path.join(VID, "assets", "ai-video", "*"))),
        "ai_images": sorted(glob.glob(os.path.join(VID, "assets", "ai-images", "*"))),
        "pack_cards": sorted(glob.glob(os.path.join(VID, "assets", "graphics", "*.png"))),
        "motion_graphics": sorted(glob.glob(os.path.join(VID, "assets", "motion-graphics", "*"))),
        "overlays": sorted(glob.glob(os.path.join(VID, "assets", "overlays", "*"))),
        "narration": [os.path.join(VID, "voiceover.wav")] + sorted(glob.glob(os.path.join(VID, "audio", "*.wav"))),
        "music": sorted(glob.glob(os.path.join(ROOT, "shared", "music", "v005-*"))),
        "sfx": sorted(glob.glob(os.path.join(ROOT, "shared", "sfx", "v005-*"))),
    }
    inv = {"generated_by": "scripts/v005-inventory.py", "originals_folder": "17.11.26/ (untouched; edit uses copies in assets/)",
           "groups": {}}
    for g, files in groups.items():
        rows = []
        for p in files:
            name = os.path.basename(p)
            row = {"file": os.path.relpath(p, ROOT), **probe(p)}
            if name in SEEN:
                row["content"] = SEEN[name]
            row["used_in"] = used.get(name, [])
            if g == "pack_cards" and not row["used_in"]:
                row["note"] = "static pack card; replaced by animated HyperFrames graphics"
            rows.append(row)
        inv["groups"][g] = rows
    unused = [r["file"] for g in ("ai_video", "ai_images") for r in inv["groups"][g] if not r["used_in"]]
    inv["unused_footage"] = unused
    os.makedirs(PROD, exist_ok=True)
    json.dump(inv, open(os.path.join(PROD, "asset-inventory.json"), "w"), indent=1, ensure_ascii=False)
    print({g: len(v) for g, v in inv["groups"].items()}, "unused footage:", len(unused))


if __name__ == "__main__":
    main()
