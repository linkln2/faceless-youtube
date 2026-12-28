"""House style: one set of constants for every spec-driven video (house_style.json next to this file).

  house.style(spec)          the defaults with the spec's own "style" overrides merged in (deep merge, key by key)
  house.style(spec)["labels"]["size"] ...

A spec only names what differs:  "style": {"subtitles": {"margin": 0.24}, "mix": {"limiter": true}}
SHORTKIT_HOUSE_STYLE=<file.json> replaces the defaults file (used by tests).
"""
import copy, json, os

DEFAULT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "house_style.json")


def _merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if str(k).startswith("_"):
            continue
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out


def defaults():
    with open(os.environ.get("SHORTKIT_HOUSE_STYLE") or DEFAULT_FILE) as fh:
        return {k: v for k, v in json.load(fh).items() if not k.startswith("_")}


def style(spec=None):
    return _merge(defaults(), (spec or {}).get("style"))


def unknown_keys(spec):
    """Keys under spec["style"] that the house style does not know (typos would otherwise be ignored silently)."""
    bad, base = [], defaults()

    def walk(over, ref, path):
        for k, v in (over or {}).items():
            if str(k).startswith("_"):
                continue
            if k not in ref:
                bad.append(".".join(path + [k]))
            elif isinstance(v, dict) and isinstance(ref[k], dict):
                walk(v, ref[k], path + [k])
    walk((spec or {}).get("style"), base, ["style"])
    return bad
