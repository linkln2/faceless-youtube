#!/usr/bin/env python3
"""Check an exported video against its spec: one JSON report and one contact-sheet image.

  ~/.venvs/shortkit/bin/python scripts/shortkit-qc.py "<spec.json>" [--export <file.mp4>] [--project <p.fcproj>]
                                                      [--reference <known-good.mp4>] [--no-contact-sheet]

Read-only on the video and the project (the project is inspected headless, never saved). Writes, next to the export,
<name>.qc.json and <name>.contact.jpg, prints a short summary, and exits 1 when any check FAILS (warnings pass).
Checks and thresholds: scripts/shortkit/qc.py and the "qc" block of scripts/shortkit/house_style.json.
Read the report, then LOOK at the contact sheet: the checks cannot judge framing, faces or taste.
"""
import argparse, importlib.util, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import contact, house, paths, qa, qc  # noqa: E402
from shortkit.filmcraft import FilmCraft  # noqa: E402

_spec = importlib.util.spec_from_file_location("plan_cli", os.path.join(os.path.dirname(__file__), "shortkit-plan.py"))
plan_cli = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(plan_cli)


def run(spec_path, export=None, project=None, reference=None, contact_sheet=True):
    spec_path = os.path.abspath(spec_path)
    spec = json.load(open(spec_path))
    st = house.style(spec)
    job = paths.job(spec_path, spec, st)
    export = os.path.abspath(export) if export else job["export"]
    project = os.path.abspath(project) if project else job["project"]
    stem = os.path.splitext(export)[0]
    plan = plan_cli.build(spec_path)
    checks, gaps, sheet = qc.check_plan(plan), [], None
    if os.path.exists(project):
        seq = FilmCraft(project=project).inspect("sequence")
        t_checks, gaps = qc.check_timeline(seq, plan, st)
        checks += t_checks
    else:
        checks.append(qc._c("timeline", "warn", f"no project at {paths.rel(project)}: the timeline was not checked"))
    checks += qc.check_captions(plan, st) + qc.check_labels(spec, st) + qc.check_layout(spec, plan, st)
    checks += qc.check_copy(os.path.dirname(spec_path))
    if os.path.exists(export):
        info = qa.probe(export)
        checks += qc.check_stream(info, plan, st) + qc.check_duration(export, info, plan, st)
        checks += qc.check_audio(export, plan, st) + qc.check_black(export, plan, st, gaps)
        checks += qc.check_freshness(export, project, spec_path)
        try:
            with open(stem + ".export.json") as fh:
                offline = json.load(fh).get("offline_media") or []
            if offline:
                checks.append(qc._c("offline", "fail", f"the export rendered offline media: {offline}"))
        except (OSError, ValueError):
            pass
        if reference:
            checks += qc.check_reference(export, os.path.abspath(reference), st)
        if contact_sheet:
            cs = st["qc"]["contact_sheet"]
            sheet = contact.make(export, plan, stem + ".contact.jpg", cs["columns"], cs["tile_width"], cs["max_tiles"])
    else:
        checks.append(qc._c("export", "fail", f"no export at {paths.rel(export)}: run shortkit-export.py first"))
    report = {**qc.summarise(checks), "spec": paths.rel(spec_path), "export": paths.rel(export),
              "project": paths.rel(project), "reference": paths.rel(reference) if reference else None,
              "duration": plan["duration"], "shots": len(plan["shots"]), "checks": checks,
              "contact_sheet": ({**sheet, "path": paths.rel(sheet["path"])} if sheet else None),
              "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if os.path.isdir(os.path.dirname(stem)):
        with open(stem + ".qc.json", "w") as fh:
            json.dump(report, fh, indent=1, ensure_ascii=False)
        report["report"] = paths.rel(stem + ".qc.json")
    return report


def show(r):
    print(("QC PASS" if r["pass"] else "QC FAIL") + f"  {r['counts']['pass']} pass, {r['counts']['warn']} warn, "
          f"{r['counts']['fail']} fail  ({r['spec']})")
    for c in r["checks"]:
        if c["status"] != "pass":
            print(f"  {c['status'].upper():<4} {c['name']}: {c['detail']}")
    for c in r["checks"]:
        if c["status"] == "pass":
            print(f"  ok   {c['name']}: {c['detail']}")
    if r.get("report"):
        print("report:", r["report"])
    if r.get("contact_sheet"):
        print("contact sheet:", r["contact_sheet"]["path"], f"({len(r['contact_sheet']['tiles'])} tiles) - look at it")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--export")
    ap.add_argument("--project")
    ap.add_argument("--reference", help="a known-good export to compare picture and sound against")
    ap.add_argument("--no-contact-sheet", action="store_true")
    ap.add_argument("--json", action="store_true", help="print the whole report as JSON")
    a = ap.parse_args()
    r = run(a.spec, a.export, a.project, a.reference, not a.no_contact_sheet)
    print(json.dumps(r, indent=1, ensure_ascii=False)) if a.json else show(r)
    sys.exit(0 if r["pass"] else 1)


if __name__ == "__main__":
    main()
