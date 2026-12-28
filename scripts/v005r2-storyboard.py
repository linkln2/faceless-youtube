#!/usr/bin/env python3
"""Revision 2 ("The Day the World Went Dark") storyboard: every shot is anchored to the
spoken narration and lists the media that fill it.

Cue syntax:  "L23"           start of narration line 23 (minus 0.2 s)
             "L19:millions"  the word "millions" inside line 19 (minus 0.15 s)
Pieces use the v005-place-media.py syntax:
    v:key[:rev][:in=s][:frame=z/dy][@dur]   video (muted when its audio is music)
    i:key[@dur]                             still with motion
    g:file[:in=s][@dur]                     motion graphic (assets/motion-graphics/<file>.mp4 or r2 graphics)
    ph:key                                  labelled placeholder for footage still to be generated
A segment runs from its cue to the next segment's cue; fixed (@) pieces keep their length,
the rest share what is left. Writes production/storyboard.json and production/plan.json.
Usage: python3 scripts/v005r2-storyboard.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "videos", "v005-november-17-blackout", "revision-2-world-went-dark")
FPS = 30
END_CARD = 8.0

CH = {"01": "THE NOVEMBER 17 MYSTERY", "02": "THE LIGHTS GO OUT", "03": "NO SIGNAL", "04": "THE VISITORS",
      "05": "THE WAR NO ONE WANTED", "06": "THE WAVE", "07": "THE FIRST 72 HOURS", "08": "WHAT IS REAL"}

SEG = [
    # 01 — mystery and disclaimer (real world, before the scenario)
    ("L0", ["v:drone"], "Opening: storm over a lit city"),
    ("L1", ["v:passphone"], "Viral videos on phones"),
    ("L2", ["v:groceries"], "People stock up"),
    ("L3", ["g:gfx_01.04"], "No credible evidence (fact card)"),
    ("L4:what", ["v:world"], "What would happen if everything stopped"),
    ("L5", ["i:s24@3.0", "v:ships:in=4.0"], "Teaser: blackout, visitors"),
    ("L5:war", ["i:s14@2.4", "v:darkwave:in=4.8"], "Teaser: war, the sea"),
    ("L6", ["g:r2title"], "Title + 'fictional scenario' framing"),
    ("L7:separate", ["v:traf"], "Normal world, last moment before the scenario"),
    # 02 — the lights go out
    ("L8", ["g:gfx_02.01"], "9:07 PM map"),
    ("L9", ["i:manlit@2.4", "v:pednav"], "New York, lit"),
    ("L10", ["v:man@7.9", "v:city:in=1.0"], "Skyline goes dark (hero cascade) + beat"),
    ("L11", ["g:gfx_02.06"], "How a grid failure spreads"),
    ("L12", ["i:n01"], "London 2:07 AM"),
    ("L13", ["i:n02", "i:n03"], "Tokyo train, screens go black"),
    ("L14", ["v:moscow"], "Moscow business district fades"),
    ("L15:engineers", ["v:engineers"], "Control room"),
    ("L16", ["g:gfx_01.06:in=4.0"], "Night side of the Earth goes dark"),
    ("L17", ["i:s15", "i:dark", "i:blackout"], "It takes seconds / days (+ chapter beat)"),
    # 03 — no signal
    ("L18", ["v:gather", "i:phones@2.4"], "Everyone reaches for a phone"),
    ("L19:millions", ["g:gfx_04.01:in=3.5@8.0", "v:search"], "Network overload, then no signal (+ beat)"),
    ("L20", ["i:n04"], "Elevators stop"),
    ("L21", ["i:n05@2.6", "v:drivers"], "Traffic lights blank, drivers talk"),
    ("L22", ["i:n06@2.4", "i:s11@2.2", "v:commuters"], "Balconies and street (+ beat)"),
    ("L23", ["i:n07@2.4", "v:fire"], "Tunnel evacuation"),
    ("L24", ["i:n08@2.6", "v:nurse"], "Call centers, hospitals"),
    ("L25", ["v:engine", "i:n09@2.4"], "Aircraft make their own electricity"),
    ("L26", ["v:atc@5.2", "i:n11@2.4", "v:landing"], "Control tower, landing (+ beat)"),
    ("L27", ["v:stranded@6.0", "i:airport@2.3", "i:s25"], "Terminals fill; card readers down (+ beat)"),
    # 04 — the visitors (fiction)
    ("L28", ["i:n14b"], "The sky changes"),
    ("L29", ["i:n14"], "Milky Way over a dark city"),
    ("L30", ["g:r2lights"], "Lights that are not aircraft (animation over the Milky Way image)"),
    ("L31", ["g:r2visitors"], "Shapes over New York, London, Tokyo (map)"),
    ("L32", ["v:ships"], "Craft over the city (hero) + beat"),
    ("L33", ["v:fam@7.9", "i:life", "i:noel"], "Families around battery radios (+ beat)"),
    ("L34", ["i:n06b", "i:s20", "i:s22"], "Balconies, whispers on the stairs"),
    ("L35", ["v:air"], "Did they cause it?"),
    ("L37", ["i:s21@2.6", "i:s28", "i:n13"], "Rumors fill the gap; shops close (RUMOR overlay)"),
    ("L38", ["v:loot2@7.9", "v:loot1:frame=1.4/-162"], "Chaos, stores emptied (+ beat)"),
    ("L39", ["i:office@3.0", "i:s07"], "Governments read lights as threats"),
    ("L40", ["g:r2radar"], "Unknown contacts on radar (fictional display)"),
    # 05 — the war no one wanted (fiction + real physics)
    ("L41", ["g:r2warn"], "Early-warning screen (fictional)"),
    ("L42", ["g:r2petrov"], "1983: Stanislav Petrov (real)"),
    ("L43", ["i:s23@2.4", "v:engineers:in=2.5"], "No Petrov; leaders cannot confirm"),
    ("L45", ["v:silo@5.0", "v:milmiss@5.0", "v:missmap"], "Silos, launchers, target maps (+ beat)"),
    ("L46", ["v:nuke"], "Detonation (+ beat)"),
    ("L47", ["i:nukeimg@2.8", "g:r2effects"], "This part is fiction; nuclear effects"),
    ("L49", ["g:r2emp"], "EMP; Starfish Prime 1962 (real)"),
    ("L51", ["g:r2radio"], "Contact on old radio channels (fictional display)"),
    ("L52", ["i:s19@2.6", "i:s17"], "Launches stop, damage done (+ chapter beat)"),
    # 06 — the wave (earthquake-triggered tsunami)
    ("L53", ["g:r2cascadia"], "Pacific Northwest coast; Cascadia Subduction Zone; 1700 tsunami to Japan"),
    ("L56", ["g:r2quake@5.0", "g:r2recede"], "Shaking (seismograph); sea draws back (+ beat)"),
    ("L57", ["g:r2speed"], "Tsunami speed, arrival in ~15 min, first wave not largest"),
    ("L60", ["v:darkwave"], "Wave rising offshore at night"),
    ("L61", ["v:citystrike"], "The wave strikes a coastal city (+ chapter beat)"),
    # 07 — the first 72 hours
    ("L62", ["g:gfx_09.01"], "+72:00"),
    ("L63", ["v:cash@7.0", "i:super", "i:s16"], "Food gone, cash only (+ beat)"),
    ("L64", ["v:station@6.0", "i:s13", "i:gas"], "Fuel queues (+ beat)"),
    ("L65", ["i:n20@2.6", "v:residents"], "Garbage, water pressure (+ beat)"),
    ("L66", ["i:n18@3.2", "v:surgeon@7.9", "i:hospital"], "People who depend on electricity (+ beat)"),
    ("L67", ["i:n16@3.6", "v:surgical@7.9", "i:s18"], "Relief centers, operating rooms (+ beat)"),
    ("L68", ["i:n17@3.4", "v:shop"], "Neighbors, sharing food (+ beat)"),
    ("L69", ["i:s26@2.2", "i:s10", "i:s12"], "Most people help"),
    ("L70", ["v:city:rev"], "Districts flicker back (+ chapter beat)"),
    # 08 — what is real
    ("L71", ["v:ped"], "Real world: none of this will happen"),
    ("L73", ["g:gfx_11.01@3.0", "g:gfx_11.03"], "Fact check; FCC/FEMA test"),
    ("L73:communications#2", ["g:gfx_11.04"], "EAS test card (recreated illustration)"),
    ("L74", ["g:gfx_11.02:in=7.0"], "The Simpsons episode is fiction"),
    ("L75", ["g:gfx_10.02"], "Real blackouts timeline"),
    ("L76", ["v:packing", "i:s27@2.4"], "Would you be ready? (+ beat)"),
    ("L77", ["g:r2kit"], "72-hour kit"),
    ("L78", ["v:dawn"], "A plan; the neighbor"),
    ("L79", ["g:gfx_12.05"], "The best response isn't fear"),
]

PLACEHOLDERS = {
    "A01": "a01-lights-not-aircraft.mp4 · Over a dark city, points of light glide in formation, silent — clearly not aircraft",
    "A03": "a03-radar-unknown.mp4 · Military radar room on backup power, unknown contacts on screen, operators tense",
    "W01": "w01-dark-war-room.mp4 · Leaders in a dim bunker; dead phones, paper maps, emergency lighting",
    "W02": "w02-old-radio-channel.mp4 · Officer at an old shortwave radio set in a bunker, making contact",
    "T00": "t00-teaser-sea-rising.mp4 · Night shoreline, a dark wave rising far out at sea (teaser)",
    "T01": "t01-calm-pnw-coast.mp4 · Pacific Northwest coastal town at dusk: forest, sea stacks, dark houses",
    "T02": "t02-earthquake-shaking.mp4 · Coastal street at night shaking violently, lamp posts swaying, people bracing",
    "T03": "t03-sea-recedes.mp4 · The sea draws back far from a beach, exposing the sea floor and stranded boats",
    "T04": "t04-tsunami-arrives.mp4 · A tsunami surge pushes inland over a seawall at night (no people in danger close-up)",
    "T05": "t05-high-ground.mp4 · People with flashlights climb a forest hillside to high ground at night",
}


def main():
    nl = json.load(open(os.path.join(R, "audio", "narration_lines.json")))
    words = json.load(open(os.path.join(R, "captions", "words.json")))
    lines = nl["lines"]

    def cue_time(c):
        li, _, w = c.partition(":")
        L = lines[int(li[1:])]
        if not w:
            return max(0.0, L["start"] - 0.2)
        w, _, nth = w.partition("#")
        nth = int(nth or 1)
        for x in words:
            if L["start"] - 0.05 <= x["start"] <= L["end"] and x["w"].strip(".,?!:—\"'").lower() == w.lower():
                nth -= 1
                if nth == 0:
                    return x["start"] - 0.15
        raise SystemExit(f"cue word not found: {c}")

    total = nl["duration"] + END_CARD
    starts = [0.0 if i == 0 else cue_time(c) for i, (c, _, _) in enumerate(SEG)]
    plan = []
    for i, (c, pieces, note) in enumerate(SEG):
        f0 = round(starts[i] * FPS)
        f1 = round((starts[i + 1] if i + 1 < len(SEG) else nl["duration"] - 0.3) * FPS)
        if f1 <= f0:
            raise SystemExit(f"segment {i} {c} has no time")
        fixed = [round(float(p.split("@")[1]) * FPS) if "@" in p else None for p in pieces]
        free = (f1 - f0 - sum(x for x in fixed if x)) / max(1, sum(1 for x in fixed if x is None))
        b = [f0]
        for x in fixed:
            b.append(b[-1] + (x if x else round(free)))
        b[-1] = f1
        for j, p in enumerate(pieces):
            plan.append({"seg": i, "cue": c, "piece": p, "start_f": b[j], "end_f": b[j + 1],
                         "start": round(b[j] / FPS, 3), "dur": round((b[j + 1] - b[j]) / FPS, 2), "note": note})
    json.dump({"segments": SEG, "placeholders": PLACEHOLDERS, "chapters": CH}, open(os.path.join(R, "production", "storyboard.json"), "w"), indent=1, ensure_ascii=False)
    json.dump({"duration": total, "vo_duration": nl["duration"], "shots": plan}, open(os.path.join(R, "production", "plan.json"), "w"), indent=1)
    bad = [s for s in plan if s["dur"] < 1.5]
    vids = [s for s in plan if s["piece"].startswith("v:")]
    print(len(plan), "shots;", len(vids), "video shots; videos < 5 s:",
          [(s["piece"], s["dur"]) for s in vids if s["dur"] < 5.0], "; any < 1.5 s:", [(s["piece"], s["dur"]) for s in bad])


if __name__ == "__main__":
    main()
