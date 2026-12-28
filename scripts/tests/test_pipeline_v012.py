"""End to end: plan -> build -> export -> qc on v012, in an isolated copy, must reproduce the shipped export exactly.

Needs filmcraft-cli and the v012 folder with its shipped export; skipped otherwise. The production folder is only
read: every command runs in a temporary tree that holds copies of the inputs, the shared library and this code.
"""
import hashlib, json, os, shutil, subprocess, sys

import pytest

from shortkit import paths
from shortkit.filmcraft import CLI

V = "v012-Dark Kawaii 🖤 vs Pastel Kawaii 🩷"
SRC = os.path.join(paths.VIDEOS, V)
SHIPPED = os.path.join(SRC, "exports", "dark-vs-pastel-kawaii.mp4")
INPUTS = ["spec.json", "Neon Gothic and Pastel Kawaii Duo-2.png", "Neon Kawaii Idol Duo-1.png", "The-Bass-Trend-.mp3",
          "Two_girls_in_doorway_blackout_84d46810.mp4", "Two_women_performing_robotic_dance_af048db7.mp4"]

pytestmark = pytest.mark.skipif(
    not (os.path.exists(CLI) and os.path.exists(SHIPPED) and all(os.path.exists(os.path.join(SRC, f)) for f in INPUTS)),
    reason="filmcraft-cli or the v012 inputs / shipped export are not available")


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _listing(folder):
    return sorted((os.path.relpath(os.path.join(d, f), folder), os.path.getsize(os.path.join(d, f)),
                   os.path.getmtime(os.path.join(d, f))) for d, _, fs in os.walk(folder) for f in fs)


@pytest.fixture(scope="module")
def iso(tmp_path_factory):
    root = str(tmp_path_factory.mktemp("iso"))
    cp = ["cp", "-Rc"] if sys.platform == "darwin" else ["cp", "-R"]  # APFS clones: instant, no extra disk
    subprocess.run(cp + [paths.SHARED, os.path.join(root, "shared")], check=True)
    shutil.rmtree(os.path.join(root, "shared", "music", ".cache"), ignore_errors=True)
    os.makedirs(os.path.join(root, "scripts"))
    here = os.path.join(paths.ROOT, "scripts")
    subprocess.run(cp + [os.path.join(here, "shortkit"), os.path.join(root, "scripts", "shortkit")], check=True)
    for f in os.listdir(here):
        if f.startswith("shortkit-") and f.endswith(".py"):
            shutil.copy(os.path.join(here, f), os.path.join(root, "scripts", f))
    os.makedirs(os.path.join(root, "videos", V))
    for f in INPUTS:
        shutil.copy(os.path.join(SRC, f), os.path.join(root, "videos", V, f))
    return root


def run(iso, script, *args):
    env = {k: v for k, v in os.environ.items() if k not in ("FILMCRAFT_CONTROL_TOKEN", "SHORTKIT_BEAT_CACHE")}
    o = subprocess.run([sys.executable, os.path.join(iso, "scripts", script), os.path.join(iso, "videos", V, "spec.json"), *args],
                       capture_output=True, text=True, cwd=iso, env=env)
    return o.returncode, o.stdout, o.stderr


def test_v012_rebuild_is_byte_identical_and_passes_qc(iso):
    before = _listing(SRC)
    rc, out, err = run(iso, "shortkit-plan.py", "--strict")
    assert rc == 0, err
    rc, out, err = run(iso, "shortkit-skeleton.py")
    assert rc == 0, err
    build = json.loads(out)
    assert build["shots"] == 21 and build["problems"] == [] and build["placeholders"] == [] and build["subtitles"] is None
    assert len(build["effects"]) == 10 and build["cli_calls"] < 250
    rc, out, err = run(iso, "shortkit-export.py")
    assert rc == 0, out + err
    exp = json.loads(out)
    assert exp["ok"] and exp["frames"] == 665 and exp["offline_media"] == [] and exp["burn_captions"] is False
    assert exp["sha256"] == _sha(SHIPPED)                              # same bytes as the export that was shipped
    rc, out, err = run(iso, "shortkit-qc.py", "--reference", SHIPPED, "--json")
    assert rc == 0, out + err
    qc = json.loads(out)
    by = {c["name"]: c for c in qc["checks"]}
    assert qc["pass"] and qc["counts"]["fail"] == 0
    assert by["reference"]["measured"]["identical"] is True and by["timeline"]["status"] == "pass"
    assert by["duration"]["measured"] == 665 and abs(by["loudness"]["measured"] + 14.0) <= 0.5
    assert by["black"]["status"] == "warn" and "blackout" in by["black"]["detail"]   # the planned lights-out
    assert len(qc["contact_sheet"]["tiles"]) == 24
    assert os.path.exists(os.path.join(iso, qc["contact_sheet"]["path"])) and os.path.exists(os.path.join(iso, qc["report"]))
    assert _listing(SRC) == before                                     # the production folder was not touched


def test_export_never_replaces_a_file_unasked_and_build_never_overwrites_a_project(iso):
    rc, out, _ = run(iso, "shortkit-export.py")
    assert rc == 1 and "--overwrite" in json.loads(out)["error"]
    rc, out, err = run(iso, "shortkit-skeleton.py")
    assert rc != 0 and "refusing to overwrite" in err


def test_qc_fails_without_an_export(iso):
    rc, out, _ = run(iso, "shortkit-qc.py", "--export", os.path.join(iso, "nope.mp4"), "--json")
    r = json.loads(out)
    assert rc == 1 and not r["pass"] and any(c["name"] == "export" and c["status"] == "fail" for c in r["checks"])
