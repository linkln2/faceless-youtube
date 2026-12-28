#!/usr/bin/env python3
"""Split the HyperFrames graphics render into one MP4 per storyboard slot and swap
them into the FilmCraft timeline (V2), replacing the 'PH xx.yy' placeholders.

  animations/renders/v005-graphics.mp4 + animations/scenes.json
  -> assets/motion-graphics/gfx_<slot>.mp4  (each padded by a few held frames)

Re-runnable: a slot that no longer has a placeholder is skipped.
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "videos", "v005-november-17-blackout")
ANIM = os.path.join(VID, "animations")
OUT = os.path.join(VID, "assets", "motion-graphics")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
FPS = 30
MERGE = {"10.02": ["10.02", "10.03"]}  # the timeline graphic spans both slots


def fc(cmd, params=None, raw=None):
    out = subprocess.run([CLI] + (raw or ["exec", cmd, json.dumps(params)]), capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"{cmd} failed: {out.stderr or out.stdout}")
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return None


def split(render, scenes):
    os.makedirs(OUT, exist_ok=True)
    files = {}
    for s in scenes:
        dst = os.path.join(OUT, f"gfx_{s['slot']}.mp4")
        n = round(s["duration"] * FPS)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s['start']:.4f}", "-i", render,
                        "-vf", f"trim=end_frame={n},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop=6",
                        "-r", str(FPS), "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-an", dst], check=True)
        files[s["slot"]] = dst
    return files


def main():
    scenes = json.load(open(os.path.join(ANIM, "scenes.json")))
    files = split(os.path.join(ANIM, "renders", "v005-graphics.mp4"), scenes)

    proj = fc(None, raw=["inspect", "project"])
    items = {c["name"]: c["item"] for c in proj["root"]["children"]}
    need = [f for f in files.values() if os.path.basename(f) not in items]
    if need:
        r = fc("file.import", {"paths": need})
        for f, i in zip(need, r["items"]):
            items[os.path.basename(f)] = i

    seq = fc(None, raw=["inspect", "sequence"])
    v2 = next(t for t in seq["video"] if t["name"] == "Video 2")
    ph = {c["name"][3:8]: c for c in v2["items"] if c["name"].startswith("PH ")}
    placed = 0
    for slot, f in files.items():
        parts = MERGE.get(slot, [slot])
        clips = [ph[p] for p in parts if p in ph]
        if not clips:
            continue
        start, end = min(c["start"] for c in clips), max(c["end"] for c in clips)
        fc("timeline.delete", {"clips": [c["clip"] for c in clips]})
        r = fc("timeline.place", {"item": items[os.path.basename(f)], "track": "V2", "time": start,
                                  "insert": False, "duration": end - start, "audio": False})
        fc("clip.rename", {"clip": r["clips"][0], "name": f"GFX {slot}"})
        placed += 1
    fc("file.save", {})
    print(f"split {len(files)} clips, placed {placed}")


if __name__ == "__main__":
    main()
