# Music-First Singing Pipeline: Audit and Smallest Next Step

19 November 2026. Based on the first singing video, v016 *Controlla*. Nothing was installed or changed for this report.

## 1. What v016 actually used

| Question | Answer |
|---|---|
| Vocal separation | **Yes.** Demucs `htdemucs`, installed today in `~/.venvs/demucs`. It runs on the Mac's GPU and took about 3 s for 34 s of audio. The stem is in `videos/v016-controlla-singing/audio/stems/`. |
| Transcription and alignment | whisper.cpp `ggml-small` with word timestamps, run on the vocal stem. It mis-hears the patois and Creole: "Alessa" for *anlé sa*, "face a brap" for *féséy brap*, "boom-pa" for *bumpa*. Phrase onsets came from **my own one-off energy and onset measurement**, matching each song phrase to each Veo clip. **That code was run inline and never saved as a script.** |
| Word or phoneme timestamps saved | **No file exists.** The phrase timings live only in `production-timeline.md` and in the `source_in` and `speed` values in `spec.json`. Nothing works at phoneme level. |
| Lip-sync model | **None.** Veo 3.1 sang the lyrics from the prompt in its own voice. FilmCraft only **slid each clip into place and changed its overall speed** (1.15–1.35×). |
| Beat grid | shortkit's beat detection: 128 BPM, confidence 0.99. |
| Not installed | WhisperX, Montreal Forced Aligner, ELYSY, MuseTalk, LatentSync, MediaPipe (face landmarks), Ollama |

## 2. Why the lip-sync is off: what can and can't be fixed

| Cause | Effect | Fixable? |
|---|---|---|
| **The source animation (Veo), the main cause** | Veo sings in its own rhythm. Fast lines came out 1.2–2.5× slower than the record (e.g. "coulda, coulda carnival…" took 3.7 s in Veo against 1.5 s in the song), and syllable spacing inside a line differs. | Only by generating differently (see 3B) or by a real lip-sync model (3C). |
| **Editing, secondary** | One offset and one speed per shot can pin the **first and last syllable** only. Everything in between drifts. "I want to see you control bumpa" improved once it got its own syllable-anchored speed. | Partly: more anchors per line (split into sub-shots) and automated fitting. |
| **Lyric timing, not the bottleneck** | Phrase onsets from the vocal stem are accurate to about ±0.05 s. Word labels are wrong for the Creole words, but the **timing** is fine. | It only needs a manual correction file. |

**What looks convincing:** her identity across the shots, the outfit-change cuts, the dance cutaways, and the timing of the intro shouts.

**What fails:** syllable-level mouth shapes on fast chorus lines, and visible speed-up on the 1.35× shot.

**I can't measure lip-sync quality objectively yet.** No face-landmark tool is installed, so my statements are about audio timing, not about the mouth.

## 3. Smallest changes that fix it, in order

### A. Make today's one-off steps reusable (no installs)

1. **`shortkit-song.py`** turns the song file, a lyrics file and a chosen section into `song.json` plus `lyrics-timing.json`, `.lrc` and `.srt`. It runs:
   - Demucs to make the vocal stem;
   - the existing beat grid;
   - vocal-burst detection to find phrases;
   - whisper.cpp to get word times, with the **supplied lyrics as the text**.

   `lyrics-timing.json` is the **manual-correction file**: edit a word's start or end there, and everything downstream follows.
2. **`shortkit-storyboard.py`** turns `song.json` into a `shot-sheet.md` with ready-to-paste Flow prompts, plus a draft `spec.json`. Each singing clip is planned around **one or two phrases (2–4 s)**, with the exact second of each line. Dance cutaways are planned on instrumental passages and on lines too fast to sync. This automates what I did by hand today.
3. **`shortkit-align.py`** measures the singing in each downloaded Veo clip and fits it to the song phrase, anchored on several syllables rather than one. It writes `source_in` and `speed` for each sub-shot straight into `spec.json`. Lines needing more than 1.25× are flagged for a dance cutaway or a re-generation.
4. **Lip-sync QC (optional, needs approval to install MediaPipe):** measure mouth opening frame by frame and correlate it with the vocal envelope. That gives a real **sync score per shot**, so we stop guessing.

All of this sits on the existing shortkit `plan → build → export → qc`; FilmCraft is unchanged.

### B. Change how clips are generated (no installs, Flow credits only)

- **Short singing takes.** Ask Veo for **one line per clip**: "sings only *'I want to see you control bumpa'* from 1.0 to 3.1 s, then holds a smile". An 8 s clip with 4 dense lines (what we did) makes Veo rush, then drift.
- **Shots planned from the timeline:**
  - **Close-ups:** on the recognisable, slower lyrics: the hook, "control bumpa" and "yuh ready?".
  - **Dance cutaways:** on breaks and on lines too fast to sync.
  - A sensible split for 24 s is about 15 s of singing to 9 s of dance.
- **Same start frame** for every take, and the "no text, no watermark" line in every prompt.

### C. A real lip-sync model, only if A + B are not tight enough (needs approval)

- **What it is:** LatentSync 1.6 on a rented RTX 4090 (about $1–3 per test). It runs **only on the close-ups**, using the vocal stem from A1. It repaints just the mouth area, so her identity stays.
- **Alignment and lip-sync are different jobs.** Alignment finds *when* each word happens; a lip-sync model *draws* the mouth. Phoneme timing (Montreal Forced Aligner) only helps if a lip-sync model or viseme rig uses it. Veo cannot, so phonemes are **not** needed for A and B.
- **WhisperX** (needs approval): only worth adding if whisper.cpp word boundaries turn out too loose. It would go in the existing Demucs environment, since PyTorch is already there.
- **ELYSY:** an unverified GitHub project. We already have its building blocks (Demucs and Whisper), so I would not add it.

## 4. Proof of concept (8–10 s)

**Section:** song 15.1–24.1 s, the first chorus half ("controlla … bumpa … whine down … féséy brap … coulda"). This is where the current cut leans on 1.2–1.35× speed-ups and dance cover.

| | Version A (current) | Version B1 (A + B) | Version B2 (C), optional |
|---|---|---|---|
| Method | Cut from today's export | Per-line Veo takes from the new storyboard, aligned by `shortkit-align` | LatentSync on the current close-ups |
| Cost | 0 | About 4–5 Flow clips | About $1–3 GPU, needs approval |
| Installs | none | none | needs approval |

All three are finished in FilmCraft, then compared side by side on:
- the sync score (if MediaPipe is approved) and your viewing at full size;
- identity;
- head motion;
- artifacts;
- time and cost.

## 5. Workflow for future songs

`song + lyrics` → **shortkit-song** → review and correct `lyrics-timing.json` → **shortkit-storyboard** → **generate per-line takes in Flow** → **shortkit-align** → (optional) **lip-sync on close-ups** → shortkit `plan → build → export → qc`

**Cost:** run A1–A3 in a fresh Sonnet session. Use Opus only for storyboard choices and the visual review.
