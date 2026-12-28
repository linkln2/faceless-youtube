"""Shared music and SFX libraries.

Music: shared/music/tracks.csv lists every usable track (files in shared/music/tracks/). select_track() picks one for
a style and the platforms a video is published on:
  - the style must be in the track's `style` column (several styles separated by ';')
  - monetization must be 'yes', and `platforms` must cover every target platform (or be 'all')
  - the file must exist
  - among the matches, the least-used track wins (shared/music/usage.csv), ties broken by a stable hash of the video id
An explicit `file` in the video spec bypasses the style match, but a track listed in tracks.csv still has to pass the
licence check; an unlisted file is only used with allow_unlisted=True (tests, internal one-offs).

SFX: shared/sfx/sfx.csv; pick() rotates through the variants of a category so consecutive cuts don't repeat one file.
"""
import csv, datetime, hashlib, os
from dataclasses import dataclass, field

from . import paths, styles

MUSIC_FIELDS = ["file", "title", "artist", "source", "licence", "platforms", "monetization", "attribution", "style",
                "bpm", "downbeat_s", "drop_s", "notes"]
SFX_FIELDS = ["file", "category", "sync_s", "duration_s", "default_gain_db", "source", "licence", "generator", "notes"]
ALL_PLATFORMS = {"yt", "tiktok", "ig", "fb"}


class LibraryError(Exception):
    pass


def _f(x):
    try:
        return float(x) if str(x).strip() != "" else None
    except ValueError:
        return None


@dataclass
class Track:
    file: str
    path: str
    title: str = ""
    artist: str = ""
    source: str = ""
    licence: str = ""
    platforms: set = field(default_factory=set)
    monetization: str = ""
    attribution: str = ""
    styles: set = field(default_factory=set)
    bpm: float | None = None
    downbeat_s: float | None = None
    drop_s: float | None = None
    notes: str = ""
    listed: bool = True

    def licence_problems(self, platforms):
        p = []
        if not self.licence.strip():
            p.append("no licence recorded")
        if self.monetization.strip().lower() != "yes":
            p.append(f"monetization is {self.monetization or 'blank'!r}, not 'yes'")
        missing = set(platforms) - (ALL_PLATFORMS if "all" in self.platforms else self.platforms)
        if missing:
            p.append(f"not cleared for {', '.join(sorted(missing))}")
        return p


def _platforms(text):
    return {p.strip().lower() for p in str(text or "").replace(",", ";").split(";") if p.strip()}


def load_tracks(csv_path=None, tracks_dir=None):
    csv_path = csv_path or paths.MUSIC_CSV
    tracks_dir = tracks_dir or os.path.join(os.path.dirname(csv_path), "tracks")
    if not os.path.exists(csv_path):
        return []
    with open(csv_path, newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("file") or "").strip()]
    return [Track(file=r["file"].strip(), path=os.path.join(tracks_dir, r["file"].strip()), title=r.get("title", ""),
                  artist=r.get("artist", ""), source=r.get("source", ""), licence=r.get("licence", ""),
                  platforms=_platforms(r.get("platforms")), monetization=r.get("monetization", ""),
                  attribution=r.get("attribution", ""), styles=styles.normalise_tags(r.get("style") or r.get("mood")),
                  bpm=_f(r.get("bpm")), downbeat_s=_f(r.get("downbeat_s")), drop_s=_f(r.get("drop_s")),
                  notes=r.get("notes", "")) for r in rows]


def usage_counts(usage_path=None):
    usage_path = usage_path or paths.MUSIC_USAGE
    counts = {}
    if os.path.exists(usage_path):
        with open(usage_path, newline="") as fh:
            for r in csv.DictReader(fh):
                counts[r["file"]] = counts.get(r["file"], 0) + 1
    return counts


def record_usage(video_id, track, usage_path=None):
    """Append one row per build that really used the track (dry runs and tests should not call this)."""
    usage_path = usage_path or paths.MUSIC_USAGE
    new = not os.path.exists(usage_path)
    with open(usage_path, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["date", "video", "file"])
        w.writerow([datetime.date.today().isoformat(), video_id, track.file])


def _stable(video_id, name):
    return hashlib.sha1(f"{video_id}|{name}".encode()).hexdigest()


def select_track(style=None, platforms=("yt",), video_id="", file=None, exclude=(), csv_path=None, usage_path=None,
                 allow_unlisted=False):
    """The Track to use, or raise LibraryError explaining why nothing qualifies."""
    tracks = load_tracks(csv_path)
    if file:
        hit = next((t for t in tracks if t.file == file or os.path.abspath(t.path) == os.path.abspath(file)), None)
        if hit is None:
            path = file if os.path.isabs(file) else os.path.join(paths.ROOT, file)
            if not os.path.exists(path):
                raise LibraryError(f"music file not found: {file}")
            if not allow_unlisted:
                raise LibraryError(f"{file} is not listed in tracks.csv (add it with its licence first)")
            return Track(file=paths.rel(path), path=path, listed=False, notes="unlisted file (no licence check)")
        problems = hit.licence_problems(platforms)
        if problems:
            raise LibraryError(f"{hit.file}: " + "; ".join(problems))
        if not os.path.exists(hit.path):
            raise LibraryError(f"{hit.file} is listed but missing from {paths.rel(os.path.dirname(hit.path))}")
        return hit
    sid = styles.get(style).id
    pool, rejected = [], []
    for t in tracks:
        if sid not in t.styles or t.file in exclude:
            continue
        problems = t.licence_problems(platforms) + ([] if os.path.exists(t.path) else ["file missing"])
        (rejected.append(f"{t.file}: {'; '.join(problems)}") if problems else pool.append(t))
    if not pool:
        why = f" Rejected: {' | '.join(rejected)}" if rejected else ""
        raise LibraryError(f"no usable '{sid}' track in tracks.csv for {', '.join(sorted(platforms))}.{why}")
    counts = usage_counts(usage_path)
    return min(pool, key=lambda t: (counts.get(t.file, 0), _stable(video_id, t.file)))


# --------------------------------------------------------------------------- SFX


@dataclass
class Sfx:
    file: str
    path: str
    category: str
    sync_s: float = 0.0
    duration_s: float = 0.0
    default_gain_db: float = -12.0
    licence: str = ""


def load_sfx(csv_path=None):
    csv_path = csv_path or paths.SFX_CSV
    base = os.path.dirname(csv_path)
    if not os.path.exists(csv_path):
        return []
    with open(csv_path, newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("file") or "").strip()]
    out = []
    for r in rows:
        p = os.path.join(base, r["file"].strip())
        if os.path.exists(p):
            out.append(Sfx(r["file"].strip(), p, (r.get("category") or r["file"].split("/")[0]).strip(),
                           _f(r.get("sync_s")) or 0.0, _f(r.get("duration_s")) or 0.0,
                           _f(r.get("default_gain_db")) if _f(r.get("default_gain_db")) is not None else -12.0,
                           r.get("licence", "")))
    return out


class SfxPicker:
    """Rotates through a category's files. prefer: substring that narrows the choice (e.g. 'long', 'snap', 'end-hit');
    licensed (non 'int-') files are preferred over internal placeholders when both exist."""

    def __init__(self, sfx=None, video_id=""):
        self.sfx = load_sfx() if sfx is None else sfx
        self.video_id = video_id
        self.n = {}

    def pick(self, category, prefer=None):
        pool = [s for s in self.sfx if s.category == category]
        if prefer:
            narrowed = [s for s in pool if prefer in os.path.basename(s.file)]
            pool = narrowed or pool
        licensed = [s for s in pool if not os.path.basename(s.file).startswith("int-")]
        pool = sorted(licensed or pool, key=lambda s: _stable(self.video_id, s.file))
        if not pool:
            return None
        key = (category, prefer)
        i = self.n.get(key, 0); self.n[key] = i + 1
        return pool[i % len(pool)]
