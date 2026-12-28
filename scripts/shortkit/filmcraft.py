"""Thin wrapper around filmcraft-cli.

  FilmCraft(project=path)   offline/headless: every command opens `path`, runs, saves (no app needed; used for tests
                            and batch builds into a project that is not open in the app)
  FilmCraft(bridge=True)    the live app through scripts/filmcraft-control.sh (session token, port 9876)

Same call shape as the per-video scripts' fc(cmd, params, ok=False). Times: ticks(seconds) / frames.
"""
import json, os, subprocess

from . import paths

TPS = 254016000000  # FilmCraft ticks per second
CLI = os.environ.get("FILMCRAFT_CLI", "/Users/georgeyovchev/.local/bin/filmcraft-cli")
CONTROL = os.path.join(paths.ROOT, "scripts", "filmcraft-control.sh")


class FilmCraftError(RuntimeError):
    pass


class FilmCraft:
    def __init__(self, project=None, bridge=False, fps=30, log=None):
        if bool(project) == bool(bridge):
            raise ValueError("give exactly one of project=<path> or bridge=True")
        self.project, self.bridge, self.fps, self.log = project, bridge, fps, log
        self.calls = 0

    def _base(self, save=True):
        if self.bridge:
            return [CONTROL]
        return [CLI, "--project", self.project] + (["--save"] if save else [])

    def run(self, args, save=True, ok=False):
        self.calls += 1
        o = subprocess.run(self._base(save) + args, capture_output=True, text=True)
        if self.log:
            self.log.write(json.dumps({"args": args, "rc": o.returncode}) + "\n")
        if o.returncode:
            if ok:
                return None
            raise FilmCraftError(f"{' '.join(args[:2])}: {(o.stderr or o.stdout).strip()[:800]}")
        try:
            return json.loads(o.stdout)
        except json.JSONDecodeError:
            return o.stdout

    def __call__(self, cmd, params=None, ok=False):
        return self.run(["exec", cmd, json.dumps(params or {})], ok=ok)

    def inspect(self, what="sequence"):
        return self.run(["inspect", what], save=False)

    def import_files(self, files):
        if self.bridge:
            return self("file.import", {"paths": list(files)})["items"]
        return self.run(["import", *files])["items"]

    def export(self, out, fmt="h264", preset=None, save=True, **params):
        """file.exportMedia and wait for the file. params are that command's own keys, e.g. loudnessLufs=-14,
        width/height/fps, bitrateKbps, burnCaptions; preset='YouTube Shorts 1080×1920' uses a built-in preset.
        save=False leaves a headless project file untouched (an export changes nothing in the edit)."""
        p = {"path": out, "wait": True, **params}
        if preset:
            p["preset"] = preset
        else:
            p["format"] = fmt
        return self.run(["exec", "file.exportMedia", json.dumps(p)], save=save)

    # time helpers (frame-accurate, same rounding as the per-video scripts)
    def fr(self, sec):
        return round(sec * self.fps)

    def t(self, sec):
        return self.fr(sec) * TPS // self.fps

    @staticmethod
    def new_project(path, name):
        """Create a new .fcproj; refuses to overwrite an existing file."""
        if os.path.exists(path):
            raise FileExistsError(f"refusing to overwrite {path}")
        o = subprocess.run([CLI, "--save-as", path, "exec", "file.newProject", json.dumps({"name": name})],
                           capture_output=True, text=True)
        if o.returncode:
            raise FilmCraftError(o.stderr or o.stdout)
        return FilmCraft(project=path)
