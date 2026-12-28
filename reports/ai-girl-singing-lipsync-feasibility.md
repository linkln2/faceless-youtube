# AI Girl Singing Video: Feasibility and Minimum Inputs

19 November 2026. Nothing was installed, bought or generated for this report.

**Evidence labels**

- **[local]**: checked on this Mac.
- **[web]**: from the project or vendor's own page, found in research on 19 Nov 2026.
- **[est]**: estimate.
- **[?]**: could not be verified.

## Short answers

1. **Can we produce this with current tools?** Everything except the lip-sync itself: footage, editing, the soundtrack, timing, captions, export and QC. Nothing installed can make her mouth follow a recording, and Veo/Flow cannot take an uploaded song as input [web; no evidence found].
2. **What is missing?**
   - An audio-driven lip-sync model that works on existing video.
   - A GPU to run it on, or a paid API instead.
   - A vocal-separation step (Demucs). It is not installed but runs on the Mac.
3. **What we need from ChatGPT:** 1 front close-up identity image and 1 half-body start frame in the outfit and living room. An optional 3/4 view. No expression set and no full-body image.
4. **What we need from you:** the original reference MP4 (the best-quality copy), the full lyrics as text, and the song title and artist. The official audio file is a bonus.
5. **Best solution:** LatentSync 1.6 on a rented RTX 4090, for quality and price. Sync Labs `lipsync-2-pro` is the paid benchmark, about $2.50 per 30 s. A free local test with a MuseTalk 1.5 MLX port on the Mac is possible, but quality is uncertain.
6. **Can we keep the same face for 30 s?** Yes, mostly. These models repaint only the mouth and jaw area, so her identity comes from the Flow clips. The real risk is drift between separate Flow clips, not the lip-sync.
7. **Test cost:**
   - A proof of concept on a rented GPU is about $1–3.
   - Running Sync as a comparison adds about $1 for 8–10 s.
   - Flow credits for 1–2 base clips come from your existing plan.
8. **Simplest proof of concept:** see the last section. It takes one Flow clip, one 8–10 s vocal stem and one LatentSync run, finished in FilmCraft.

## 1. What is installed locally

| Item | Status [local] |
|---|---|
| Hardware | Apple M4 Pro: 14 CPU cores, 20-core GPU (Metal 4), 24 GB unified memory, macOS 26.6. No NVIDIA GPU, so no CUDA. |
| Disk | 46 GB free |
| FFmpeg | 8.0.1, plus `rubberband` for time-stretching |
| Whisper | whisper.cpp `whisper-cli` with the `ggml-small` and `small.en` models; faster-whisper `small.en` in the Hugging Face cache; FilmCraft `transcript.generate` (whisper-base) |
| FilmCraft | 0.20.1, with transcription, captions-from-transcript, noise repair (`essentialSound`) and the full shortkit pipeline |
| CapCut | Installed (official desktop app) |
| Python | Homebrew 3.14, too new for most ML repos. `uv` is installed and can provide 3.10/3.11 when the time comes. No PyTorch in any venv. |
| Lip-sync, avatar or diffusion tools | None: no MuseTalk, LatentSync, Wav2Lip, LivePortrait or ComfyUI |
| Vocal separation | None: no Demucs or UVR |
| Reference video and lyrics | **Not found** in the workspace, Downloads, Desktop or Movies |

**What the existing tools can do:**

- **Veo:** generates the girl's base performance clips.
- **FFmpeg:** extracts the soundtrack and converts frame rates.
- **Whisper and FilmCraft transcripts:** rough timings only. Small Whisper models on sung patois and Creole over music will mis-hear words, so the timing has to come from the vocal stem, the known lyrics and a manual check.
- **FilmCraft and shortkit:** the full finish. That covers cuts, framing, the original soundtrack locked to the picture, captions, the −14 LUFS export, QC and the contact sheet. shortkit handles a fixed soundtrack the same way v015 handled the clip's own voice.

## 2. Lip-sync options

Only video-to-video models fit our workflow: they keep the Flow clip's face, hair, body and room, and repaint the mouth. Image-to-video avatar tools (Hedra, Sonic, Hallo, EchoMimic, Creatify) would regenerate the whole person. That gives up our Flow footage and risks the face drifting.

| | **LatentSync 1.6** (ByteDance) | **MuseTalk 1.5** (Tencent) | **Sync Labs lipsync-2-pro** |
|---|---|---|---|
| Type | Video-to-video, diffusion [web] | Video-to-video, mouth inpainting [web] | Video-to-video, hosted API [web] |
| Mouth resolution | 512×512, sharper teeth and lips [web] | 256×256, softer on 720p footage [web/est] | Commercial quality [est] |
| Inference hardware | About 18 GB VRAM for v1.6; about 8 GB for v1.5 [web] | 4 GB+ in fp16; real-time on a V100 [web] | None (cloud) |
| On this Mac | Not officially. An unverified community MPS fork exists; likely very slow [web/est] | Not officially. An **MLX port** on Hugging Face claims native Apple Silicon [web]. Untested [?] | Yes, it's an API |
| Practical GPU | Rented RTX 4090 (24 GB) or L40S | Mac (MLX) or any small GPU | n/a |
| Licence | Apache-2.0 repo. Weights licence not confirmed [?] | Code MIT; weights "any purpose, even commercially" [web]. Sub-models (Whisper, VAE, DWPose, S3FD) keep their own licences. | Paid per second. Commercial terms to read before use [?] |
| Singing / fast lyrics | No official claims [?]. Higher guidance sharpens sync but can jitter [web]. | No claims [?]. Known jitter; mouth opening is sensitive to the `bbox_shift` setting [web] | Typically strongest on fast speech [est] |
| Cost per 30 s | About $0.30–1.50 of GPU time, plus setup time [est] | Free locally if the MLX port works | About $2–2.50 [web] |
| Frame rate | 25 fps training; convert 24→25 [est] | 25 fps recommended [web] | Any |

**Recommendation:**

1. **Primary:** LatentSync 1.6 on a rented RTX 4090. It has the best mouth resolution of the open options, an Apache licence, and costs a few cents per minute of GPU time. Prices:
   - RunPod lists $0.34–0.69 per hour [web; its pages disagree].
   - Vast.ai lists from $0.27 per hour [web].
   - Billing is per second, so a test session costs very little.
2. **Benchmark:** run the same 8–10 s clip through Sync `lipsync-2-pro`, about $1 for the clip. This is paid and needs your approval. If Sync is clearly better for fast patois, it is the simplest reliable option for the full 30 s, at about $2.50 per video.
3. **Free side test, optional:** MuseTalk 1.5 MLX on the M4 Pro. It costs nothing, but the 256 px mouth will likely look soft at our framing, and the port is unverified.
4. **InfiniteTalk (Wan 2.1-based):** the open model most often named for singing [est]. It needs a large NVIDIA GPU and its licence needs checking. Worth testing only if LatentSync fails on fast syllables.

**Not recommended:**

- **Kaggle:** quotas and terms for media generation are unclear [?]. Its T4/P100 GPUs (16 GB) are too small for LatentSync 1.6.
- **Hedra, Kling and Creatify:** they are image-to-video, so they would replace our footage.
- **Wav2Lip:** non-commercial licence and low resolution [est].

## 3. Character assets needed

The lip-sync works on video, so the identity has to be right in the Flow clips. That needs only a minimal set of images:

1. **One front-facing close-up portrait (required):** her exact approved face with layered dark hair and bangs. Neutral-to-soft smile, lips slightly parted, even soft light, no hands near her face. This is the identity anchor for every Flow clip.
2. **One half-body start frame (required):** chest-up to waist-up, facing the camera, in the light-blue satin cropped top in the cozy living room. 9:16, with the same light as the portrait. Every Flow clip starts from this frame.
3. **One 3/4 view at about 30° (optional):** only if Flow drifts when she turns her head.

We don't need an expression set or a full-body image. The singing expression comes from the lip-sync and the Flow prompt, and full body is too small a face for good lip-sync.

**Flow base clips** (made by you in Flow; credits from your existing plan):

- **Count:** 4 clips of 8 s for 30 s. Overlap them and cut on beats. Two of them can be tighter close-ups.
- **Framing:** face large in the frame, with the mouth at least about 150 px wide in the 720×1280 source [est]. Close-up and chest-up only.
- **Motion:** head movement, eyebrows, small shoulder sways and hair motion. **Keep the head within about ±30° of facing the camera.** No hands crossing the mouth, no turning away, no fast spins.
- **Mouth in the prompt:** ask for "relaxed mouth, lips softly moving as if humming, no speech". Veo's own invented speech fights the new mouth shapes.
- **Audio:** discard Veo's generated audio.

## 4. Source audio and rights

**Can we extract the soundtrack?** Yes [local]. FFmpeg pulls it out of the MP4 losslessly into a WAV. Quality is capped by the MP4's own audio, so an original download beats a screen recording, and the official audio file beats both.

**Vocal timing:**

- Separate a vocal stem with Demucs (MIT licence). It runs on Apple Silicon (CPU, or MLX/Core ML ports) in minutes for 30 s [web/est].
- The vocal stem **drives the lip-sync**: clean vocals give much better mouth shapes than the full mix.
- The final video uses the **original full mix**, unchanged.
- The lip-sync output is locked to the same timeline as the audio, so sync is preserved by construction. FilmCraft only cuts between clips and never shifts audio against picture.
- Timing reference: a Whisper pass on the vocal stem gives rough word times. These are then corrected against your lyrics, keeping the patois and Creole spellings exactly as you wrote them.
- **Captions are optional.** If we add them, they show your lyric text, never Whisper's guesses.

**Rights and platforms:**

- The song is almost certainly a commercial recording.
- **YouTube:** expect a Content ID claim. Revenue goes to the rights holder, or the video may be muted or blocked in some regions.
- **TikTok and Instagram:** post the visual with the platform's own licensed version of the sound added in-app. That is also the safe route for Shorts if the song is in YouTube's audio library.
- **The reference video's performer:** use only the audio, never their image or likeness. Our character replaces them entirely.
- **Disclosure:** label the result as AI-generated where the platforms require it (YouTube's "altered or synthetic content" setting). A realistic person appearing to sing a real artist's vocal can also draw complaints from the artist. Avoid implying the AI girl is the actual singer.
- **Voice:** no voice cloning or re-singing, as you specified.

## 5. Can the face stay the same for 30 s?

- **Within a clip: yes.** Video-to-video lip-sync repaints only the lower face, so the eyes, hair, face shape and outfit come straight from the Flow clip.
- **Across clips: this is the actual risk.** Veo may shift the face slightly between generations. To limit it:
  - start every clip from the same start frame and identity image;
  - review all four clips side by side before running lip-sync;
  - regenerate any clip that drifts.
- **Lip-sync artifacts to check:**
  - teeth: blur or "piano keys";
  - chin edge seams when the head turns;
  - jitter on fast syllables;
  - LatentSync's guidance setting, which trades sync accuracy for stability.
- These go into QC as a manual close-up review at full resolution, on top of shortkit's technical QC.

## 6. Proof of concept (8–10 s), simplest path

**Inputs from you:**

- the reference MP4;
- the lyrics;
- one approved portrait and one half-body start frame;
- one Flow close-up clip, 8 s, made to the rules above.

**Steps:**

1. **Audio** (local, free): extract the WAV, then choose the strongest 8–10 s, ideally including the fast part. Separate the vocal stem with Demucs; installing it is a small local step that needs your go-ahead. Rough-time the lyrics with Whisper and correct them by hand.
2. **Base clip** (local): convert the Flow clip from 24 to 25 fps and trim it to the segment length. If the segment is longer than 8 s, extend it in Flow or cut two clips together.
3. **Lip-sync** (rented GPU, about $1–3): RunPod or Vast.ai with an RTX 4090 running LatentSync 1.6. Inputs are the base clip and the vocal stem. Run two or three settings: inference steps of 20 or 50, and guidance of 1.5 or 2.0.
4. **Optional benchmark** (paid, about $1, needs your approval): the same inputs through Sync `lipsync-2-pro`.
5. **Finish** (local): a new FilmCraft/shortkit project at 9:16, 1080×1920, 30 fps, with the original full mix, at most a gentle cut, and the house export. Then QC, a contact sheet, and a frame-by-frame mouth review on the fast lyrics.
6. **Decision:** pick the engine. Then the full 30 s run is 4 Flow clips → 4 lip-sync runs → one shortkit spec, and that becomes the reusable recipe for future music Shorts.

**Approvals needed before the proof of concept:**

- installing Demucs locally (free);
- renting a GPU (about $1–3);
- optionally, a paid Sync test (about $1).
