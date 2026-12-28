#!/usr/bin/env python3
"""EXPERIMENTAL lip-movement proxy: mouth aperture (MediaPipe Face Landmarker) vs the song's vocal level.

  ~/.venvs/mediapipe/bin/python scripts/shortkit-lipproxy.py <video.mp4> --report <align-report.json> \
        --stem <vocals.wav> [--stem-start 0] [--t0 12.98] [--offset 2.12] [--out result.json]

Per singing shot of the report, over the sung span: aperture(t) = inner-lip gap (landmarks 13-14) / eye-corner
distance (33-263) per video frame; the stem's RMS level is the reference. Reports the lag (ms, + = the mouth moves
AFTER the audio) with the highest Pearson correlation within +-300 ms, and that correlation. This is a proxy for
mouth movement following vocal energy - NOT a lip-sync accuracy percentage (Veo's mouth shapes need not follow a
level envelope exactly, and a mouth can open on a syllable without being a correct viseme).
Model file: shared/models/face_landmarker.task (MediaPipe's official face_landmarker float16 model).
Needs the isolated venv ~/.venvs/mediapipe (mediapipe, opencv-python-headless, numpy, soundfile).
"""
import argparse, json, os

import cv2
import numpy as np
import soundfile as sf
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def aperture_series(video, t0, spans, model, width=540):
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    opts = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=model),
                                        running_mode=vision.RunningMode.VIDEO, num_faces=1)
    out = {}
    with vision.FaceLandmarker.create_from_options(opts) as lm:
        k = 0
        series = []
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            t = t0 + k / fps
            if any(a - 0.05 <= t <= b + 0.05 for a, b in spans):
                h, w = fr.shape[:2]
                fr = cv2.resize(fr, (width, int(h * width / w)))
                img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
                res = lm.detect_for_video(img, int(k * 1000 / fps))
                if res.face_landmarks:
                    p = res.face_landmarks[0]
                    H, W = fr.shape[:2]
                    d = lambda i, j: np.hypot((p[i].x - p[j].x) * W, (p[i].y - p[j].y) * H)
                    series.append((t, d(13, 14) / max(d(33, 263), 1e-6)))
                else:
                    series.append((t, None))
            k += 1
    cap.release()
    return series


def vocal_level(stem, stem_start, hop=0.01, win=0.04):
    x, sr = sf.read(stem, dtype="float32")
    x = x.mean(axis=1) if x.ndim > 1 else x
    h, w = int(sr * hop), int(sr * win)
    n = (len(x) - w) // h
    idx = np.arange(w)[None, :] + h * np.arange(n)[:, None]
    rms = np.sqrt((x[idx] ** 2).mean(axis=1))
    return stem_start + (np.arange(n) * h + w / 2) / sr, rms


def best_lag(ts, ap, lt, lv, offset, max_lag=0.3, step=0.01):
    ts, ap = np.asarray(ts), np.asarray(ap)
    lags = np.arange(-max_lag, max_lag + 1e-9, step)
    best = (None, -2.0)
    curve = []
    for L in lags:
        e = np.interp(ts + offset - L, lt, lv)  # mouth(t) vs audio(t - L): L>0 = mouth later than the audio
        if e.std() < 1e-9 or ap.std() < 1e-9:
            curve.append(0.0); continue
        r = float(np.corrcoef(ap, e)[0, 1])
        curve.append(r)
        if r > best[1]:
            best = (float(L), r)
    r0 = curve[len(curve) // 2]
    return best[0], best[1], r0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--report", required=True); ap.add_argument("--stem", required=True)
    ap.add_argument("--stem-start", type=float, default=0.0); ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--offset", type=float, default=2.12); ap.add_argument("--out")
    ap.add_argument("--model", default=os.path.join(ROOT, "shared", "models", "face_landmarker.task"))
    a = ap.parse_args(argv)
    rep = json.load(open(a.report))
    spans = {}
    for s in rep["shots"]:
        lm = s["landmarks"]
        spans[s["section"]] = (lm[0][0] - a.offset - 0.05, lm[-1][0] - a.offset + 0.05) if lm else tuple(s["video"])
    series = aperture_series(a.video, a.t0, list(spans.values()), a.model)
    lt, lv = vocal_level(a.stem, a.stem_start)
    res = {}
    for name, (v0, v1) in spans.items():
        pts = [(t, v) for t, v in series if v0 <= t <= v1]
        good = [(t, v) for t, v in pts if v is not None]
        if len(good) < 8:
            res[name] = {"frames": len(pts), "frames_with_face": len(good), "note": "too few face frames"}
            continue
        ts = [t for t, _ in good]; vs = np.array([v for _, v in good])
        lag, r, r0 = best_lag(ts, vs, lt, lv, a.offset)
        res[name] = {"span_video_s": [round(v0, 2), round(v1, 2)], "frames": len(pts), "frames_with_face": len(good),
                     "best_lag_ms": round(lag * 1000), "corr_at_best_lag": round(r, 3), "corr_at_zero_lag": round(r0, 3),
                     "aperture_mean": round(float(vs.mean()), 3), "aperture_p5_p95": [round(float(np.percentile(vs, 5)), 3),
                                                                                        round(float(np.percentile(vs, 95)), 3)]}
    out = {"video": a.video, "experimental": "mouth-aperture vs vocal-level proxy, not a lip-sync accuracy", "shots": res}
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1)
    for n, r in res.items():
        print(n, r)
    return out


if __name__ == "__main__":
    main()
