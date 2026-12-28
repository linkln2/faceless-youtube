"""Export checks with ffprobe / ffmpeg (local, read-only on the inspected file)."""
import json, re, subprocess


def probe(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate,sample_rate,channels",
                        "-of", "json", path], capture_output=True, text=True, check=True)
    return json.loads(o.stdout)


def loudness(path, start=None, duration=None):
    """Integrated loudness (LUFS), loudness range (LU) and true peak (dBTP), EBU R128."""
    cmd = ["ffmpeg", "-hide_banner", "-nostats"]
    if start is not None:
        cmd += ["-ss", str(start)]
    if duration is not None:
        cmd += ["-t", str(duration)]
    cmd += ["-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    tail = err[err.rfind("Summary:"):]
    get = lambda key: float(re.search(key + r":\s+(-?[\d.]+|-inf)", tail).group(1).replace("-inf", "-200"))
    return {"lufs": get("I"), "lra": get("LRA"), "true_peak_dbtp": get("Peak")}


def silences(path, noise_db=-40, min_s=0.3):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af",
                          f"silencedetect=noise={noise_db}dB:d={min_s}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", err)]
    return [(round(s, 3), round(e, 3)) for s, e in zip(starts, ends + [None] * (len(starts) - len(ends)))]


def mean_volume(path, start, duration):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", str(start), "-t", str(duration), "-i", path,
                          "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"mean_volume: (-?[\d.]+) dB", err)
    return float(m.group(1)) if m else None


def video_frames(path):
    """Number of video frames (exact: read from the container, counted when the container does not say)."""
    for extra in ([], ["-count_frames"]):
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", *extra, "-show_entries",
                            "stream=nb_frames,nb_read_frames", "-of", "json", path], capture_output=True, text=True)
        st = (json.loads(o.stdout or "{}").get("streams") or [{}])[0]
        n = st.get("nb_read_frames") or st.get("nb_frames")
        if n and str(n).isdigit():
            return int(n)
    return None


def black(path, min_s=0.1, pix_th=0.10):
    """[(start, end)] seconds where the picture is (almost) black."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an", "-vf",
                          f"blackdetect=d={min_s}:pix_th={pix_th}", "-f", "null", "-"], capture_output=True, text=True).stderr
    return [(round(float(a), 3), round(float(b), 3))
            for a, b in re.findall(r"black_start:(-?[\d.]+) black_end:(-?[\d.]+)", err)]


def ssim(path, reference):
    """Mean SSIM (All) of `path` against `reference`, frame by frame; None when the two cannot be compared."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-i", reference, "-lavfi", "ssim", "-f", "null",
                          "-"], capture_output=True, text=True).stderr
    m = re.search(r"All:([\d.]+)", err)
    return float(m.group(1)) if m else None


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
