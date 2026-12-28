# Pipeline determinism and cost baseline: how much of the FilmCraft pipeline can become scripts + skills run by a cheaper model

Scope and method. Read-only inspection of `/Users/Codes/faceless-youtube` (AGENTS.md, README.md, `scripts/`, `videos/`), aggregate-only parsing of the Claude Code session logs in `~/.claude/projects/-Users-Codes-faceless-youtube/*.jsonl` and of the Codex rollouts under `~/.codex/sessions` whose recorded working directory is this workspace, `ffprobe` on existing exports, plus web research. No pipeline script, FilmCraft command, render or TTS was run. No message text, credentials or tokens were read out or copied.

Labels used below: **MEASURED** = counted from workspace files or logs; **ESTIMATE** = derived by me from measured numbers with stated assumptions; **EXTERNAL** = from a web source.

Three corrections to the brief that the report writer should carry forward:

1. **The production sessions ran on Claude Opus 5.5, not Fable 5.2.** Every assistant record in the two production sessions carries model id `claude-opus-5-5` (MEASURED). Fable 5.2 appears only in two research sessions (one 4-minute session on 2026-11-18 and the current research session). All "premium model" costs below are therefore Opus 5.5 costs.
2. **Codex (model `gpt-5.6-sol`) did the earliest work** (001-example, v002, and at least part of v005), 2026-11-12 to 11-16 (MEASURED from 9 Codex rollouts with this workspace as cwd).
3. **The workspace already contains the beginning of the "deterministic" architecture**: a shared package `scripts/shortkit/` and a spec-driven builder (`shortkit-plan.py`, `shortkit-skeleton.py`), created 2026-11-18. v012 is the first video built from a `spec.json` with no `v012-*.py` script. There is no `.claude/` directory, no skill, and no CLAUDE.md in the workspace (MEASURED).

---

## 1. Pipeline map: which stages are reusable code, one-off scripts, or ad-hoc model commands

### Takeaway
Through v011 every video got its own freshly written scripts (20 scripts / 2,415 lines for six Shorts; 17 scripts / 3,488 lines for the documentary), in which roughly half of the lines repeat another video's script; exports, QC, transcription and frame review were never scripted at all and were typed by the model as inline shell each time. `shortkit` (1,455 lines + 36 tests) already standardises music/beat/SFX planning, the FilmCraft CLI wrapper, reframing maths and a spec-to-timeline builder, but it does not yet cover narration, captions, export or a QC command.

### Cited Findings

**Size and shape of the code (MEASURED, `wc -l` and Python `ast`/`difflib` over `/Users/Codes/faceless-youtube/scripts`)**
- `scripts/` holds 9,842 lines in total (Python, shell, tests, one JSON spec). — local: `/Users/Codes/faceless-youtube/scripts`
- v005 documentary: 16 Python scripts + 1 shell script, 3,488 lines (`v005-*.py`, `v005r2-*.py`), including two graphics generators of 686 and 417 lines. — local: `/Users/Codes/faceless-youtube/scripts/v005-gen-graphics.py`, `/Users/Codes/faceless-youtube/scripts/v005r2-gen-graphics.py`
- Shorts v006–v011: 20 per-video Python scripts, 2,415 lines, i.e. about 400 lines and 3.3 scripts per Short (`vNNN-build-short.py`, `vNNN-synth-audio.py`, `vNNN-narration.py`, variants such as `v010-build-story.py`, `v011-build-vo.py`). — local: `/Users/Codes/faceless-youtube/scripts/v006-build-short.py` … `/Users/Codes/faceless-youtube/scripts/v011-synth-phonk.py`
- Shared package `scripts/shortkit/`: 13 modules, 1,455 lines; CLIs `shortkit-plan.py` (113), `shortkit-skeleton.py` (221), `shortkit-v011-audio-test.py` (114); tests 526 lines with 36 test functions. — local: `/Users/Codes/faceless-youtube/scripts/shortkit/__init__.py`, `/Users/Codes/faceless-youtube/scripts/tests`

**Duplication across the per-video scripts (MEASURED)**
- In each of the 8 Short build scripts, 42–65 % of the non-blank, non-comment lines appear verbatim in at least one other build script (v006 44 %, v007 47 %, v008 50 %, v009 54 %, v010-short 65 %, v010-story 42 %, v011-short 56 %, v011-vo 45 %). — local: `/Users/Codes/faceless-youtube/scripts/v0*-build-*.py`
- Pairwise line-sequence similarity between consecutive build scripts is 0.37–0.50 (v006→v007 0.39, v008→v009 0.41, v009→v010 0.50); narration scripts are 0.51–0.65 similar to each other (they differ only in the `LINES` table, output folder and voice). — same files
- The same helper is re-declared again and again: an `fc()` CLI wrapper is defined in 10 per-video scripts, `main()` in 22, tick conversion `t()` in 5, audio primitives `tone`/`env`/`add`/`write` in 5–7. `v011-build-short.py` imports `v010-build-short.py` through `importlib` to reuse its helpers. — local: `/Users/Codes/faceless-youtube/scripts/v011-build-short.py`
- The whole FilmCraft vocabulary used by the 8 build scripts is 21 commands; the most frequent call sites are `effects.setParam` (25), `timeline.place` (22), `clip.rename` (13), `clip.audioGain` (13), `timeline.setTrack` (11), and 8 each of `file.newSequence`, `file.import`, `clip.fillFrame`, `sequence.applyVideoTransition`, `file.save`. — same files
- What actually differs per video is data: tables named `CLIPS`/`SHOTS` (6–23 rows), `CAPTIONS`, `TEXTS`/`LABELS` (2–6 rows), `TRANSITIONS` (5–15 rows), narration `LINES` (4–9 rows). Only three transition effects are ever used (`flash` 36 occurrences, `zoom_blur` 24, `dip`/`dip_to_color` 8). — same files
- Parameters drift between videos with no visible reason: caption bottom margin 0.07 / 0.19 / 0.26, caption size 52 / 58, master limiter ceiling −6.5 in seven scripts and −9.5 in one. — same files

**Stage-by-stage map (MEASURED from scripts and from tool-call categories in the logs)**

| Stage | What exists today | Kind |
|---|---|---|
| Folder scaffold, naming | README says "copy `videos/001-example/`"; real folders differ (v006–v008 use `assets/` + `new-video/` + `reference-clips/`; v009–v012 keep clips in the folder root; SRT names vary) | Ad hoc |
| Inventory / probe | `v005-inventory.py` only (150 lines, v005-specific). For Shorts the model runs `ffprobe` inline (3–11 `ffprobe` shell calls per Short) | One-off + ad hoc |
| Script wording / narration text | `script.txt`, `*-script.md`, `production-timeline.md` per video; narration lines live inside `vNNN-narration.py` as (approved text, spoken text) pairs | Model each time |
| TTS (Kokoro, local) | 5 near-identical `vNNN-narration.py` files (36–42 lines each) + `v005-kokoro-narration.py`; 13 scripts reference Kokoro | One-off copies of one template |
| Transcription / caption timing (Whisper) | No Short script calls Whisper; the model typed it inline 2–12 times per Short (43 transcription tool calls in the main session). `v005-captions.py` is v005-only | Ad hoc |
| Shot selection, in/out points | Hand-entered `SHOTS` tables in each build script | Model each time |
| Reframing 16:9/9:16, punch-ins | Hand-picked `(scale, src_x, src_y[, end_scale])` tuples per shot; the maths is now shared in `shortkit/framing.py` (37 lines) | Judgement by model; maths reusable |
| Timeline assembly in FilmCraft | `vNNN-build-*.py` per video (v006–v011); `shortkit-skeleton.py` builds from a spec (v012) | One-off → reusable since 11-18 |
| Music / SFX | v006–v011: synthesised per video by `vNNN-synth-*.py` (97–185 lines each); since 11-18: `shortkit` library (`shared/music/tracks.csv`, `shared/sfx/sfx.csv`, beat detection, ducking, SFX lanes) | One-off → reusable |
| Captions in the edit | `captions.import` + `captions.setStyle` appear in only 2 build scripts (v006, v007); later videos use text labels plus an SRT file; skeleton has no caption step | One-off / missing |
| Export | No per-video script calls `file.exportMedia`; the wrapper `shortkit/filmcraft.py` has an `export()` method (accepts `preset` or `loudnessLufs`), but nothing calls it in a pipeline. The model issued 3–11 export invocations per Short by hand | Ad hoc |
| QC | `shortkit/qa.py` (39 lines: ffprobe probe, EBU R128 loudness, silence detect, mean volume) is imported by library/test CLIs only; per Short the model typed `ebur128`/`volumedetect` 7–13 times and `blackdetect`/`silencedetect` 2–6 times inline | Ad hoc (functions exist, no command) |
| Visual review | Model extracts frames with ffmpeg and reads PNGs (103 image reads + 47 frame-extraction calls in the main session) | Model each time |

**What `shortkit` standardises today (MEASURED, module docstrings)**
- `paths`, `styles` (named music styles with BPM ranges), `library` (licence-checked track selection, SFX lookup, usage log), `beats` (aubio beat detection, grid fitting, cache, manual overrides), `timing` (snap cuts to beats within a tolerance, locked cuts, drop alignment), `audio_plan` (pure-data plan: music segments, ducking keyframes, snapped cuts, SFX placements), `filmcraft` (one wrapper for live Bridge or headless `--project … --save` mode, frame-accurate time helpers, `export()`), `place_audio`, `framing`, `structure` (bar-based section spec → seconds, cuts, shots, events), `qa`, `synth`. — local: `/Users/Codes/faceless-youtube/scripts/shortkit/__init__.py`
- `shortkit-plan.py` turns a spec into a plan without touching FilmCraft and reports missing sources, too-short sources and warnings; `shortkit-skeleton.py` creates the project (it refuses to overwrite an existing file) or refreshes the open one, placing shots with framings, labels, effects/transitions, music, SFX lanes and section markers. — local: `/Users/Codes/faceless-youtube/scripts/shortkit-plan.py`, `/Users/Codes/faceless-youtube/scripts/shortkit-skeleton.py`
- v012's `spec.json` is 7,039 bytes (6 sections, 5 sources) and replaces what was ~400 lines of per-video Python. — local: `/Users/Codes/faceless-youtube/videos/v012-Dark Kawaii 🖤 vs Pastel Kawaii 🩷/spec.json`
- Not in `shortkit-skeleton.py`: captions (0 mentions), export (0), QC/loudness (0); narration is referenced twice but there is no shared TTS module. — local: `/Users/Codes/faceless-youtube/scripts/shortkit-skeleton.py`

### Inferences
- The per-video build scripts are a data table wrapped in the same ~80 lines of control flow. That is exactly the shape that converts to "one parameterised builder + one data file per video", and the owners' agent already started that conversion on 2026-11-18.
- The largest remaining ad-hoc area is not assembly but everything after it: export, loudness/black/silence checks, re-transcription, frame extraction. None of it is scripted, and the measured spend (section 2) shows it costs more than assembly.
- Parameter drift (caption margin, limiter ceiling) is a symptom of the model re-deciding fixed house style on every video; a config file would remove both the tokens and the inconsistency.

### Gaps
- I did not open `.fcproj` files or run `filmcraft-cli inspect`, so I cannot confirm that each project's timeline matches its build script (the user may have edited in the app).
- v002–v004 have no per-video build scripts in `scripts/` except `synth-korea-*.py`; how those edits were assembled (probably direct MCP/CLI calls from Codex) was not reconstructed.
- CapCut usage is permitted by AGENTS.md, but I found no CapCut project in the folders inspected; not investigated further.

---

## 2. Where the tokens go: measured premium-model usage and cost

### Takeaway
Seven Shorts (v006–v012), one 12-minute documentary and the shortkit toolkit cost **$104.84 at Opus 5.5 list prices** across two Claude Code sessions; a Short cost a **median $5.26 (range $2.76–$15.39)**, or a median $4.47 for the five Shorts not distorted by oversized context. **79 % of the spend is input-side (re-reading a 110–960 K-token context on every one of 33–78 round-trips per Short); only 21 % is output**, so the lever is fewer round-trips and a smaller context, not shorter answers.

### Cited Findings

**Prices used (EXTERNAL, and cross-checked)**
- Opus 5.5: $4 input, $5 five-minute cache write, $8 one-hour cache write, $0.20 cache read, $20 output per million tokens. Fable 5.2: $8 / $10 / $16 / $0.20 / $40. Sonnet 5.5: $2 / $2.50 / $4 / $0.10 / $10. Haiku 5.5: $0.10 / $0.125 / $0.20 / $0.01 / $0.50 for prompts up to 100,000 tokens and $0.50 / $0.625 / $1 / $0.05 / $2.50 above that. — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- Cross-check (MEASURED): the logs contain Claude Code's own cost snapshot records; applying the list prices above to my de-duplicated token sums reproduces them to the cent ($7.21 for the first 79 calls of session 1fac15e2; $2.19 for the Fable session; $87.48 from the log versus $88.25 in the snapshot for the main session, a 0.9 % gap). — local: `~/.claude/projects/-Users-Codes-faceless-youtube/*.jsonl` (`cost-state` records)
- GPT-5.6 Sol (the Codex model): $4 input, $0.40 cached input, $20 output per million tokens, described as promotional pricing available until 2026-11-30. — [OpenAI model page](https://developers.openai.com/api/docs/models/gpt-5.6-sol.md)

**Sessions (MEASURED; assistant records de-duplicated by API message id)**

| Session | Model | Log span (UTC) | Active time (gaps < 5 min) | API calls | Human prompts | Output tokens (of which thinking) | Cache-read tokens | Cache-write tokens | Uncached input | List cost |
|---|---|---|---|---|---|---|---|---|---|---|
| 97040b06 (v005–v011) | claude-opus-5-5 | 11-16 18:00 → 11-18 10:06 (40.1 h) | 4.95 h | 632 | 56 | 898,066 (332,049) | 235,817,384 | 2,794,005 | 1,400 | $87.48 |
| 1fac15e2 (shortkit + v012) | claude-opus-5-5 | 11-18 10:01 → 15:29 (5.5 h) | 0.98 h | 152 | 14 | 239,460 (75,700) | 38,061,897 | 619,657 | 330 | $17.36 |
| 5016708b (web research, no video) | claude-fable-5-2 | 11-18 14:16 → 14:20 | 0.07 h | 8 | 1 | 18,834 (5,448) | 544,909 | 83,202 | 16 | $2.19 |
| 8cc74935 (this research task; excluded) | claude-fable-5-2 | 11-19, in progress | — | — | — | — | — | — | — | not production |

- Tool calls by name, main session (692): Bash 502, Read 112, Write 46, WebSearch 14, WebFetch 10, Edit 4, ToolSearch 2, Skill 1, AskUserQuestion 1. Second session (175): Bash 109, Write 30, Edit 18, Read 13, WebFetch 3, ToolSearch 1, WebSearch 1. — local: session logs
- Main-session cost composition: cache reads $47.16 (54 %), one-hour cache writes $22.35 (26 %), output $17.96 (21 %), uncached input under $0.01. — local: session logs × [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- Context size per API call in the main session: median 234,204 tokens, mean 377,551, maximum 963,346; three compactions, the first only at 967,747 tokens. Second session: median 260,230, maximum 408,024, no compaction. — local: session logs
- Small-model side usage reported by Claude Code's snapshot for the main session: Haiku 5.5, 286,420 input and 23,380 output tokens, 14 web searches, $0.18. — local: session logs (`cost-state`)

**Per video (MEASURED; each human turn is assigned to the video id that appears most often in that turn's prompt and tool inputs, carried forward when none appears)**

| Video (final length) | Human turns | Turns after first export | API calls | Output tokens | Cache-read tokens | Cache-write tokens | List cost | Export invocations | Tool errors | Active time |
|---|---|---|---|---|---|---|---|---|---|---|
| v005 documentary (718.2 s, plus revision 2 and a 9:16 cut) | 23 | 19 | 323 | 487,972 | 135,538,528 | 1,616,828 | $49.80 | 13 | 17 | 2.73 h |
| v006 (34.2 s) | 13 | 5 | 71 | 84,615 | 63,637,545 | 121,031 | $15.39 | 10 | 1 | 0.48 h |
| v007 (35.2 s) | 4 | 0 | 48 | 43,733 | 8,572,413 | 113,343 | $3.50 | 5 | 3 | 0.24 h |
| v008 (31.4 s) | 7 | 5 | 43 | 64,765 | 7,542,451 | 437,865 | $6.31 | 7 | 0 | 0.27 h |
| v009 (35.6 s, 2 variants) | 2 | 1 | 33 | 53,154 | 3,681,155 | 119,781 | $2.76 | 3 | 1 | 0.17 h |
| v010 (43.6 s + 32.6 s variant) | 2 | 1 | 36 | 69,144 | 6,941,368 | 212,507 | $4.47 | 5 | 1 | 0.22 h |
| v011 (24.3 s + 19.5 s variant) | 5 | 4 | 78 | 94,683 | 9,903,924 | 172,650 | $5.26 | 11 | 2 | 0.45 h |
| shortkit toolkit build (tested on v011 audio) | 4 | — | 79 | 133,855 | 13,169,953 | 236,684 | $7.21 | — | 7 | 0.52 h |
| v012 (22.2 s; first spec-driven video, includes extending shortkit) | 10 | 4 | 73 | 105,605 | 24,891,944 | 382,973 | $10.15 | 4 | 4 | 0.44 h |

- Distribution over the seven Shorts v006–v012: cost median $5.26, mean $6.83, range $2.76–$15.39. Over v007–v011 only (normal context size): median $4.47, mean $4.46; output tokens 43,733–94,683 (median 64,765); cache-read tokens 3.7–9.9 million (median 7.5 million); cache-write 113,343–437,865 (median 172,650); API calls 33–78 (median 43); active agent time 10–27 minutes (median about 14). — local: session logs
- v006 cost $15.39 for 71 calls because each call re-read roughly 900,000 tokens of context left over from v005 (63.6 million cache-read tokens / 71 calls); v007–v011, after compaction, averaged 110,000–195,000 tokens per call. — local: session logs
- Cost per finished second of the primary export: v007 $0.10, v008 $0.20, v009 $0.08, v010 $0.10, v011 $0.22; v005 documentary $0.069 per second ($4.16 per finished minute). — local: session logs and `ffprobe` on `/Users/Codes/faceless-youtube/videos/*/exports/*.mp4`, `/Users/Codes/faceless-youtube/videos/v005-november-17-blackout/final/v005-documentary-1080p.mp4`

**Share of spend by activity, Shorts v007–v011 pooled, $22.29 (MEASURED; each API call's full cost is assigned to the action that call issued, split evenly when a call issued several)**

| Activity | Share | $ |
|---|---|---|
| ffmpeg/ffprobe shell (probe, loudness, black/silence checks, audio processing) | 16.4 % | 3.65 |
| Visual review (extracting frames + reading images) | 12.9 % | 2.88 |
| Replies and plans with no tool call | 9.1 % | 2.03 |
| Export/render invocations | 8.7 % | 1.94 |
| FilmCraft CLI calls (inspect, edits) | 8.4 % | 1.87 |
| Whisper transcription | 8.1 % | 1.80 |
| Other tools (tool search, skill, question) | 7.6 % | 1.70 |
| Ad-hoc inline Python | 6.6 % | 1.47 |
| Writing/editing scripts | 5.4 % | 1.21 |
| Other shell | 4.5 % | 1.00 |
| FilmCraft CLI discovery (`describe`, `commands`) | 3.5 % | 0.77 |
| Running audio/TTS scripts | 3.0 % | 0.68 |
| Running build scripts | 2.2 % | 0.49 |
| Writing SRT/markdown/JSON files | 1.7 % | 0.38 |
| Remainder (other Python, reading text, web, listing files) | 1.8 % | 0.39 |

- Grouped the way the brief asks, for Shorts v007–v011: reading media/frames 12.9 %; writing code (scripts + inline Python + other files) 13.7 %; FilmCraft/CLI work (CLI + discovery + export + running build and audio scripts) 25.8 %; improvised QC and transcription 24.5 %. — local: session logs
- Whole main session, same method ($87.48): ad-hoc inline Python 10.5 %, FilmCraft CLI 9.6 %, no-tool replies 9.3 %, web research 8.6 % (v005 fact research), ffmpeg/ffprobe 7.3 %, running build scripts 7.2 %, reading frames 6.6 %, running audio/graphics scripts 6.0 %, exports 5.9 %, writing scripts 4.5 %, transcription 4.4 %, frame extraction 3.7 %, FilmCraft discovery 2.3 %. — local: session logs
- Output tokens in the main session (898,066): thinking 37.0 % (measured field); script files written with Write/Edit 15.8 % (about 142,000 tokens); ad-hoc Python 6.8 %; text to the user 6.8 %; FilmCraft CLI command text 5.4 %; audio/graphics script runs with inline code 4.9 %; other files 4.7 %; export commands 4.2 % (non-thinking split apportioned by character count). — local: session logs
- 99 images were returned to the model in the main session (103 image-read calls, 4 failed) and 10 in the second; frame extraction used 47 ffmpeg calls. — local: session logs
- FilmCraft command discovery (`describe`/`commands`) was run 22 times in the main session and 8 times in the second, and its output was 13.9 % and 11.2 % of all tool-result text entering context. — local: session logs
- Codex, this workspace only (9 rollouts, 2026-11-12 → 11-16): `gpt-5.6-sol` in 4 sessions totalling 57,140,145 input tokens (56,411,136 cached), 211,298 output tokens and 425 tool calls (416 shell executions, 9 waits); `codex-auto-review` in 5 sessions totalling 13,363,377 input tokens (12,718,592 cached) and 18,464 output. Tool arguments reference 001-example and v002 in the first session and v005 in the last. — local: `~/.codex/sessions/2026/11/*`

### Inferences
- ESTIMATE: what sat in context drove the input-side bill. Modelling context contents call by call (3.5 characters per token for text, width × height / 750 per image, a 25,000-token fixed baseline) attributes the Shorts' input-side cost ($15.78 for v007–v011) roughly as: fixed baseline (system prompt, tool definitions, AGENTS.md) 31 %, earlier thinking kept in history 20 %, script source the model had written 9 %, frames 8 %, the rest spread thinly. For the whole main session ($69.52 input-side): thinking 22 %, baseline 12 %, written script source 11 %, frames 8 %. These shares are model-based, not measured.
- ESTIMATE: the gpt-5.6-sol Codex usage prices at about $29.7 at the promotional API rate (0.73 M uncached × $4 + 56.41 M cached × $0.40 + 0.211 M output × $20). The `codex-auto-review` sessions are unpriced (no published price found). Whether Codex was billed per token or through a ChatGPT plan is unknown.
- ESTIMATE: the same token volume for Shorts v007–v011 would have cost about $7.45 per Short on Fable 5.2 (cache writes and output cost twice Opus 5.5), about $2.23 on Sonnet 5.5, and $0.15–$0.74 on Haiku 5.5 depending on which prompt-size tier applies. This assumes identical behaviour, which a weaker model would not show (more retries); it only bounds the price effect.
- One long session for seven videos is the single most expensive habit visible in the logs: v006 paid about three times a normal Short purely for carrying v005's context, and v012 paid for the shortkit-build context (about 340,000 tokens per call).
- Thinking is the largest output item (37 %) and stays in history; routine assembly steps do not need it, which is an argument for a lower effort setting or a cheaper executor on those steps.

### Gaps
- Costs are list-price equivalents. The logs do not show whether the owners pay per token or use a subscription plan, so actual cash outlay is unknown.
- The main session's own snapshot says the process started 2026-11-12, but the log file's first timestamped record is 2026-11-16 18:00; token totals differ by under 1 %, so little is missing, but any earlier activity is not in the per-video table.
- Per-video attribution is by file-path mention per human turn; turns that touched two videos are assigned to one. The shortkit build is separated from v012 by the mid-session cost snapshot, but v012's $10.15 still includes extending shortkit (10 script writes, 7 test runs).
- The middle Codex session (2026-11-14 → 11-16, 27.6 M input tokens, 199 tool calls) could not be tied to a video id from tool arguments; v003/v004 are therefore not costed.
- Activity shares assign a whole call to the action it issued; they measure round-trips per activity, not the intrinsic difficulty of the activity.

---

## 3. Retry and rework rate

### Takeaway
Hard tool failures are rare (3.6 % and 6.3 % of tool results in the two production sessions), but rework is large: a Short needed a median of 5 export invocations and 4 user turns after its first export, and 37 % of all Short spend ($17.66 of $47.84) fell in turns after the first export.

### Cited Findings (all MEASURED from the session logs unless marked)
- Tool-result errors (harness error flag, Python traceback, or non-zero exit text): 25 of 692 in the main session, 11 of 175 in the second. Classes, main session: Python traceback 7, file/path not found 4, FilmCraft command error 2, bridge/connection 2, ffmpeg 2, unclassified 8. Second session: Python traceback 7, bridge/connection 1, file/path 1, unclassified 2. — local: session logs
- By tool category, main session: FilmCraft CLI calls 7, image reads 4, audio/graphics script runs 4, ffmpeg/ffprobe 3, build-script runs 2, frame extraction 2, export 1, discovery 1, transcription 1. — local: session logs
- Shell commands that kill, relaunch or script the FilmCraft app (`pkill`, `open -a`, bridge start script, AppleScript): 8 during v005, 4 during v006, 3 during v012. — local: session logs
- Export invocations per Short (CLI `export` subcommand or `file.exportMedia`, previews included): v006 10, v007 5, v008 7, v009 3, v010 5, v011 11, v012 4; median 5. Deliverables kept in `exports/`: 1, 1, 1, 2, 2, 2, 1. — local: session logs; `/Users/Codes/faceless-youtube/videos/*/exports`
- Build-script runs per video: v005 23–32 (two counting rules), v006 5, v007 7, v008 7, v009 3, v010 4, v011 14, v012 9. — local: session logs
- User turns after the first export: v006 5, v007 0, v008 5, v009 1, v010 1, v011 4, v012 4 (median 4); v005 19. — local: session logs
- Share of each video's cost spent in turns after its first-export turn: v006 23 %, v007 0 %, v008 48 %, v009 23 %, v010 46 %, v011 63 %, v012 50 %; pooled 37 %. — local: session logs
- Subject keywords present in the post-export user prompts (keyword-class counts only, a prompt can hit several classes). Shorts v006–v012: reframing/crop 4, music/SFX 4, audio level 3, voice/TTS 3, captions 2, export/render 2, order/timing 1. v005: voice/TTS 5, captions 3, order/timing 3, audio level 2, music/SFX 2, export/render 2, reframing 1. — local: session logs
- API calls made immediately after a failed tool result cost $1.73 for v005 (15 calls) and $0.04–$0.28 per Short (0–3 calls). — local: session logs

### Inferences
- Direct error recovery is about 2–3 % of spend; the expensive rework is taste and house-style corrections (framing, music, levels, voice) arriving after an export. A spec file makes each such correction a small edit plus a deterministic rebuild instead of a new round of script editing, re-export and re-inspection.
- Reframing and audio (level, music, voice) are the recurring correction classes for Shorts; caption timing is a larger issue only on the documentary. These are the places where a fixed QC step (face-in-frame check, loudness target, contact sheet) would catch problems before the user does.
- The app-restart commands indicate that the live Bridge is a fragility point; the headless `--project … --save` mode already supported by `shortkit/filmcraft.py` avoids the live app for builds.

### Gaps
- Keyword classes are a proxy; I did not read or quote prompts, so the split between "user asked for a creative change" and "user reported a defect" is not known.
- Export counts include previews and variant deliverables, so "exports redone because of a defect" is lower than the invocation counts; the logs do not distinguish them without reading content.
- No correction data exists for the Codex-built videos (001, v002–v004).

---

## 4. Classification of tasks: strong model, cheap model with a skill, or no model

### Takeaway
Eleven of the fifteen listed tasks are mechanical once a per-video spec exists and should run as scripts with no model deciding anything; the strong model is needed for four things only (script wording, shot selection/pacing, judging frames, and debugging novel FilmCraft errors), with reframing a hybrid (script proposes, vision model approves).

### Cited Findings

| Task | Bucket | Evidence in this workspace (MEASURED) |
|---|---|---|
| FFmpeg commands | **Script, no model** | The model typed loudness, black/silence and probe commands inline on every video (per Short: `ebur128`/`volumedetect` 7–13 times, `blackdetect`/`silencedetect` 2–6, `ffprobe` 3–11); this was the largest activity share for Shorts (16.4 %). The functions already exist in `shortkit/qa.py` but have no command-line entry point. |
| Video assembly | **Script, no model** (driven by a spec) | 8 build scripts repeat 42–65 % of their lines; only 21 FilmCraft commands are used; `shortkit-skeleton.py` already builds v012 from `spec.json`. |
| Subtitle placement and timing | **Script** for timing, style and margin; **cheap model with skill** to reconcile Whisper text to the approved script | Caption style values drift (margin 0.07/0.19/0.26, size 52/58); captions are imported in only 2 of 8 build scripts; Whisper was run inline 2–12 times per Short; AGENTS.md fixes the rule (approved wording, ≤ 2 lines, lower margin). |
| Audio normalization (LUFS) | **Script, no model** | `shortkit/filmcraft.py` `export()` accepts a `loudnessLufs` parameter and the code uses −14; limiter ceilings are hard-coded per script (−6.5 seven times, −9.5 once). |
| File naming/organization | **Script, no model** (a scaffold command) | Folder layouts differ between v006–v008 and v009–v012; README's only instruction is to copy the example folder. |
| Timeline transitions | **Script**; which cuts get one is part of the edit plan | Three effects in total (flash 36, zoom_blur 24, dip 8); every build script repeats the same try-`center`/`start`/`end` fallback loop. |
| Shot validation (file exists, long enough, in range) | **Script, no model** | `shortkit-plan.py` already reports missing sources and sources shorter than the planned shot. |
| Export settings | **Script, no model** | AGENTS.md names one preset (`YouTube Shorts 1080×1920`); no script exports; the model issued 3–11 export invocations per Short. |
| QC checks (ffprobe, black/silence, caption margins, loudness) | **Script, no model**; the agent only reads the pass/fail report | Same evidence as the FFmpeg row; AGENTS.md step 11 requires the checks but nothing enforces them. |
| Reframing 16:9→9:16 with faces in frame | **Hybrid**: applying a framing is a script (`shortkit/framing.py`); choosing it needs vision | Framings are hand-picked tuples per shot (e.g. three named framings reused across 8 shots in v011); reframing/crop is the joint-top correction class for Shorts; 103 image reads in the main session. A face-detection script could propose framings; I found none in the workspace. |
| Shot selection against narration | **Strong model** | `SHOTS` tables carry semantic comments tying shots to narration beats; no automation exists; AGENTS.md says narration and visual clarity control pacing. |
| Pacing decisions | **Strong model** for structure; **script** for beat snapping | `shortkit/structure.py` + `timing.py` turn "bars, cut every N beats" into frame-accurate cuts; choosing the bars and where the drop lands is editorial. |
| Script wording | **Strong model or human** | Narration tables hold (approved text, spoken text) pairs; AGENTS.md makes approved wording binding; voice/TTS is a recurring correction class. |
| Visual review of frames | **Strong multimodal model**, fed by a script-made contact sheet | 12.9 % of Short spend; frames are extracted by improvised ffmpeg commands (47 calls) and read one image at a time. |
| Debugging FilmCraft errors | **Strong model**, with known fixes written into the skill | 3.6–6.3 % tool-error rate; FilmCraft CLI calls are the top error category; 15 app restarts; AGENTS.md already warns not to claim the Bridge works until a live command succeeds. |

— local evidence for all rows: `/Users/Codes/faceless-youtube/AGENTS.md`, `/Users/Codes/faceless-youtube/scripts/shortkit/`, `/Users/Codes/faceless-youtube/scripts/v0*-build-*.py`, session logs

### Inferences
- A "cheap model follows a skill" role exists but is narrow: run plan → build → export → QC in order, read the QC report, apply a named fix or stop and escalate. The cheaper the model, the more of that sequence should be a single command, because every decision left to it is a chance to drift.
- The two vision tasks (reframing choice, frame review) decide whether a free model can be the only model: if the cheap executor cannot read images reliably, those steps must stay with the premium model or be replaced by detectors. (Whether GLM 5.3 Flash Free accepts images is for the other researcher.)
- The division of labour that fits the evidence is premium model = author of `spec.json` and reviewer of a contact sheet; scripts = everything between; cheap model = optional operator of the scripts.

### Gaps
- No face/subject detector was tested; whether automatic framing proposals are good enough for stylised generated footage is unverified.
- Caption safe-margin checking against the Shorts interface zones has no existing implementation here; the right numeric margin is a house decision, not something I could measure.

---

## 5. External evidence on "strong model designs the skill, weak model executes it"

### Takeaway
The pattern is real but conditional: curated, task-specific skills raise pass rates by about 16 points and can lift a small model past an unaided large one, yet weaker models gain nothing or lose ground when skills are generic, self-selected or model-written, and current agents still fail most open-ended video post-production tasks on quality rather than on broken commands. Vendor guidance from both Anthropic and OpenAI says to move fragile, repeatable operations into scripts.

### Cited Findings
- SkillsBench (87 tasks, 8 domains, 18 model-harness configurations): curated skills raised the average pass rate from 33.9 % to 50.5 % (+16.6 points), with per-configuration gains from +4.1 to +25.7 points; the abstract states smaller models with skills can match larger models without them, and that focused skills of at most three modules beat exhaustive bundles. — [arXiv 2602.12670](https://arxiv.org/abs/2602.12670)
- Secondary coverage of the same paper reports Haiku 4.5 with skills at 27.7 % against Opus 4.5 without skills at 22.0 %, and that skills the model wrote for itself gave null or negative results. I did not confirm these two figures in the abstract. — [Tech Wire Asia](https://techwireasia.com/2026/02/ai-agent-skills-performance-benchmark/)
- A follow-up study (UC Santa Barbara, MIT CSAIL, MIT-IBM Watson AI Lab; 34,198 real skills) found the gain erodes as conditions get realistic: Claude Opus 4.6 scored 55.4 % with curated skills force-loaded, 51.2 % choosing skills itself, 40.1 % searching a large pool, against 35.4 % with no skills. Weaker models fell below their no-skill baseline in the most realistic setting (Kimi K2.5 19.8 % versus 21.8 %; Qwen3.5-397B 19.7 % versus 20.5 %). — [The Decoder, reporting arXiv 2604.04323](https://the-decoder.com/agent-skills-look-great-in-benchmarks-but-fall-apart-under-realistic-conditions-researchers-find/)
- Anthropic's skill-authoring guide: use "low freedom (specific scripts, few or no parameters)" when "operations are fragile and error-prone", "consistency is critical" or "a specific sequence must be followed"; pre-made scripts "are more reliable than generated code", "save tokens", "save time" and "ensure consistency across uses"; scripts run "without loading their full contents into context. Only the script's output consumes tokens"; "prefer scripts for deterministic operations". — [Anthropic, Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Same guide on model tiers: "What works perfectly for Opus might need more detail for Haiku"; test a skill with every model that will run it; use a plan-validate-execute pattern in which the model writes a structured plan file that a script validates before anything is executed; develop the skill with one model instance and test it with another. — [Anthropic, Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- OpenAI's skills documentation: "Prefer instructions over scripts unless you need deterministic behavior or external tooling"; a skill is a directory with `SKILL.md` plus optional `scripts/` and `references/`; the page gives no guidance on model choice. — [OpenAI, Build skills](https://learn.chatgpt.com/docs/build-skills)
- Claude Code lets a skill set the model and effort that run it (`model`, `effort` frontmatter fields; with `context: fork` they apply to a forked subagent), and bundled scripts are "executed, not loaded". — [Claude Code skills documentation](https://code.claude.com/docs/en/skills)
- Anthropic's advisor pattern (vendor claim, 2026-04-09, older model generation): Sonnet 4.6 executing with Opus 4.6 advising gained 2.7 points on SWE-bench Multilingual at 11.9 % lower cost per task than Sonnet alone; Haiku 4.5 with an Opus advisor scored 41.2 % on BrowseComp versus 19.7 % alone, and versus Sonnet alone scored 29 % lower at 85 % lower cost per task. — [Anthropic, The advisor strategy](https://claude.com/blog/the-advisor-strategy)
- AgenticVBench (100 video post-production tasks in 4 families): the best agent stack "barely crosses 30 %", far below human experts, and the choice of harness substantially changes scores, tool-use patterns and failure modes. — [arXiv 2605.27705](https://arxiv.org/abs/2605.27705)
- Search-result summaries (not opened; treat as leads): Timeline-Bench reports that 562 of 771 uncompleted editing tasks passed technical requirements but failed quality standards; ELLMPEG reports 78 % FFmpeg command-generation accuracy for a small Qwen2.5 model with retrieval and self-reflection. — [Timeline-Bench summary](https://www.emergentmind.com/papers/2609.35143); [ELLMPEG, arXiv 2602.00028](https://arxiv.org/abs/2602.00028v1)

### Inferences
- The owners' situation matches the favourable case in the research: one narrow, curated, force-loaded skill for one workflow, not a library the model must search. The unfavourable findings (self-selection, generic skills, model-written skills left unreviewed) are avoidable by design.
- A 78 % command-accuracy figure for small models writing FFmpeg, and the "technically valid but poor quality" failure pattern in editing benchmarks, both point the same way as the local logs: do not let the cheap model compose FFmpeg or FilmCraft commands; let it invoke fixed ones, and keep editorial judgement with the strong model or a human.
- The YouTube claim is half right for this pipeline. "Premium designs once, cheap executes" works for the mechanical two-thirds. It does not remove the premium model from shot choice, framing approval and frame review, which recur per video.
- The advisor numbers are vendor-reported on older models and on coding/browsing benchmarks; they support the direction of tiering, not a specific saving for video work.

### Gaps
- No public measurement was found of a free or small model driving FilmCraft or a comparable desktop editor through a CLI; AgenticVBench and Timeline-Bench do not isolate small models.
- I found no independent 2026 benchmark of GLM 5.3 Flash Free on multi-step media tasks (out of my scope; the other researcher covers the model).
- The Babylist engineering post on hardening skills from prose to scripts returned no article body, so nothing from it is used.

---

## 6. Recommendation: smallest changes that cut premium tokens, and expected savings

### Takeaway
Finish what `shortkit` started rather than adopt a new stack: extend the spec-driven builder to captions, narration and export, add one QC command, start a fresh session per video, and package the sequence as one skill. ESTIMATE: this takes a Short from a median of about $4.50 to roughly $1.00–$1.50 on the same premium model, and to roughly $0.50–$0.90 if a cheap model (or no model) runs the assembly, before counting fewer corrections.

### Cited Findings (measured facts the recommendation rests on)
- 24.5 % of Short spend went to improvised QC and transcription commands and 8.7 % to hand-issued exports; none of these is scripted. — local: session logs (section 2)
- 13.7 % of Short spend, and 27.3 % of main-session output tokens (scripts 15.8 %, inline Python 6.8 %, other files 4.7 %), went to writing code and files that a spec replaces; v012's spec is 7,039 bytes. — local: session logs; `/Users/Codes/faceless-youtube/videos/v012-Dark Kawaii 🖤 vs Pastel Kawaii 🩷/spec.json`
- A Short took 33–78 API round-trips at 110,000–195,000 context tokens each, and one video (v006) paid about three times normal for inherited context. — local: session logs
- FilmCraft command discovery output was 11–14 % of tool-result text; the 21 commands actually used are a fixed, small set. — local: session logs; build scripts
- 37 % of Short spend was in correction turns after the first export. — local: session logs
- Anthropic's guidance for exactly this situation is low-freedom scripts plus plan-validate-execute, and testing the skill on each model tier. — [Anthropic, Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

### Inferences (the recommendation itself; all ESTIMATE)

**Minimal change set, in order of saving per unit of effort**

1. **One session per video, never one session for a week.** Costs nothing to adopt. v006 would have cost about $5 instead of $15.39; v012 about $6 instead of $10.15.
2. **One build command driven by `spec.json`, and stop writing `vNNN-*.py`.** Extend `shortkit-skeleton.py` with the three missing steps: narration (one shared Kokoro module fed by a `narration` list of approved/spoken text pairs, replacing five copies of the same 40-line script), captions (SRT from narration timings or Whisper alignment, `captions.import`, one fixed style and margin from a house config), and the master limiter/gain settings. House constants (caption size and margin, limiter ceiling, loudness target, transition length, label animation) move to one config file.
3. **One `export` command and one `qc` command.** `export` calls the existing wrapper with the fixed preset. `qc` wraps `shortkit/qa.py` and adds black-frame detection, duration and stream checks, caption-margin and line-count checks, and writes (a) a small JSON pass/fail report and (b) one contact-sheet image (a grid of frames at each cut). The agent reads one report and one image instead of issuing 15–30 inline commands and reading 6–15 separate frames.
4. **One skill (`SKILL.md` under 100 lines + a one-page FilmCraft command reference for the 21 commands used).** Steps: write or edit spec → `plan` (validates) → `build` → `export` → `qc` → review contact sheet → fix spec or stop. Include the known failure fixes (bridge restart script, headless project mode, transition alignment fallback). This removes the repeated `describe`/`commands` lookups.
5. **Tiering.** Premium model: script wording, the shot/framing plan written into the spec, and the contact-sheet review. Cheap model or no model: steps `plan` through `qc`, which are four fixed commands. In Claude Code this can be done without leaving the tool by giving the execution skill a cheaper `model` and lower `effort` in its frontmatter, or externally with OpenCode and a free model.
6. **Optional, later:** a face/subject detector that proposes framings into the spec, so the premium model approves rather than hand-picks them.

**Savings estimate per Short (ESTIMATE; Opus 5.5 list prices; baseline = measured median of v007–v011)**

| Scenario | API calls | Context per call | Output tokens | Cost per Short |
|---|---|---|---|---|
| Today (measured median) | 43 | 110–195 K | 65 K | $4.47 |
| Steps 1–4, premium model does everything | 15–20 | 40–80 K | 20–30 K | about $1.0–$1.5 |
| Steps 1–5, premium only writes the spec and reviews; scripts or a cheap model run the rest | 8–10 premium | 40–60 K | 15–20 K | about $0.5–$0.9 premium, plus cents or zero for the executor |

- Arithmetic for the middle row: 18 calls × 60,000 tokens × $0.20/M = $0.22 cache reads; about 80,000 tokens written to cache × $8/M = $0.64; 25,000 output tokens × $20/M = $0.50; total about $1.36. That is a reduction of roughly 70 % from $4.47.
- The three activity groups that the scripts absorb (improvised QC/transcription 24.5 %, exports 8.7 %, code writing 13.7 %) are 47 % of today's Short spend by themselves; the rest of the saving comes from the smaller context those removals leave behind.
- Corrections: with a spec, a framing or level correction is a few-line edit and a rebuild. If the 37 % rework share halves, that is a further saving on top; this is the least certain number here.
- Documentary-length work benefits less in proportion: v005's spend was 15 % web research and heavy one-off graphics generation, which stay with the strong model.

**What not to do**
- Do not hand the cheap model free-form FFmpeg or FilmCraft command writing; that is the task class where small models are measurably weakest and where this workspace already shows drift even with a premium model.
- Do not let the cheap model write or revise the skill; model-written skills without review are reported to give null or negative gains.

### Gaps
- The savings rows are projections from one week of data and seven Shorts; they have not been tested. The A/B test in section 7 exists to test them.
- I did not verify that `shortkit-skeleton.py` reproduces a v006–v011-style edit (those used per-shot framings and text cards the spec format may not yet express); extending the spec schema may take more than one premium session (the shortkit build so far cost $7.21 plus part of v012's $10.15).
- Whether a free model's rate limits, context window or data-handling terms allow even the four-command executor role is for the other researcher.

---

## 7. Minimal, safe A/B test with a cheaper executor

### Takeaway
Rebuild one finished, spec-driven Short (v012) in an isolated copy outside the workspace, three times with the premium model and three times with the cheap executor, using FilmCraft's headless project mode so the live app and original project are never touched; compare against the original export with ffprobe, timeline diff, frame similarity and loudness, and pass the cheap executor only if it completes unaided with matching output at under a quarter of the premium arm's cost.

### Cited Findings (facts the design relies on; MEASURED)
- v012 has a complete `spec.json`, 2 source clips (16 s), 2 images, 1 music file, a 22.19 s 1080×1920 30 fps export, and no per-video script. — local: `/Users/Codes/faceless-youtube/videos/v012-Dark Kawaii 🖤 vs Pastel Kawaii 🩷`
- `shortkit/paths.py` derives the workspace root from its own file location, so a copied tree is self-contained; `shortkit/filmcraft.py` supports `FilmCraft(project=path)` headless mode ("no app needed") and `new_project()` refuses to overwrite an existing file. — local: `/Users/Codes/faceless-youtube/scripts/shortkit/paths.py`, `/Users/Codes/faceless-youtube/scripts/shortkit/filmcraft.py`
- The control token lives in a private runtime directory outside the repository and is needed only for the live Bridge. — local: `/Users/Codes/faceless-youtube/AGENTS.md`
- Measured premium baseline for v012: 73 API calls, 105,605 output tokens, 24.9 M cache-read tokens, $10.15, 4 export invocations, 4 tool errors, 4 post-export user turns, 0.44 h active (includes shortkit development, so it overstates a pure rebuild). — local: session logs
- Anthropic recommends at least three evaluation scenarios and testing a skill with each model tier. — [Anthropic, Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

### Inferences (the test design; all a proposal)

**Job.** v012 as the "execute an existing plan" test (the claim under test). Optional second job, only if the first passes: v009 (35.6 s, 4 clips + cover image, 7 narration lines; cheapest original at $2.76 and 2 user turns) as a "write the spec from brief + script" test, to see how far down the tiers planning can go.

**Copy into an isolated directory outside the workspace** (for example `~/ab-tests/shortkit-ab/<arm>-<run>/`, one fresh copy per run):
- the video's inputs only: source clips, images, music file, `spec.json`, and any brief/script/SRT text;
- `scripts/shortkit/`, `scripts/shortkit-plan.py`, `scripts/shortkit-skeleton.py`, plus the new `export`/`qc` commands and the skill once written;
- `shared/music/` and `shared/sfx/` (CSV catalogues and the tracks the spec uses);
- `AGENTS.md`.
- Do **not** copy: the `.fcproj`, `exports/`, `Auto-Save/`, any rendered `audio/` outputs, other videos, session logs, or anything containing credentials. Keep the original export only as the read-only reference for comparison.

**Hold constant.** Same machine; FilmCraft and CLI 0.20.1; headless `--project` mode only, with no live Bridge on port 9876 during the test; identical inputs and spec; identical skill text; one identical kickoff prompt; a fixed script of allowed follow-up prompts ("QC failed, fix and retry"); limits of 3 attempts and 30 minutes per run; no paid generation, no uploads, no publishing.

**Step 0, before comparing models.** Run the four commands by hand once with no model, twice. This measures render-to-render noise (sets the similarity threshold) and shows whether a model is needed for execution at all. If the no-model run passes, the cheap-versus-premium comparison is only about who types four commands and who handles failures.

**Arms.** A: premium model (Opus 5.5, the measured incumbent) with the skill, fresh session. B: cheap executor (GLM 5.3 Flash Free in OpenCode) with the same skill. Three runs each.

**Metrics and pass thresholds for arm B**

| Metric | How | Pass |
|---|---|---|
| Completion | MP4 exists and `qc` report passes, without human help | 3 of 3 runs (2 of 3 = conditional) |
| Container conformance | `ffprobe`: 1080×1920, 30 fps, H.264 + AAC 48 kHz stereo | exact |
| Duration | `ffprobe` versus reference 22.19 s | within 1 frame (0.034 s) |
| Timeline accuracy | `inspect sequence` JSON of candidate versus a reference rebuild: clip count, start and length in frames, source-in, motion keyframes, transitions, label text | identical counts and text; timing within 1 frame; scale within 1 %, position within 5 px |
| Frame similarity | ffmpeg `ssim` of candidate against reference export | mean and worst 1-second window no lower than the Step 0 noise floor minus 0.02 (expected mean ≥ 0.97) |
| Audio | integrated loudness, true peak, silence detection | within ±1 LU of reference; true peak ≤ −1 dBTP; no new silence > 0.5 s |
| Black frames | `blackdetect` | none not present in reference |
| Captions/labels | text equals approved wording; ≤ 2 lines; inside the house margin | exact |
| Errors and retries | tool errors, export invocations, rebuilds | ≤ 2 export invocations per run (premium history: median 5); ≤ 1 retry |
| Human interventions | count of prompts beyond the scripted ones | 0 per run; fail if more than 1 across the three runs |
| Runtime | wall clock, kickoff to passing QC | ≤ 2× arm A median |
| Tokens and cost | input/output/cached tokens per run from each tool's own usage record | report all |
| Cost per successful video | total cost of all runs ÷ successful runs | < 25 % of arm A |

**Decision rule.** Adopt the cheap executor for assembly if completion, conformance, timeline, audio and intervention thresholds all pass. If it completes but needs interventions, keep the scripts and run them from the premium model at low effort (the middle row of the savings table). If Step 0 passes, consider running assembly with no model and keeping the premium model for planning and review only.

### Gaps
- The `export` and `qc` commands and the skill do not exist yet; they must be written (by the premium model, reviewed by a person) before the test can run.
- I did not run `shortkit-skeleton.py`, so I have not confirmed that a headless rebuild of v012 from its spec reproduces the shipped export; the shipped project may contain later manual edits. Step 0 will reveal this.
- Whether FilmCraft renders are bit-stable between runs is unknown; the similarity threshold must come from Step 0, not from my placeholder 0.97.
- Free-tier terms (rate limits, prompt retention or training use) may make the free model unsuitable for unreleased footage descriptions; no media leaves the machine in this design, but prompts and file names do.

---

## 8. Inputs for a cost table (30-second, 60-second, 3-minute finished video)

### Takeaway
In the current style a Short uses about 0.09–0.12 generated 8-second clips and about 2.5 narration words per finished second, cut into 0.4–0.8 shots per second, with 3–11 export passes; only the 22–44-second range is measured here, so the 60-second and 3-minute rows are extrapolations anchored on the Shorts' ratios and on the 12-minute documentary.

### Cited Findings (MEASURED: file counts, `ffprobe` durations, tables in the build scripts)

| Video | Final length | Source video files in folder (total seconds) | Clips actually placed | Shots on V1 | Images | Narration | Caption cues | Text cards/labels | Transitions |
|---|---|---|---|---|---|---|---|---|---|
| v006 | 34.2 s | 9 (135 s) | 7 | 7 | 0 | 4.7 s intro voice-over; clips' own speech otherwise | 23 | 6 | 6 |
| v007 | 35.2 s | 7 (90 s) | 6 | 6 | 0 | none (clips' own speech) | 19 | 6 | 5 |
| v008 | 31.4 s | 6 (121 s, includes a reference download) | not counted | 12 | 0 | 5 lines, 76 words, 27.1 s | 24 | 6 | 6 |
| v009 | 35.6 s | 4 (32 s) | 4 | 16 | 1 cover | 7 lines, 87 words, 29.2 s | 31 | 6 | 5 |
| v010 | 43.6 s (+ 32.6 s variant) | 4 (32 s) | 4 | 23 (13 in the variant) | 0 | 9 lines, 82 words (+ 4 lines, 43 words for the story variant) | 41 | 5 | 11 (6) |
| v011 | 24.3 s (+ 19.5 s variant) | 3 (24 s) | 3 | 20 (14 in the variant) | 1 cover | 5 lines, 63 words, 23.6 s | 23 | 3 (2) | 15 (5) |
| v012 | 22.2 s | 2 (16 s) | 2 | 6 sections | 2 | none listed in audio folder | — | per section | — |
| v005 documentary | 718.2 s | 120 (3,231 s) | not counted | — | 81 | about 712 s per narration version (3 files, 2,137 s in total) | 192 (16:9), 303 (9:16 cut) | 41 animation files + 24 overlay files | 12 chapters |

— local: `/Users/Codes/faceless-youtube/videos/*`, `/Users/Codes/faceless-youtube/scripts/v0*-build-*.py`, `/Users/Codes/faceless-youtube/scripts/v0*-narration.py`

Ratios per finished second (MEASURED, computed from the table):
- Generated clips placed: v009 0.11, v010 0.09, v011 0.12, v012 0.09 (each generated clip is 8 s and is reused in 4–7 reframed shots). Earlier style, one clip per shot: v006 0.20, v007 0.17.
- Generated source seconds per finished second: v009 0.90, v010 0.73, v011 0.99, v012 0.72; earlier style v006 3.9, v007 2.6 (much footage unused).
- Shots: v008 0.38, v009 0.45, v010 0.53, v011 0.82.
- Images: 0–2 per Short (cover or still).
- Narration: 2.7–3.0 words per second of speech (v008 2.8, v009 3.0, v011 2.7); speech fills 82–97 % of the finished length, i.e. about 2.4–2.6 words per finished second.
- Agent usage per Short (v007–v011): 33–78 API calls; 43,733–94,683 output tokens; 3.7–9.9 M cache-read tokens; 113,343–437,865 cache-write tokens; $2.76–$6.31 at Opus 5.5 list price; 3–11 export invocations; 0–5 correction turns.
- Documentary: 0.17 source video files and 0.11 images per finished second (upper bound, includes unused and revision material); $0.069 of agent cost per finished second; 23 user turns; 13 exports.
- TTS (Kokoro), transcription (Whisper), editing and rendering (FilmCraft, FFmpeg) are local with no per-use fee in this pipeline. — local: `/Users/Codes/faceless-youtube/AGENTS.md`, `/Users/Codes/faceless-youtube/README.md`
- AGENTS.md's own planning figure: a 35–60 second edit "may use roughly 25–40 shots". — local: `/Users/Codes/faceless-youtube/AGENTS.md`

### Inferences (quantities for the pricing writer; ESTIMATE unless a row says measured)

| Driver | 30 s (measured range, v009–v012 style) | 60 s (extrapolated) | 3 min (extrapolated) |
|---|---|---|---|
| Generated 8-s clips | 3–4 (5–6 in the one-clip-per-shot style) | 6–7 (up to 12) | 16–22 at the Shorts ratio; about 30 at the documentary ratio |
| Still images | 0–2 | 1–3 | 4–20 (documentary ratio gives about 20) |
| Narration | about 75 words, about 26 s of speech | about 150 words, about 52 s | about 430–470 words, about 160 s |
| Shots | 12–25 | 25–40 (AGENTS.md figure) | 70–120 |
| Caption cues | 20–30 | 40–60 | about 50 if sentence-level as in the documentary; 120–180 if punchy Shorts style |
| Export passes | 3–11 (median 5) | same | same or higher (documentary: 13) |
| Correction turns after first export | 0–5 (median 4) | same | higher (documentary: 19 for 12 minutes) |
| Agent tokens, today's ad-hoc process (Opus 5.5) | 44–95 K output; 3.7–9.9 M cache-read; 0.11–0.44 M cache-write; $2.76–$6.31 | about 1.3–1.6× the 30 s figures (fixed overhead dominates): roughly $4–$9 | about $12.50 at the documentary's $0.069/s; $15–$25 if run as one long uncompacted session |
| Agent tokens, spec + scripts process | about $1.0–$1.5 premium-only; about $0.5–$0.9 with a cheap or no-model executor | about $1.3–$2.2; about $0.7–$1.3 | about $3–$6; about $1.5–$3 |
| Local compute (TTS, Whisper, render) | no fee | no fee | no fee |

- Retry multiplier to apply to generated media: not measurable here. The folders show unused footage (v006: 9 source files for 7 placed; v008 similar), which suggests more clips are generated than placed, but the logs do not record generation attempts.

### Gaps
- No 60-second or 3-minute Short exists in the workspace; those columns are scaled from 22–44-second Shorts and one 12-minute documentary of a different format.
- How many clips or images were generated and discarded per video (the regeneration rate), and which generator and price applied, is not recorded in the workspace or logs I was allowed to read.
- v008's placed-clip count and v012's narration were not resolved from the files read.
- Agent-cost rows for the spec + scripts process are projections (section 6), not measurements.
