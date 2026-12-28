"""Contact sheet: one image with a labelled frame per shot (plus label / subtitle moments), cut from the EXPORT.

The reviewer (a person or a vision model) reads one image instead of extracting frames one by one. Tiles are numbered;
the legend (tile -> time, shot, section, framing) goes into the QC report.
"""
import os, subprocess, tempfile

FONTS = ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
         "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf")


def tiles(plan, max_tiles=36):
    """What to show: the middle of every shot, then each label once it has popped in, then subtitle samples."""
    out = []
    for i, sh in enumerate(plan["shots"], 1):
        out.append({"time": round((sh["start"] + sh["end"]) / 2, 3), "kind": "shot", "shot": i, "section": sh["section"],
                    "source": sh["source"], "framing": str(sh["framing"]), "caption": f"{i:02} {sh['section']} {sh['framing']}"})
    period = 60.0 / plan["tempo"]["bpm"]
    for s in plan["sections"]:
        if s.get("label"):
            t = min(s["start"] + max(0.45, period * 1.5), s["end"] - 0.05)
            out.append({"time": round(t, 3), "kind": "label", "section": s["name"], "caption": f"LABEL {s['name']}"})
    cues = (plan.get("subtitles") or {}).get("cues") or []
    room = max(0, max_tiles - len(out))
    step = max(1, -(-len(cues) // room)) if room and cues else 1
    for j, c in list(enumerate(cues, 1))[::step][:room]:
        out.append({"time": round((c["start"] + c["end"]) / 2, 3), "kind": "subtitle", "cue": j, "caption": f"SUB {j}"})
    out = sorted(out[:max_tiles], key=lambda t: t["time"])
    for n, t in enumerate(out, 1):
        t["tile"] = n
    return out


def make(video, plan, out_path, columns=6, tile_width=216, max_tiles=36):
    """Writes the sheet to out_path (.jpg); returns {'path', 'columns', 'rows', 'tiles': [...]}."""
    want = tiles(plan, max_tiles)
    if not want:
        return None
    font = next((f for f in FONTS if os.path.exists(f)), None)
    with tempfile.TemporaryDirectory() as tmp:
        for t in want:
            vf = f"scale={tile_width}:-2"
            if font:
                note = os.path.join(tmp, f"{t['tile']:03}.txt")
                with open(note, "w") as fh:
                    fh.write(f"{t['tile']}  {t['time']:.2f}s  {t['caption']}"[:40])
                vf += (f",drawtext=fontfile='{font}':textfile='{note}':fontsize=11:fontcolor=white:box=1:"
                       f"boxcolor=black@0.65:boxborderw=4:x=4:y=4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, t['time']):.3f}", "-i", video, "-frames:v", "1",
                            "-vf", vf, os.path.join(tmp, f"{t['tile']:03}.png")], check=True)
        rows = -(-len(want) // columns)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "%03d.png"), "-vf",
                        f"tile={columns}x{rows}:padding=4:margin=4:color=0x202020", "-frames:v", "1", "-q:v", "5", out_path],
                       check=True)
    return {"path": out_path, "columns": columns, "rows": rows, "labelled": bool(font),
            "tiles": [{k: v for k, v in t.items() if k != "caption"} for t in want]}
