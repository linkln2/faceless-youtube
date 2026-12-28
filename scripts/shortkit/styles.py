"""Music styles a video can ask for. Channel-independent: a channel preset or a video spec only names the style.

Each style sets
  bpm_range       expected tempo; used to fix half/double-tempo detections (e.g. 70 detected for a 140 phonk track)
  snap            default grid cuts snap to: "beat", "half" (half-beat), "bar" or None (no snapping)
  snap_tolerance  max shift in seconds a cut may move to reach the grid (cuts farther away stay where they are)
  cut_every       beats per cut when a template asks for automatic beat cuts (montage sections)
  music_gain_db   clip gain of the music under narration-free passages
  duck_db         extra attenuation while the narrator speaks
  sfx             event -> SFX category (or None to skip) and gain offset added to the file's default_gain_db
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Style:
    id: str
    label: str
    bpm_range: tuple
    snap: str | None
    snap_tolerance: float
    cut_every: int
    music_gain_db: float
    duck_db: float
    sfx: dict = field(default_factory=dict)  # event -> (category or None, gain offset dB)
    notes: str = ""


_FULL = {"cut": ("whoosh", 0.0), "section": ("impact", 0.0), "label": ("pop", 0.0), "build": ("riser", 0.0),
         "end": ("impact", 0.0), "stop": ("transition", 0.0)}

STYLES = {s.id: s for s in (
    Style("energetic-phonk", "Energetic phonk", (110, 160), "beat", 0.15, 1, -2.0, -7.0, dict(_FULL),
          "club / dance battles; hard cuts every beat, whoosh on each cut, impacts on section hits"),
    Style("kawaii-pop", "Kawaii pop", (110, 160), "beat", 0.15, 2, -4.0, -8.0,
          {**_FULL, "cut": ("whoosh", -3.0), "label": ("pop", 2.0)},
          "cute / pastel; cuts every 2 beats, softer whooshes, louder pops and sparkles"),
    Style("upbeat-dance", "Upbeat dance", (112, 132), "beat", 0.15, 2, -3.0, -7.0, dict(_FULL),
          "four-on-the-floor montages; cuts every 2 beats"),
    Style("comedy", "Comedy", (85, 135), "half", 0.10, 4, -8.0, -9.0,
          {**_FULL, "cut": None, "section": ("impact", -4.0), "label": ("pop", 0.0)},
          "narration-led; cuts follow the jokes (small half-beat snap only), no whoosh on every cut"),
    Style("chill-lofi", "Chill / lo-fi", (65, 100), "bar", 0.25, 4, -6.0, -6.0,
          {"cut": None, "section": ("whoosh", -4.0), "label": ("pop", -6.0), "build": None, "end": ("pop", -4.0),
           "stop": None},
          "calm / informational; slow cuts on bars, almost no SFX"),
)}

ALIASES = {"phonk": "energetic-phonk", "club": "energetic-phonk", "kawaii": "kawaii-pop", "cute": "kawaii-pop",
           "dance": "upbeat-dance", "upbeat": "upbeat-dance", "funny": "comedy", "lofi": "chill-lofi",
           "lo-fi": "chill-lofi", "chill": "chill-lofi"}


def get(style_id):
    sid = ALIASES.get(str(style_id).strip().lower(), str(style_id).strip().lower())
    if sid not in STYLES:
        raise KeyError(f"unknown music style {style_id!r}; choose one of {', '.join(STYLES)}")
    return STYLES[sid]


def normalise_tags(text):
    """'phonk; Kawaii Pop' -> {'energetic-phonk', 'kawaii-pop'} (unknown tags are kept as written, lower-case)."""
    out = set()
    for tag in str(text or "").replace(",", ";").split(";"):
        tag = tag.strip().lower().replace(" ", "-")
        if tag:
            out.add(ALIASES.get(tag, tag))
    return out
