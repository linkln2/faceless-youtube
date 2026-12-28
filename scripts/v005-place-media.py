#!/usr/bin/env python3
"""Fill every v005 footage slot (V2 clips named 'PH ...' or 'IMG ...') with the user's
AI videos and images. A slot may hold several pieces; its time is split evenly.

Videos: muted, fill frame, gentle push-in; slowed (never below 70 %) when a piece is
longer than the clip; 'rev' plays it backwards (lights coming back on).
Images: fill frame + Ken Burns move.
Re-runnable: it always rebuilds the footage slots from SLOTS.
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "videos", "v005-november-17-blackout")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS = 254016000000
FPS = 30

V = {  # assets/ai-video
    "drone": "Drone_flying_over_dark_city_d81e5b73.mp4",
    "man": "Blackout_spreading_across_Manhattan_074945cd.mp4",
    "city": "Citywide_blackout_spreads_across…_74b737e2.mp4",
    "fam": "Family_gathered_around_table_ind…_c6d9c10e.mp4",
    "nurse": "Nurse_wheels_bed_down_corridor_bf95a2ff.mp4",
    "air": "Passengers_waiting_in_dark_airport_4f689925.mp4",
    "ped": "Pedestrians_crossing_wet_interse…_7a722ebc.mp4",
    "shop": "Shoppers_in_supermarket_aisle_44920959.mp4",
    "traf": "Traffic_navigating_flooded_rainy…_4b435558.mp4",
    # round 3 (user batch 2026-11-16 evening); missiles / nuclear / looting clips deliberately excluded
    "atc": "Air_traffic_controllers_managing…_2647c61b.mp4",
    "world": "Blackout_spreading_across_world_…_fe31f519.mp4",
    "engine": "Commercial_aircraft_engine_power…_b07e0a43.mp4",
    "cash": "Customers_paying_cash_during_bla…_9a7c2903.mp4",
    "drivers": "Drivers_talking_in_stopped_cars_f04e991f.mp4",
    "engineers": "Engineers_monitoring_power_netwo…_4ce03f90.mp4",
    "gather": "People_gathering_on_night_street_12397253.mp4",
    "search": "People_searching_for_phone_recep…_9dc7be79.mp4",
    "dawn": "People_watching_city_at_dawn_d9b72f53.mp4",
    "station": "Person_exits_vehicle_at_station_390962b6.mp4",
    "packing": "Person_packing_emergency_surviva…_893df5b2.mp4",
    "residents": "Residents_struggling_during_wint…_8ce27878.mp4",
    "groceries": "Shoppers_loading_groceries_in_carts_bb983078.mp4",
    "stranded": "Stranded_passengers_crowd_airpor…_119333c6.mp4",
    "surgeon": "Surgeon_adjusts_stance_for_proce…_05cf8bcd.mp4",
    "surgical": "Surgical_team_continuing_medical…_22e6a12d.mp4",
    "landing": "Airplane_landing_during_runway_b…_82bad86a.mp4",
    "fire": "Firefighters_evacuating_passenge…_fe1b2c43.mp4",
    "pednav": "Pedestrians_navigate_stopped_veh…_586a985d.mp4",
    "commuters": "Commuters_pause_at_dark_intersec…_9f7d277b.mp4",
    "passphone": "Passenger_looking_at_mobile_phone_a2180e7e.mp4",
    "moscow": "Blackout_spreading_across_city_4ed1f9fd.mp4",  # Moscow skyline; unlabelled (not in narration)
    # rumor montage (07.04 "rumors fill the gap... a war"), shown under a RUMOR · FICTIONAL IMAGES overlay
    "loot1": "Crowd_looting_store_during_blackout_cf2d2743.mp4",  # store sign framed out (frame=)
    "loot2": "Street_gangs_looting_stores_duri…_5b49b69e.mp4",
    "silo": "Missile_launching_from_desert_silo_e524041f.mp4",
    "milmiss": "Missiles_launching_from_military…_efddcbe3.mp4",
    "missmap": "Missiles_strike_United_States_map_40057154.mp4",
    "nuke": "Nuclear_explosion_strikes_Dubai_…_4a5a6219.mp4",
    # user batch 2026-11-17 00:12
    "ships": "Alien_ships_invading_city_e5878763.mp4",           # craft over a night city (voice audio: muted)
    "darkwave": "Dark_tsunami_rising_offshore_5c512b1f.mp4",     # night beach, wave rising offshore (music: muted)
    "citystrike": "Tsunami_strikes_coastal_city_d3b42936.mp4",   # dusk aerial, wave hits a beach city (music: muted)
}

# Location sound: measured loudness of each clip's own audio (LUFS) -> target level in the mix.
# Ambience/effects sit at about -33 LUFS and dialogue at -36 LUFS (narration is about -21), so the narrator always leads.
# None = muted: the clip's audio is music (would fight the score) or speech that competes with the narration.
CLIP_LUFS = {"drone": -22.5, "pednav": -20.6, "ped": -23.6, "groceries": -32.0, "gather": -24.2, "drivers": -20.8,
             "nurse": -31.1, "surgical": -21.2, "surgeon": -36.4, "atc": -16.2, "landing": -15.3, "air": -24.4,
             "stranded": -18.5, "passphone": -38.2, "cash": -22.0, "shop": -35.0, "fam": -22.0, "residents": -27.8,
             "search": -35.8, "station": -30.6, "fire": -18.1, "engineers": -24.3, "traf": -20.3}
DIALOGUE = {"gather", "drivers", "surgical", "atc", "air", "stranded", "cash", "fam", "fire", "engineers"}
MUTED = {"man", "city", "world", "engine", "commuters", "dawn", "moscow", "packing", "ships", "darkwave", "citystrike",
         "loot1", "loot2", "silo", "milmiss", "missmap", "nuke"}  # war/looting audio would talk over the narrator


def clip_gain(key):
    if key in MUTED or key not in CLIP_LUFS:
        return None
    target = -36.0 if key in DIALOGUE else -33.0
    return round(max(-30.0, min(6.0, target - CLIP_LUFS[key])), 1)
I = {  # assets/ai-images
    "phones": "phones-no-power-no-signal.png", "office": "office-tower-airtraffic.png", "hospital": "hospital.png",
    "airport": "airport.png", "super": "supermarket.png", "gas": "gas-station.png", "life": "life-no-electricity.jpeg",
    "noel": "no-electricity.png", "blackout": "Blackout.png", "dark": "dark-streets.png",
    **{f"s{n:02d}": f"scene_{n:02d}.jpg" for n in range(1, 29)},
    "manlit": "../derived/manhattan-lit-frame0.png",
    "n01": "n01-london-2am.png", "n02": "n02-tokyo-train.png", "n03": "n03-tokyo-screens.png", "n04": "n04-elevator.png",
    "n05": "n05-traffic-lights.png", "n06": "n06-balconies.png", "n06b": "n06-balconies copy.png", "n07": "n07-subway-tunnel.png",
    "n08": "n08-dispatch.png", "n09": "n09-cockpit.png", "n11": "n11-final-approach.png", "n13": "n13-shop-closing.png",
    "n14": "n14-stars.png", "n14b": "n14-stars copy.png", "n20": "n20-garbage.png",
    "n16": "Emergency Relief Centre in a Gymnasium.png", "n17": "Warm Neighbourly Support.png",
    "alien": "alien-craft.jpeg", "nukeimg": "nuklear explosion.jpeg", "n18": "Candlelit Blackout with Oxygen Support.png",  # first (fully lit) frame of the Manhattan clip
}
# slot -> pieces; "v:key" video, "v:key:rev" reversed video, "i:key" image
SLOTS = {  # round 6: every video at (near) full length; images fill what is left. "a+b" merges neighbouring slots.
    "01.01": ["v:drone"],
    "01.02": ["v:ped"],
    "01.03": ["v:groceries"],
    "01.05": ["v:world"],
    "01.06": ["v:traf@5.0", "v:moscow@4.0", "g:01.06:in=9.0"],
    "02.02": ["v:pednav"],
    "02.03": ["v:man@4.0", "v:city:in=1.0"],
    "02.04": ["i:n01"],
    "02.05": ["i:n02", "i:n03"],
    "02.06+02.07": ["g:02.06@9.0", "v:engineers"],
    "03.01": ["v:gather@7.9", "i:s12"],
    "03.03": ["i:n04"],
    "03.04": ["i:n05@2.0", "v:drivers"],
    "03.05": ["i:life"],
    "03.06": ["i:n06@3.2", "v:commuters"],
    "04.02+04.03": ["v:fire@7.9", "i:n07"],
    "04.04": ["i:n08@5.5", "i:s14", "i:s23"],
    "04.05": ["v:nurse", "v:surgical"],
    "05.02": ["v:engine"],
    "05.03": ["v:atc"],
    "05.04": ["i:n09@3.0", "v:air"],
    "05.05": ["i:n11@2.5", "v:landing@7.9", "v:passphone"],
    "05.06": ["v:stranded"],
    "06.01+06.02": ["v:cash@7.9", "i:s25", "i:s16"],
    "06.03": ["i:n13"],
    "06.04": ["v:shop"],
    "06.06": ["i:s27"],
    "07.01": ["i:blackout@2.5", "i:s15"],
    "07.02": ["i:n14b", "i:n14"],
    "07.04": ["v:loot2@4.0", "v:silo@3.8", "v:milmiss@3.7", "v:missmap@3.8", "v:nuke@3.8", "v:loot1:frame=1.4/-162"],
    "07.05": ["v:fam"],
    "07.06": ["i:noel", "v:residents@7.9"],
    "08.02": ["i:s19@3.4", "g:08.02"],
    "08.03": ["i:s24"],
    "08.05": ["v:search"],
    "08.06": ["i:n18@4.8", "v:surgeon@7.9", "i:hospital"],
    "09.02": ["i:super"],
    "09.03+09.04": ["v:station@7.9", "i:n20"],
    "09.05": ["i:n16"],
    "09.06": ["i:n17"],
    "09.07": ["i:s22@6.5", "i:s21@4.5", "v:city:rev"],
    "10.04": ["i:office"],
    "12.01": ["v:packing"],
    "12.02": ["g:12.02"],
    "12.03": ["i:s22"],
    "12.04": ["v:man:rev@6.0", "v:dawn"],
    "04.01": ["g:04.01"],
    "10.06": ["g:10.06"],
}
PLACEHOLDERS = {  # still to be generated (generation-list-v2.md)
    "n16": "n16-relief-center.mp4 · Relief centre in a school sports hall: water, cots, phones charging",
    "n17": "n17-neighbors.mp4 · Neighbour brings food and water to an elderly resident's door",
    "n18": "n18-oxygen.mp4 · Elderly man at home beside a silent oxygen concentrator",
}
MOVES = [(100, 110, 0, 0), (110, 100, 0, 0), (106, 106, -50, 0), (106, 106, 50, 0), (104, 112, 0, -20), (112, 104, 30, 0)]


def fc(cmd, params=None, raw=None):
    out = subprocess.run([CLI] + (raw or ["exec", cmd, json.dumps(params)]), capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"{cmd} failed: {out.stderr or out.stdout}")
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return None


def clip_info(cid):
    s = fc(None, raw=["inspect", "sequence"])
    return next(i for t in s["video"] for i in t["items"] if i["clip"] == cid)


def motion_scale(c):
    mot = next(e for e in c["effects"] if e["effect"] == "motion")["params"]
    return float(mot["scale"]["value"].split("(")[1].rstrip(")"))


def keyframes(cid, base, a, b, move):
    s0, s1, dx, dy = move
    for t, sc in ((a, s0), (b, s1)):
        fc("effects.setParam", {"clip": cid, "effect": "motion", "param": "scale",
                                "value": round(base * sc / 100, 3), "time": t, "keyframe": True})
    if dx or dy:
        for t, sign in ((a, -1), (b, 1)):
            fc("effects.setParam", {"clip": cid, "effect": "motion", "param": "position",
                                    "value": [960 + sign * dx, 540 + sign * dy], "time": t, "keyframe": True})


def main():
    proj = fc(None, raw=["inspect", "project"])
    items = {c["name"]: c["item"] for c in proj["root"]["children"]}
    gfx = sorted({p.split(":")[1].split("@")[0] for ps in SLOTS.values() for p in ps if p.startswith("g:")})
    paths = [os.path.join(VID, "assets", "ai-video", f) for f in V.values()] + \
            [os.path.normpath(os.path.join(VID, "assets", "ai-images", f)) for f in I.values()] + \
            [os.path.join(VID, "assets", "motion-graphics", f"gfx_{g}.mp4") for g in gfx]
    need = [p for p in paths if os.path.basename(p) not in items]
    if need:
        r = fc("file.import", {"paths": need})
        for p, i in zip(need, r["items"]):
            items[os.path.basename(p)] = i
    vid_len = {k: 7.93 for k in V}

    seq = fc(None, raw=["inspect", "sequence"])
    if not any(t["name"] == "Location sound" for t in seq["audio"]):
        if len(seq["audio"]) < 4:
            fc("sequence.addTracks", {"video": 0, "audio": 1})
        fc("timeline.setTrack", {"track": "A4", "name": "Location sound"})
        seq = fc(None, raw=["inspect", "sequence"])
    only_ = set(sys.argv[1:])
    snd = [c["clip"] for t in seq["audio"] if t["name"] == "Location sound" for c in t["items"]
           if c["name"].startswith("SND ") and (not only_ or c["name"].split()[1] in only_)]
    if snd:
        fc("timeline.delete", {"clips": snd})
        seq = fc(None, raw=["inspect", "sequence"])
    v2 = next(t for t in seq["video"] if t["name"] == "Video 2")["items"]
    # group existing footage clips per slot (a slot may already hold several pieces)
    by_slot = {}
    for c in v2:
        parts = c["name"].split()
        in_slots = {x for k in SLOTS for x in k.split("+")}
        if parts[0] in ("PH", "IMG", "VID") or (parts[0] == "GFX" and parts[1] in in_slots):
            by_slot.setdefault(parts[1], []).append(c)
    k = 0
    only = set(sys.argv[1:])
    for slot, pieces in SLOTS.items():
        if only and not (set(slot.split("+")) & only or slot in only):
            continue
        clips = [c for sub in slot.split("+") for c in by_slot.get(sub, [])]
        name_slot = slot.split("+")[0]
        if not clips:
            print("no slot", slot); continue
        f0 = round(min(c["start"] for c in clips) * FPS / TPS)
        f1 = round(max(c["end"] for c in clips) * FPS / TPS)
        fc("timeline.delete", {"clips": [c["clip"] for c in clips]})
        fixed = [round(float(p.split("@")[1]) * FPS) if "@" in p else None for p in pieces]
        free = (f1 - f0 - sum(x for x in fixed if x)) / max(1, sum(1 for x in fixed if x is None))
        bounds = [f0]
        for x in fixed:
            bounds.append(bounds[-1] + (x if x else round(free)))
        bounds[-1] = f1
        for j, p in enumerate(pieces):
            a, b = bounds[j], bounds[j + 1]
            spec = p.split("@")[0].split(":")
            kind, key = spec[0], spec[1]
            opts = spec[2:]
            flag = [o for o in opts if o == "rev"]
            src_in = next((float(o[3:]) for o in opts if o.startswith("in=")), 0.0)
            dur = (b - a) / FPS
            if kind == "ph":
                r = fc("graphics.newText", {"text": f"PLACEHOLDER  ·  MISSING FOOTAGE\n{PLACEHOLDERS[key]}", "position": [260, 470],
                                             "box": [1400, 200], "size": 40, "seconds": dur, "track": 1, "time": a * TPS // FPS})
                fc("graphics.set", {"clip": r["clip"], "layer": 0, "props": {"font": "Inter", "font_style": "Bold", "size": 40,
                                                                             "align": "center", "fill_color": "#f2b544"}})
                fc("clip.rename", {"clip": r["clip"], "name": f"PH {name_slot} {key}"})
                continue
            if kind == "g":
                r = fc("timeline.place", {"item": items[f"gfx_{key}.mp4"], "track": "V2", "time": a * TPS // FPS,
                                          "insert": False, "audio": False, "duration": {"frame": b - a},
                                          "sourceIn": {"seconds": src_in}})
                fc("clip.rename", {"clip": r["clips"][0], "name": f"GFX {key}"})
                continue
            name = V[key] if kind == "v" else os.path.basename(I[key])
            if kind == "v":
                speed = 100.0
                avail = vid_len[key] - src_in
                if dur > avail:
                    speed = max(70.0, 100.0 * (avail - 0.05) / dur)
                place_frames = min(b - a, int(avail * FPS))
                gain = None if flag else clip_gain(key)
                r = fc("timeline.place", {"item": items[name], "track": "V2", "time": a * TPS // FPS, "insert": False,
                                          "audio": gain is not None, "audioTrack": "A4", "duration": {"frame": place_frames},
                                          "sourceIn": {"seconds": src_in}})
                cid = r["clips"][0]
                aid = r["clips"][1] if gain is not None and len(r["clips"]) > 1 else None
                if speed != 100 or flag:
                    # make room: speed change lengthens the clip; trim to the piece afterwards
                    try:
                        fc("clip.speedDuration", {"clips": [cid] + ([aid] if aid else []), "speed": round(speed, 2),
                                                  "reverse": bool(flag), "ripple": False, "maintainPitch": True})
                    except RuntimeError as e:
                        print("speed failed", slot, e)
                c = clip_info(cid)
                end_f = round(c["end"] * FPS / TPS)
                if end_f > b:
                    fc("timeline.trim", {"clip": cid, "edge": "out", "mode": "regular", "deltaFrames": b - end_f, "linked": True})
                elif end_f < b:
                    print(f"note: {slot} piece {j} ends {b - end_f} frames short")
                fc("clip.rename", {"clip": cid, "name": f"VID {name_slot} {key}{' rev' if flag else ''}"})
                if aid:
                    fc("clip.rename", {"clip": aid, "name": f"SND {name_slot} {key}"})
                    fc("clip.audioGain", {"clips": [aid], "mode": "set", "db": gain})
                fc("clip.fillFrame", {"clips": [cid]})
                base = motion_scale(clip_info(cid))
                frame = next((o[6:] for o in opts if o.startswith("frame=")), None)
                if frame:  # reframe to keep something (e.g. a brand sign) out of shot, with a gentle push
                    z, dy = (float(x) for x in frame.split("/"))
                    fc("effects.setParam", {"clip": cid, "effect": "motion", "param": "position", "value": [960, 540 + dy]})
                    keyframes(cid, base * z, a * TPS // FPS + TPS // FPS, b * TPS // FPS - TPS // FPS, (100, 103, 0, 0))
                else:
                    keyframes(cid, base, a * TPS // FPS + TPS // FPS, b * TPS // FPS - TPS // FPS, (100, 104, 0, 0))
            else:
                r = fc("timeline.place", {"item": items[name], "track": "V2", "time": a * TPS // FPS, "insert": False,
                                          "duration": {"frame": b - a}})
                cid = r["clips"][0]
                fc("clip.rename", {"clip": cid, "name": f"IMG {name_slot} {key}"})
                fc("clip.fillFrame", {"clips": [cid]})
                base = motion_scale(clip_info(cid))
                keyframes(cid, base, a * TPS // FPS + TPS // FPS, b * TPS // FPS - TPS // FPS, MOVES[k % len(MOVES)])
                k += 1
    fc("file.save", {})
    print("done")


if __name__ == "__main__":
    main()
