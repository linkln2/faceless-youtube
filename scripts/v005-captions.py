#!/usr/bin/env python3
"""Build word-aligned captions for v005 from the real narration.

Inputs:  audio/narration_lines.json (exact per-line times from synthesis)
         whisper-cli -ojf JSON of voiceover.wav (word/token times)
Outputs: captions/words.json            every script word with start/end
         captions/v005-16x9.srt          <=2 lines x 42 chars, documentary
         captions/v005-short-9x16.srt    <=2 lines x 22 chars (for the Short; re-timed later)
         captions/youtube-chapters.txt

Caption text is always the approved script wording; whisper only supplies timing.
Usage: python3 scripts/v005-captions.py <whisper.json>
"""
import difflib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.environ.get("V005_DIR") or os.path.join(ROOT, "videos", "v005-november-17-blackout")
NUM = {"4": "four", "48": "forty eight", "24": "twenty four", "72": "seventy two", "50": "fifty",
       "90": "ninety", "5": "five", "3": "three", "225": "two hundred and twenty five", "000": "thousand"}


def norm(w):
    w = w.lower().replace("’", "'")
    w = re.sub(r"(st|nd|rd|th)$", "", w) if re.match(r"^\d+(st|nd|rd|th)$", w) else w
    return re.sub(r"[^a-z0-9']", "", w)


def whisper_words(path):
    d = json.load(open(path))
    words = []
    for seg in d["transcription"]:
        for t in seg["tokens"]:
            txt = t["text"]
            if txt.startswith("[_") or not txt.strip():
                continue
            a, b = t["offsets"]["from"] / 1000, t["offsets"]["to"] / 1000
            if txt.startswith(" ") or not words:
                words.append([txt.strip(), a, b])
            else:  # continuation token / punctuation
                words[-1][0] += txt
                words[-1][2] = b
    out = []
    for w, a, b in words:
        for piece in re.split(r"[\s\-]+", NUM.get(norm(w), w)):
            if norm(piece):
                out.append((norm(piece), a, b))
    return out


def fmt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def align(lines, ww):
    """Return list of (word, start, end) per script word, constrained to its line window."""
    sw = []  # (display_word, norm, line_idx)
    for li, l in enumerate(lines):
        for w in l["text"].split():
            if w == "—":
                if sw and sw[-1][2] == li:
                    sw[-1][0] += " —"
                continue
            n = norm(w.replace("—", ""))
            sw.append([w, n, li])
    a = [x[1] for x in sw]; b = [x[0] for x in ww]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    times = [None] * len(sw)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (ww[blk.b + k][1], ww[blk.b + k][2])
    # clamp to line windows, then interpolate gaps by character weight
    for i, (w, n, li) in enumerate(sw):
        L = lines[li]
        if times[i] and not (L["start"] - 0.4 <= times[i][0] <= L["end"] + 0.4):
            times[i] = None
    res = []
    for li, L in enumerate(lines):
        idx = [i for i, x in enumerate(sw) if x[2] == li]
        starts = [None] * len(idx)
        for k, i in enumerate(idx):
            if times[i]:
                starts[k] = max(L["start"], min(times[i][0], L["end"]))
        if starts and starts[0] is None:
            starts[0] = L["start"]
        # fill missing starts: distribute by character length between known neighbours
        k = 1
        while k < len(idx):
            if starts[k] is not None:
                k += 1; continue
            j = k
            while j < len(idx) and starts[j] is None:
                j += 1
            t0 = starts[k - 1]
            t1 = starts[j] if j < len(idx) else L["end"]
            lens = [len(sw[idx[m]][0]) + 1 for m in range(k - 1, j)]  # word k-1 .. j-1
            tot = sum(lens); acc = 0
            for m in range(k, j):
                acc += lens[m - k]  # length of the preceding word
                starts[m] = t0 + (t1 - t0) * acc / tot
            k = j
        # monotonic
        for m in range(1, len(starts)):
            starts[m] = max(starts[m], starts[m - 1] + 0.05)
        for m, i in enumerate(idx):
            end = starts[m + 1] if m + 1 < len(idx) else L["end"]
            res.append({"w": sw[i][0], "start": round(starts[m], 3), "end": round(max(end, starts[m] + 0.05), 3), "line": li})
    return res


def cues(words, lines, maxc, maxdur=6.0):
    out = []
    for li in range(len(lines)):
        lw = [w for w in words if w["line"] == li]
        cur = []
        def flush():
            if cur:
                prev = out[-1] if out else None
                # never leave one short orphan word on its own caption: join it to the caption before
                if prev is not None and prev.get("li") == li and len(cur) == 1 and len(cur[0]["w"]) <= 12:
                    prev["words"].append(cur[0]["w"]); prev["end"] = cur[0]["end"]
                else:
                    out.append({"start": cur[0]["start"], "end": cur[-1]["end"], "words": [x["w"] for x in cur], "li": li})
        for i, w in enumerate(lw):
            txt = " ".join(x["w"] for x in cur + [w])
            if cur and (len(txt) > 2 * maxc or w["end"] - cur[0]["start"] > maxdur):
                flush(); cur = []
            cur.append(w)
            # prefer breaking after sentence punctuation when cue is reasonably full
            if re.search(r"[.?!]$", w["w"]) and len(" ".join(x["w"] for x in cur)) > maxc * 0.6 and i < len(lw) - 1:
                flush(); cur = []
        flush()
    # wrap into <=2 lines, balanced
    for c in out:
        ws = c["words"]; text = " ".join(ws)
        if len(text) <= maxc:
            c["text"] = text
        else:
            best = None
            for k in range(1, len(ws)):
                l1, l2 = " ".join(ws[:k]), " ".join(ws[k:])
                score = max(len(l1), len(l2)) + (0 if re.search(r"[,.?!]$", ws[k - 1]) else 3)
                if best is None or score < best[0]:
                    best = (score, l1 + "\n" + l2)
            c["text"] = best[1]
        c["text"] = c["text"].replace(" —", " —")
    # hold captions slightly past the last word but never overlap the next cue
    for i, c in enumerate(out):
        nxt = out[i + 1]["start"] if i + 1 < len(out) else c["end"] + 1
        c["end"] = min(c["end"] + 0.25, nxt - 0.02)
    return out


def titlecase(t):
    small = {"to", "and", "of", "the", "a", "if"}
    ws = t.lower().split()
    return " ".join(w if (i and w in small and not ws[i - 1].endswith(":")) else (w.upper() if w in ("pm:", "pm") else w.capitalize()) for i, w in enumerate(ws))


def write_srt(path, cs):
    with open(path, "w", encoding="utf-8") as f:
        for i, c in enumerate(cs, 1):
            f.write(f"{i}\n{fmt(c['start'])} --> {fmt(c['end'])}\n{c['text']}\n\n")


def main():
    nl = json.load(open(os.path.join(VID, "audio", "narration_lines.json")))
    lines = nl["lines"]
    if os.environ.get("CAPTION_MODE") == "proportional":
        # time each word inside its exact synthesized line window, weighted by word length
        words = []
        for li, l in enumerate(lines):
            ws = []
            for w in l["text"].split():
                if w == "—" and ws:
                    ws[-1] += " —"
                elif w != "—":
                    ws.append(w)
            wt = [len(w) + 1.5 for w in ws]
            tot, acc = sum(wt), 0.0
            for w, x in zip(ws, wt):
                a0 = l["start"] + (l["end"] - l["start"]) * acc / tot
                acc += x
                words.append({"w": w, "start": round(a0, 3), "end": round(l["start"] + (l["end"] - l["start"]) * acc / tot, 3), "line": li})
    else:
        words = align(lines, whisper_words(sys.argv[1]))
    os.makedirs(os.path.join(VID, "captions"), exist_ok=True)
    json.dump(words, open(os.path.join(VID, "captions", "words.json"), "w"), indent=0, ensure_ascii=False)
    long = cues(words, lines, 42)
    write_srt(os.path.join(VID, "captions", "v005-16x9.srt"), long)
    write_srt(os.path.join(VID, "captions", "v005-short-9x16.srt"), cues(words, lines, 22, 3.0))
    with open(os.path.join(VID, "captions", "youtube-chapters.txt"), "w") as f:
        for i, ch in enumerate(nl["chapters"]):
            t = 0 if i == 0 else ch["start"] - 0.5
            f.write(f"{int(t // 60)}:{int(t % 60):02d} {titlecase(ch['title'])}\n")
    print(len(words), "words,", len(long), "cues; max cue chars",
          max(max(len(x) for x in c["text"].split("\n")) for c in long))


if __name__ == "__main__":
    main()
