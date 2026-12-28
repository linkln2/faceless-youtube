#!/usr/bin/env python3
"""Export a spec-driven video with the house preset and write an export report.

  ~/.venvs/shortkit/bin/python scripts/shortkit-export.py "<spec.json>" [--overwrite] [--project <p.fcproj>]
                                                          [--out <file.mp4>] [--bridge] [--allow-problems]

Headless by default: renders the saved project file (the app does not need to be open and is not touched).
--bridge exports the sequence open in the live app instead. Refuses to run when the plan has PROBLEMS, when the
project still holds placeholder / offline media, or when the target exists and --overwrite is not given. Renders to
<name>.partial.mp4 and renames on success, so a failed export never replaces a good file.
Captions on the caption track are burned in. Writes <exports>/<name>.export.json and prints it.
"""
import argparse, importlib.util, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import house, paths, qa  # noqa: E402
from shortkit.filmcraft import FilmCraft, FilmCraftError  # noqa: E402

_spec = importlib.util.spec_from_file_location("plan_cli", os.path.join(os.path.dirname(__file__), "shortkit-plan.py"))
plan_cli = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(plan_cli)


def export(spec_path, project=None, out=None, overwrite=False, bridge=False, allow_problems=False):
    spec_path = os.path.abspath(spec_path)
    spec = json.load(open(spec_path))
    st = house.style(spec)
    job = paths.job(spec_path, spec, st)
    project, out = project or job["project"], os.path.abspath(out) if out else job["export"]
    stem = os.path.splitext(out)[0]
    report = {"ok": False, "spec": paths.rel(spec_path), "project": None if bridge else paths.rel(project),
              "export": paths.rel(out), "preset": st["export"]["preset"], "mode": "bridge" if bridge else "headless"}
    plan = plan_cli.build(spec_path)
    if plan["problems"] and not allow_problems:
        return {**report, "error": "the plan has problems: fix the spec first", "problems": plan["problems"]}
    if not bridge and not os.path.exists(project):
        return {**report, "error": f"no project at {paths.rel(project)}: build it first (shortkit-skeleton.py)"}
    if os.path.exists(out) and not overwrite:
        return {**report, "error": f"{paths.rel(out)} exists: pass --overwrite to replace it"}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fc = FilmCraft(bridge=True) if bridge else FilmCraft(project=project)
    sub = plan.get("subtitles")
    burn = bool(sub and sub["mode"] == "track" and sub["cues"])
    tmp = stem + ".partial.mp4"
    t0 = time.time()
    try:
        extra = {"burnCaptions": True} if burn else {}
        if st["export"].get("loudness_lufs") is not None:  # for presets that do not normalise (landscape ones)
            extra["loudnessLufs"] = float(st["export"]["loudness_lufs"])
        res = fc.export(tmp, preset=st["export"]["preset"], save=False, **extra)
    except FilmCraftError as e:
        if os.path.exists(tmp):
            os.remove(tmp)
        return {**report, "error": str(e)}
    offline = (res or {}).get("offlineMedia") or []
    if offline or not os.path.exists(tmp):
        if os.path.exists(tmp):
            os.remove(tmp)
        return {**report, "error": "offline or placeholder media in the edit" if offline else "no file was written",
                "offline_media": offline}
    os.replace(tmp, out)
    r = (res or {}).get("result") or {}
    report.update(ok=True, burn_captions=burn, frames=r.get("frames"), bytes=os.path.getsize(out),
                  render_seconds=round(r.get("seconds") or 0, 2), wall_seconds=round(time.time() - t0, 2),
                  sha256=qa.sha256(out), warnings=(res or {}).get("warnings") or [], offline_media=[],
                  cli_calls=fc.calls, exported_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    with open(stem + ".export.json", "w") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--project")
    ap.add_argument("--out")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--bridge", action="store_true", help="export the sequence open in the live app")
    ap.add_argument("--allow-problems", action="store_true")
    a = ap.parse_args()
    r = export(a.spec, a.project, a.out, a.overwrite, a.bridge, a.allow_problems)
    print(json.dumps(r, indent=1, ensure_ascii=False))
    sys.exit(0 if r["ok"] else 1)


if __name__ == "__main__":
    main()
