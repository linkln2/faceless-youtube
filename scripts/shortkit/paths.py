"""Workspace locations. Everything is relative to the workspace root so the package works from any cwd."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHARED = os.path.join(ROOT, "shared")
MUSIC_DIR = os.path.join(SHARED, "music")
MUSIC_TRACKS = os.path.join(MUSIC_DIR, "tracks")
MUSIC_CSV = os.path.join(MUSIC_DIR, "tracks.csv")
MUSIC_USAGE = os.path.join(MUSIC_DIR, "usage.csv")
SFX_DIR = os.path.join(SHARED, "sfx")
SFX_CSV = os.path.join(SFX_DIR, "sfx.csv")
BEAT_CACHE = os.path.join(MUSIC_DIR, ".cache", "beats")
VIDEOS = os.path.join(ROOT, "videos")


def rel(path):
    """Workspace-relative path for CSVs and reports (absolute paths outside the workspace stay absolute)."""
    p = os.path.abspath(path)
    return os.path.relpath(p, ROOT) if p.startswith(ROOT + os.sep) else p


def job(spec_path, spec, st):
    """Where one video's files live: {'base', 'project', 'export', 'export_report', 'qc_report', 'contact_sheet'}.
    The export name is spec["export"]["file"] when given, else <id>.mp4, in the house export folder."""
    base = os.path.dirname(os.path.abspath(spec_path))
    name = (spec.get("export") or {}).get("file") or (spec["id"] + ".mp4")
    out = os.path.join(base, st["export"]["folder"], name)
    stem = os.path.splitext(out)[0]
    return {"base": base, "project": os.path.join(base, spec["id"] + ".fcproj"), "export": out,
            "export_report": stem + ".export.json", "qc_report": stem + ".qc.json", "contact_sheet": stem + ".contact.jpg"}
