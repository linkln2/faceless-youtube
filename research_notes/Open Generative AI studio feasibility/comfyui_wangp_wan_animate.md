# ComfyUI, Wan Animate and WanGP as backends for dance motion transfer (as of 2026-11-19)

Research date: 2026-11-19. GitHub star counts, push dates and Hugging Face licence fields were read from the GitHub and Hugging Face APIs on that date. Raw files (workflow JSONs, READMEs, LICENSE texts) were fetched and read directly. Reddit could not be searched or fetched from this environment, so community sentiment comes from a Discord-derived community wiki (wanx-troopers), project changelogs and vendor blogs. Vendor blogs are labelled as such. Engineer-day figures in the last section are my estimates, not sourced numbers.

## 1. Wan 2.2 Animate (official ComfyUI tutorial and templates)

### Takeaway
Wan 2.2 Animate (Wan-AI, released 2025-09-19, Apache-2.0) is a pose-skeleton-driven 14B model with two modes: Move (animate the reference character, background from the reference image) and Mix (replace the performer inside the driving video). It works in 77-frame segments and needs pose, face and mask preprocessing through custom nodes. I found no measured 24 GB timing for it, and the community reports quality loss after about three extensions.

### Cited Findings
- **What it does.** "Mix: use the reference image to replace the character in the video. Move: Use the character movement from the input video to animate the character in the reference image (like Wan2.2 Fun Control)". To switch to Move you disconnect `background_video` and `character_mask` from the sampling subgraph. — [docs.comfy.org tutorial](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate)
- **Release and licence.** Upstream announced Wan2.2-Animate-14B on 2025-09-19 and a Diffusers integration on 2025-11-13. — [Wan-Video/Wan2.2 README](https://github.com/Wan-Video/Wan2.2). The HF card licence is `apache-2.0`, base model `Wan-AI/Wan2.2-I2V-A14B`. — [Wan-AI/Wan2.2-Animate-14B](https://huggingface.co/Wan-AI/Wan2.2-Animate-14B). The code repo is Apache-2.0 (GitHub API). — [Wan-Video/Wan2.2](https://github.com/Wan-Video/Wan2.2)
- **Which template the tutorial uses.** The tutorial links `video_wan2_2_14B_animate.json`, not the `template_purz_...` file. Both exist in the repo (HTTP 200 on 2026-11-19). — [tutorial](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate); [purz template](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/template_purz_wan22_animate_auto_character_replace.json)
- **Model files named by the tutorial.** — [tutorial](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate)
  - Diffusion model: `Wan2_2-Animate-14B_fp8_e4m3fn_scaled_KJ.safetensors` or `wan2.2_animate_14B_bf16.safetensors`.
  - CLIP vision: `clip_vision_h.safetensors`.
  - LoRA: `lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors` (4-step acceleration).
  - VAE: `wan_2.1_vae.safetensors`.
  - Text encoder: `umt5_xxl_fp8_e4m3fn_scaled.safetensors`.
- **Relighting LoRA.** Both official templates also load `WanAnimate_relight_lora_fp16.safetensors` from `Kijai/WanVideo_comfy/LoRAs/Wan22_relight`. The tutorial's model list does not mention it. — [video_wan2_2_14B_animate.json](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan2_2_14B_animate.json)
- **File sizes (HF API, bytes / 1e9).**
  - Kijai fp8 scaled: 18.4 GB; "v2" fp8: 17.32 GB. — [Kijai/WanVideo_comfy_fp8_scaled/Wan22Animate](https://huggingface.co/Kijai/WanVideo_comfy_fp8_scaled/tree/main/Wan22Animate)
  - bf16: 34.55 GB; `wan2.2_animate_14B_int8_convrot.safetensors`: 18.41 GB. — [Comfy-Org repackaged](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/tree/main/split_files/diffusion_models)
  - Shared files as mirrored in the Animate 2 repo: `umt5_xxl_fp8_e4m3fn_scaled` 6.74 GB, `clip_vision_h` 1.26 GB, VAE 0.25 GB, lightx2v LoRA 0.74 GB. — [Comfy-Org/Wan-Animate-2 tree](https://huggingface.co/Comfy-Org/Wan-Animate-2/tree/main)
- **Custom nodes for the tutorial template.** The tutorial lists ComfyUI-KJNodes and comfyui_controlnet_aux (DWPose Estimator). The template's own note adds ComfyUI-segment-anything-2. It uses DWPose (`yolox_l.onnx`, `dw-ll_ucoco_384_bs5.torchscript.pt`), SAM2 (`sam2_hiera_base_plus`) and a manual KJNodes Points Editor to pick the subject. — [tutorial](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate); [template JSON](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan2_2_14B_animate.json)
- **The purz "auto character replace" template (46 nodes, 2 subgraphs).** It replaces manual point picking with `PoseAndFaceDetection`, `DrawViTPose` and `OnnxDetectionModelLoader` from ComfyUI-WanAnimatePreprocess (`vitpose-l-wholebody.onnx`, `yolov10m.onnx`), plus `sam2.1_hiera_base_plus`, KJNodes mask nodes and VideoHelperSuite `VHS_LoadVideo`. Its note says: stay around 720p (720x720 or 832x480), "1080p may error depending on VRAM", recommended 77 to 150 frames, inputs are centre-cropped, and it "works best when the reference image is a person". — [purz template JSON](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/template_purz_wan22_animate_auto_character_replace.json)
- **Sampler settings in both templates.** `WanAnimateToVideo` length 77, `continue_motion_max_frames` 5; KSampler 6 steps, cfg 1, euler/simple; `ModelSamplingSD3` shift 8; lightx2v LoRA at 1.0. Width and height must be multiples of 16; the tutorial template defaults to 640x640 "in case you don't have enough VRAM". — [template JSON](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan2_2_14B_animate.json); [tutorial](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate)
- **Longer clips.** "Each Video Extend will extend another 77 frames (around 4.8125 seconds)". To go longer you copy the Video Extend subgraph and wire `batch_images` and `video_frame_offset` from one to the next. — [tutorial](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate)
- **Upstream preprocessing.** The reference pipeline uses YOLOv10m detection, ViTPose-H whole-body, SAM2 (hiera large) and optionally FLUX.1-Kontext-dev for "enhanced pose retargeting". Animation mode outputs `src_face.mp4` and `src_pose.mp4`; replacement mode adds `src_bg.mp4` and `src_mask.mp4`. — [UserGuider.md](https://github.com/Wan-Video/Wan2.2/blob/main/wan/modules/animate/preprocess/UserGuider.md)
- **Upstream-documented limits.** — [UserGuider.md](https://github.com/Wan-Video/Wan2.2/blob/main/wan/modules/animate/preprocess/UserGuider.md)
  - Animation mode: pose retargeting "highly recommended" when body proportions differ; the simplified retargeting is "NOT guaranteed to be perfect".
  - Replacement mode: retargeting is off by default; "if there is a significant mismatch in body proportions ... artifacts or deformations may appear".
  - Mask extraction is "designed for single-person videos ONLY".
- **Community-reported limits (Discord-derived wiki, entries dated 2025-12 to 2026-06).** — [wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)
  - Internal looping "won't shift so much ... but from 3 extensions it will begin to degrade considerably".
  - Context windows "won't degrade over time, but has the same problem as always, shift of scene/background and even character".
  - "WanAnimate degrades over time."
  - The mask "has to be blocky".
  - Setting the CLIP-vision tiles to 2 improves likeness, because CLIP vision is capped at 256x256.
  - For non-human characters, put "human" in the negative prompt.
  - An "EverAnimate" LoRA (2026-05) targets consistency.
- **Vendor-blog limits (Floyo, no measurements).** For the Wan Animate family: hands are a "known weak point", identity "drifts on long sequences", the background can wander. The page states its ratings are "capability reads from the workflow architecture and shipped defaults, not scores from a matched render test". — [floyo.ai](https://floyo.ai/blog/wan-animate-vs-wan2-1-scail-2-vs-minimax-h3-motion-transfer)
- **VRAM reference points.** The upstream README says single-GPU 14B commands "can run on a GPU with at least 80GB VRAM" without offload; consumer use relies on fp8/int8 quantisation and offloading. — [Wan2.2 README](https://github.com/Wan-Video/Wan2.2). A search-result summary of a third-party guide gave "16GB VRAM (FP8)" as the requirement for Wan 2.2 Animate; I did not open the page. — [apatero.com](https://www.apatero.com/blog/wan-2-2-animate-character-animation-revolution-comfyui-2025)

### Inferences
- An 18 GB fp8 transformer plus a 6.7 GB text encoder cannot sit fully in 24 GB together, so a 3090/4090 depends on ComfyUI offloading the text encoder and partly offloading the model. It should run at 480p to 720p for 77 frames, but this is not a "fits comfortably" case.
- With the lightx2v LoRA at 6 steps and cfg 1, per-segment sampling should take low single-digit minutes on a 4090. The nearest measured analogue I found is One-to-All (another Wan 14B pose model): "~15 mins on 4090 at 576x1024; with lightx2v 2 mins" ([wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)). Treat this as an analogue, not a benchmark.
- A 15 to 30 second dance clip at 16 fps is 240 to 480 frames, which means 3 to 6 extension segments. That is exactly the range where the community reports visible degradation.
- The face-crop conditioning (a 512x512 face video in the workflows) drives expression from the performer's face. Identity comes from one reference image plus CLIP vision, which explains the reported likeness drift and the "tiles=2" workaround.

### Gaps
- No measured generation time or peak VRAM for Wan 2.2 Animate on an RTX 3090/4090 was found in any source I could open.
- GGUF variants of Wan 2.2 Animate were not verified. They are likely to exist in community repos, but I did not confirm file names or sizes.
- Maximum practical resolution on 24 GB is only indirectly documented (the purz note: "1080p may error depending on VRAM").

## 2. "Wan Animate 2" (docs page and `video_wan_animate2.json`)

### Takeaway
It exists and is real. Wan-Animate-2 is a new end-to-end 14B character-animation model released by Alibaba's Wan team on 2026-08-07 under Apache-2.0, with native ComfyUI nodes that need no custom node packs. It takes the raw driving video with no pose extraction, generates the background and camera from the text prompt, and is documented only for animation; replacement stays with Wan 2.2 Animate or SCAIL-2.

### Cited Findings
- **The page and template exist.** The docs page is titled "Wan Animate 2: Motion Transfer": "an end-to-end character animation framework from the Wan team that directly consumes driving videos in a redesigned Diffusion Transformer ... no pose extraction or skeleton preprocessing is needed". The template `video_wan_animate2.json` returns HTTP 200. — [docs.comfy.org](https://docs.comfy.org/tutorials/video/wan/wan-animate-2); [template](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan_animate2.json)
- **Who and when.** Release notes: "August 07, 2026: We release the Wan-Animate-2 inference scripts / Base model weights / Distillation model weights". Paper arXiv 2608.06009. The repo is Apache-2.0 and was created 2026-07-13. — [Wan-Video/Wan-Animate-2](https://github.com/Wan-Video/Wan-Animate-2)
- **Weights and licence.** `Wan-AI/Wan2.2-Animate-2-14B` (HF card licence `apache-2.0`, created 2026-07-14) and `Wan-AI/Wan2.2-Animate-2-14B-Distilled-Diffusers` (apache-2.0). — [HF](https://huggingface.co/Wan-AI/Wan2.2-Animate-2-14B). The ComfyUI repack `Comfy-Org/Wan-Animate-2` is apache-2.0 and names that repo as the original. — [HF](https://huggingface.co/Comfy-Org/Wan-Animate-2)
- **Upstream integration status.** The README todo list shows Diffusers, DiffSynth-Studio and ComfyUI integration all checked. Diffusers support is via PR #14412 (`WanAnimate2Pipeline`). — [README](https://github.com/Wan-Video/Wan-Animate-2)
- **ComfyUI support.** Announced 2026-08-08 on the Comfy blog. `WanAnimate2Cache` is "an optional node that caches the pose branch to cut generation time roughly in half" at the cost of system memory. — [blog.comfy.org](https://blog.comfy.org/p/wan-animate-2-is-now-available-in). Kijai on 2026-08-07: "I already implemented it into ComfyUI core natively." — [issue #2047](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/2047)
- **Differences from Wan 2.2 Animate.** — [template JSON note](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan_animate2.json)
  - "No pose/keypoint extraction — unlike v1 (Wan 2.2 Animate), the raw driving video frames are used directly."
  - "Text-controlled background and camera — the output background is generated from the prompt, fully decoupled from both the reference image and the driving video."
  - A third-party news page adds multi-character animation and a "Lite" real-time variant. — [comfyui-wiki.com, 2026-08-07](https://comfyui-wiki.com/en/news/2026-08-07-wan-animate-2)
- **Modes.** The docs and template describe only animation (reference image + driving video -> the character performing the motion on a prompt-generated background). No replacement mode is documented. WanGP's model guide says "The original Animate remains available". — [docs](https://docs.comfy.org/tutorials/video/wan/wan-animate-2); [WanGP MODELS.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/MODELS.md)
- **Files and sizes (HF API, bytes / 1e9).** `wan_animate_2_int8_convrot.safetensors` 16.65 GB (the template default; its note says 15.51 GB, i.e. GiB); `wan_animate_2_bf16` 32.79 GB; `wan_animate_2_distill_int8_convrot` 16.65 GB; `wan_animate_2_distill_bf16` 32.79 GB. It reuses the same lightx2v I2V LoRA, UMT5-XXL, CLIP vision H and Wan 2.1 VAE. — [Comfy-Org/Wan-Animate-2](https://huggingface.co/Comfy-Org/Wan-Animate-2/tree/main)
- **Template internals (69 nodes including 2 subgraphs).** — [template JSON](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan_animate2.json)
  - Nodes: `WanAnimate2ToVideo` (832x480, length 81), `WanAnimate2Cache` (gpu/int8), `ContextWindowsManual`, `StartLoop`/`EndLoop`.
  - Sampling: `SamplerCustom` cfg 1 with `lcm`, `BasicScheduler` simple at 6 steps, shift 5, lightx2v LoRA at 1.0.
  - All node types appear to be ComfyUI core; the docs list no custom nodes.
  - Two prompts: `text_1` for appearance plus background ("describe the LOOKS only, no motion words") and `text_2` for the motion.
- **Clip length.** One loop iteration generates 81 frames ("about 3.4 seconds at 24 fps"); `fragment_length` must be `4n+1`. The subgraph loops until the whole driving video is covered and trims to the exact frame count. Each continuation reuses 1 frame, so each extra segment adds `fragment_length - 1` frames. "Looping uses the core loop nodes, so the workflow needs ComfyUI 0.36.0 or newer." — [docs](https://docs.comfy.org/tutorials/video/wan/wan-animate-2). ComfyUI's current release is v0.46.0 (2026-11-18). — [ComfyUI releases](https://github.com/comfyanonymous/ComfyUI/releases)
- **Usage tips in the template.** "Framing mismatch (close-up vs full-body) is the #1 cause of bad results". Frames are taken 1:1 from the video with no fps resampling. "Set WanAnimate2Cache device to cpu to avoid VRAM spikes". — [template JSON](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan_animate2.json)
- **Cache RAM cost.** The cache node trades "~12.5 GB system RAM at 480x832/81 frames" for roughly half the generation time. Base uses 40 steps; distilled "runs 10 steps with no classifier-free guidance (Euler scheduler)". — [comfyui-wiki.com](https://comfyui-wiki.com/en/news/2026-08-07-wan-animate-2); [README](https://github.com/Wan-Video/Wan-Animate-2)
- **Reference hardware upstream.** "The default settings in this repository are tuned for 8x A800 GPUs and support 720P video generation. We have also tested 480P generation on 2x A800 GPUs." — [README](https://github.com/Wan-Video/Wan-Animate-2)
- **Captioning step upstream.** The README recommends captioning the reference image with an LLM (the example names Qwen3.7-Plus) into a fixed "character appearance / background" format before generation. — [README](https://github.com/Wan-Video/Wan-Animate-2)

### Inferences
- For "driving dance video + one AI character image -> the character dancing", Wan Animate 2 matches the task most directly. It needs zero preprocessing models and zero custom nodes in ComfyUI, which removes most of the supply-chain and licence surface of the Wan 2.2 Animate pipeline (YOLO, ViTPose, SAM2, KJNodes).
- The background is always regenerated from text. If the product needs the character inserted into the original dance video's scene, Animate 2 is the wrong tool; use Wan 2.2 Animate Mix or SCAIL-2 replacement.
- The upstream multi-A800 defaults mean local 24 GB use depends entirely on ComfyUI/WanGP quantisation (int8 convrot) and offloading. Expect 480p-class output (832x480) as the practical default.

### Gaps
- No published VRAM minimum and no measured 3090/4090 timings for Wan Animate 2 in ComfyUI. The one hands-on review that surfaced in search (nemovideo.com, RTX 4090, 480x832, 81 frames) returned HTTP 403 when fetched.
- Whether the "Lite" real-time variant's weights are public was not verified. The ComfyUI repack lists only base and distilled files.
- I did not read the arXiv paper. Claims about identity preservation are the authors' own.

## 3. Kijai's ComfyUI-WanVideoWrapper

### Takeaway
The wrapper (Apache-2.0, 6,819 stars) is Kijai's self-described "personal sandbox" for models not yet in ComfyUI core. It carries the older pose-driven motion models (WanAnimate, SCAIL-1, SteadyDancer, One-to-All, MoCha, UniAnimate, VACE, Fun) plus block swap and context windows. Development has largely moved to native ComfyUI: Wan Animate 2 and SCAIL-2 are native-only, and the visible commit history jumps from 2026-05-24 to 2026-11-13.

### Cited Findings
- **Author's own position.** "Why should I use custom nodes when WanVideo works natively? Short answer: Unless it's a model/feature not available yet on native, you shouldn't." Also: "this code is always work in progress and prone to have issues". — [README](https://github.com/kijai/ComfyUI-WanVideoWrapper)
- **Extra models listed.** SkyReels, WanVideoFun, ReCamMaster, VACE, Phantom, ATI, Uni3C, MiniMaxRemover, MAGREF, FantasyTalking, FantasyPortrait, MultiTalk, EchoShot, Stand-In, HuMo, WanAnimate, Lynx, MoCha, UniLumos, BindWeave, TimeToMove, SteadyDancer, One-to-All-Animation, SCAIL (zai-org/SCAIL, i.e. SCAIL-1), LongCat-Video. — [README](https://github.com/kijai/ComfyUI-WanVideoWrapper)
- **Memory features.** Block swap ("~16GB used with 20/40 blocks offloaded" for 512x512x81 on the first test), unmerged LoRA weights that follow block swap, GGUF loading in the main loader, torch.compile. Context windows: "1025 frames using window size of 81 frames, with 16 overlap. With the 1.3B T2V model this used under 5GB VRAM and took 10 minutes to gen on a 5090". — [README](https://github.com/kijai/ComfyUI-WanVideoWrapper)
- **WanAnimate in the wrapper.** Two long-clip methods: internal looping (`frame_window_size` 77) or context windows. Face video can simply be disconnected; MoCha is "only supported in wrapper, not supported in native ComfyUI". — [wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)
- **Maintenance status (GitHub API, 2026-11-19).** Last push 2026-11-13 ("version 1.4.8"); the previous commits in the latest five are dated 2026-05-24; 1,290 open issues; not archived; licence Apache-2.0. The README says new accounts are blocked from posting issues. — [repo](https://github.com/kijai/ComfyUI-WanVideoWrapper)
- **Not supported in the wrapper.**
  - Wan Animate 2: issue closed with "I already implemented it into ComfyUI core natively". — [#2047](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/2047)
  - SCAIL-2: the support requests point to native PR 14373; "Add SCAIL-Pose2 / SCAIL-2 workflow support" is still open. — [#2031](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/2031); [#2035](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/2035)
- **Related packs (GitHub API).** ComfyUI-WanAnimatePreprocess: Apache-2.0, last push 2026-05-27. ComfyUI-KJNodes: GPL-3.0, pushed 2026-11-18. ComfyUI-segment-anything-2: Apache-2.0, last push 2025-09-28. — [WanAnimatePreprocess](https://github.com/kijai/ComfyUI-WanAnimatePreprocess); [KJNodes](https://github.com/kijai/ComfyUI-KJNodes); [segment-anything-2](https://github.com/kijai/ComfyUI-segment-anything-2)

### Inferences
- For a new build in November 2026, the wrapper is optional. The two leading motion-transfer models (Animate 2, SCAIL-2) are native. The wrapper matters only for MoCha, SteadyDancer, One-to-All or SCAIL-1, or for block-swap control on low VRAM.
- A production pipeline built on wrapper nodes carries more maintenance risk than one on core nodes: a single author, a "perpetual WIP" README, a five-month quiet period in 2026 and a large issue backlog.

### Gaps
- I did not enumerate the wrapper's node list or example workflows directly; this section relies on the README and the community wiki.
- I did not verify whether the wrapper's UniAnimate and MTV-Crafter support still works on current ComfyUI. Neither is in the README's model list.

## 4. Alternatives for dance motion transfer and which is best in late 2026

### Takeaway
The two open frontrunners are Wan Animate 2 (Apache-2.0, raw-video-driven, single-character animation) and SCAIL-2 (Zhipu/zai-org, Wan 2.1-based, animation and replacement, up to multi-character, mask-driven). There is no controlled benchmark between them. Newer Wan flagships (2.5, 2.6, 2.7, 3.0) are reported as API-only, and MiniMax H3-derived tools exist under a restrictive licence.

### Cited Findings
- **SCAIL-2 timeline.** Model and inference code open-sourced 2026-06-09; ComfyUI native integration the same day (PR 14373); multi-reference 2026-06-13/17; relighting LoRA for replacement 2026-07-15; training code 2026-08-06. — [zai-org/SCAIL-2 README](https://github.com/zai-org/SCAIL-2)
- **SCAIL-2 design and inputs.** It bypasses skeleton intermediates and was trained on 60K motion pairs synthesised with SCAIL-Preview, Wan-Animate and MoCha. "The mask is a critical input to SCAIL-2 even in Animation Mode ... Without a correct mask Animation mode collapse into Replacement-Mode behavior in certain inputs". "End-to-end driven supports both 512p and 704p. Pose-driven performs better under 704p. H and W should be both divisible by 32". — [README](https://github.com/zai-org/SCAIL-2)
- **SCAIL-2 preprocessing.** The SCAIL-Pose submodule: end-to-end mode builds mask videos from SAM3 masks; pose-driven mode runs NLF + DWPose. — [README](https://github.com/zai-org/SCAIL-2)
- **SCAIL-2 licence conflict.** The HF model card says `mit`; the GitHub repo says Apache-2.0. Both are permissive. — [HF zai-org/SCAIL-2](https://huggingface.co/zai-org/SCAIL-2); [GitHub](https://github.com/zai-org/SCAIL-2)
- **Community notes on SCAIL-2 (June 2026).** — [wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)
  - "scail-2 is already really good at consistency".
  - "id persistence is much better if you paint over faces in your driving video".
  - It "follows best at the exact dimensions it was trained on ... So I religiously use 512x864 or 704x1280".
  - It was trained to take 5 clean history frames for extension.
  - The DPO LoRA "can improve things like hands and faces".
  - Versus Bernini: "it's S L O W ... easily 3-5 time slower than normal gen of same length"; the background needs to be static in animate mode.
- **Developer opinion (WanGP changelog).**
  - v12.2x, 2026: SCAIL-2 is "the sequel to one of the best video Character Animators, and a very good alternative to Wan 2.2 Animate ... Animate up to 5 people ... supports Sliding Windows for non-stop dancing".
  - v12.45, 2026-08-09: "Animate is back — and it wants to reclaim the crown Scail 2 snatched away". — [CHANGELOG.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CHANGELOG.md)
- **Vendor comparisons (no measurements).**
  - Floyo: Wan Animate 2 has the lightest load and is the fastest route to a usable take, with weak hands and drift on long sequences. Wan 2.1 + SCAIL-2 is rated best for identity and background integrity with "good" hands, but it is the heaviest stack. MiniMax H3 is best for hands, gives 15-second single-pass clips with audio, and is the slowest. — [floyo.ai](https://floyo.ai/blog/wan-animate-vs-wan2-1-scail-2-vs-minimax-h3-motion-transfer)
  - Seedance blog (2026-08-20): Wan Animate 2 is "especially practical for solo dance" and "a better fit for a single hero character"; SCAIL-2 "has the clearest practical advantage when a shot contains several characters". "There is no official apples-to-apples benchmark proving a universal winner." — [seedance.tv](https://www.seedance.tv/blog/wan-animate-2-vs-scail-2)
- **Older Wan-based pose models.**
  - SteadyDancer-14B: apache-2.0, base Wan2.1-I2V-14B-480P, 2025-11. — [HF](https://huggingface.co/MCG-NJU/SteadyDancer-14B). WanGP changelog: "a very nice alternative to Wan Animate ... will work best with Videos where the action happens center stage (hint: dancing)". — [CHANGELOG.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CHANGELOG.md)
  - UniAnimate-DiT: mit, 2025-04. — [HF](https://huggingface.co/ZheWang123/UniAnimate-DiT)
  - One-to-All: T2V-based with a pose controlnet; 613-frame generations "still burn". — [wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)
  - MoCha: replacement only; needs a mask on the first frame only; identity "not as strongly as VACE 2.1 / Wan Animate but the lighting is super impressive". — [wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)
  - SCAIL-1: handles two characters; the pose input must be exactly half resolution or output goes dark. — [wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)
- **Generic control routes.** Wan2.1-VACE-14B (apache-2.0) and Wan2.2-Fun-A14B-Control (apache-2.0) accept pose video as a control signal. — [HF VACE](https://huggingface.co/Wan-AI/Wan2.1-VACE-14B); [HF Fun Control](https://huggingface.co/alibaba-pai/Wan2.2-Fun-A14B-Control). A community hybrid recipe: WanAnimate internal looping -> depth map -> VACE with context windows "achieved no visible burning". — [wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)
- **MimicMotion.** HF card licence `other`, last modified 2025-07; it is the older SVD-era generation. — [HF](https://huggingface.co/tencent/MimicMotion)
- **Newer Wan versions.** "Wan 2.5, 2.6 and 2.7 have no public weights"; Wan 2.2 (2025-07-28, Apache-2.0) is the last open flagship and Wan 3.0 is API-only, per aggregator and vendor pages. Some low-quality pages claim Wan 2.7 is Apache-2.0 and are contradicted by the others. These are search-result summaries; I found no primary Alibaba statement. — [howaiworks.ai](https://howaiworks.ai/alibaba-wan-open-weights-stopped-at-2-2/); [runpod.io](https://www.runpod.io/articles/guides/wan-2-7-runpod); [atlascloud.ai](https://www.atlascloud.ai/blog/tips/is-wan-3.0-open-source)
- **MiniMax H3 route.** WanGP ships "Viggle Animate" ("a H3 based model similar to Wan Animate but 3 steps only"; needs the control video plus one edited frame) and "Viggle Remake" (recasts several people, keeps motion, camera and soundtrack; "works best at 720p"). — [CHANGELOG.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CHANGELOG.md); [README](https://github.com/deepbeepmeep/Wan2GP). The H3 licence is described as a community licence with a revenue threshold (about $20M) and a territory clause excluding the US, EU, UK and South Korea. These are search-result summaries of secondary coverage; I did not read the licence text. — [deeplearning.ai The Batch](https://www.deeplearning.ai/the-batch/minimaxs-state-of-the-art-video-model-is-only-minimally-open); [rits.shanghai.nyu.edu](https://rits.shanghai.nyu.edu/ai/minimax-ships-h3-weights-with-the-us-and-eu-excluded/)

### Inferences
- For solo full-body dance with one consistent AI character and no need to keep the original scene, Wan Animate 2 is the best-evidenced first choice: Apache-2.0, no preprocessing, built-in looping for long clips, ComfyUI core nodes, and also available in WanGP. Its known weak spots are hands, drift on long sequences and sensitivity to framing mismatch.
- SCAIL-2 should be the second engine. Choose it for stricter identity and background preservation, for replacement inside the original video, for duos and groups, or for non-human drivers. The cost is mask preprocessing (SAM3) and slower generation.
- Because no controlled benchmark exists, the engineer should run a bake-off on 3 to 5 representative dance clips (fast footwork, hand choreography, spins and occlusion, 20 seconds or longer) before committing. Both models run in the same ComfyUI install and both are in WanGP, so the backend choice does not lock in the model.
- SteadyDancer, UniAnimate-DiT, MimicMotion, One-to-All and plain VACE or Fun-Control pose driving are now fallbacks. The two tools that track models closely (ComfyUI core and WanGP) both put Animate 2 and SCAIL-2 first.

### Gaps
- No Reddit threads could be read; "currently considered best" rests on a Discord-derived wiki, one maintainer's changelog and vendor blogs.
- Animate-X, MTV-Crafter, and LTX-2 or HunyuanVideo pose-control variants were not researched. WanGP lists "H3 ControlNet-Union" and LTX-2 families, but I did not verify any LTX-2 or Hunyuan dance-transfer workflow.
- Licences of One-to-All and MoCha weights were not checked.
- The MiniMax H3 licence text was not read.

## 5. "Wan Animate God Mode V3" workflow (wanx-troopers repost)

### Takeaway
The JSON is accessible (127.5 KB, 105 nodes). It is a HearmemanAI workflow that labels itself "Hideout Exclusive" and is sold as part of a $99 Whop product. It contains no licence or reuse statement, so the repost gives no clear right to reuse or redistribute; treat it as a reference to study, not a base for a product.

### Cited Findings
- **Fetch result.** HTTP 200, 127,544 bytes. Format is ComfyUI UI-format v0.4 (not API format), frontend 1.26.13. 105 nodes, 165 links, 7 groups, no subgraphs. — [JSON](https://wanx-troopers.github.io/workflows/wan/hmm-asd-Wan_Animate_God_Mode_V3.json)
- **Groups.** "Step 1 - Model Loaders", "Step 2 - Global Settings (Load reference image and video & Prompt Writing)", "Sampling", "Video Size and length", "Step 3 - Video Masking", "T2V Pass", "Face Preserve Nodes". — [JSON](https://wanx-troopers.github.io/workflows/wan/hmm-asd-Wan_Animate_God_Mode_V3.json)
- **Authorship and exclusivity notes inside the JSON.** "Workflow made by Hearmeman https://linktr.ee/hearmemanai ... comes pre installed and ready to run with my RunPod template ... https://get.runpod.io/wan-template" and "# Wan Animate V3 (Hideout Exclusive) by HearmemanAI — This workflow is a Hideout exclusive - To learn how to use it, please see the video in the #hideout-files Discord channel". — [JSON](https://wanx-troopers.github.io/workflows/wan/hmm-asd-Wan_Animate_God_Mode_V3.json)
- **No licence text.** A case-insensitive search of the JSON for "license", "licence", "copyright", "redistribut" and "commercial" returns no matches. — [JSON](https://wanx-troopers.github.io/workflows/wan/hmm-asd-Wan_Animate_God_Mode_V3.json)
- **Custom node packs referenced (node `cnr_id`/`aux_id`).** comfyui-videohelpersuite, comfyui-kjnodes, ComfyUI-WanAnimatePreprocess, ComfyUI-segment-anything-2, ComfyUI-WanVideoWrapper (`FaceMaskFromPoseKeypoints`), comfyui_controlnet_aux (`DWPreprocessor`), rgthree-comfy, comfyui-frame-interpolation (`RIFE VFI`). 43 nodes carry no pack id (mostly Get/Set nodes, i.e. KJNodes). `extra.node_versions` also lists ComfyUI_essentials, was-node-suite, ComfyLiterals, ComfyUI-Easy-Use, Impact-Pack and cg-use-everywhere from earlier edits. — [JSON](https://wanx-troopers.github.io/workflows/wan/hmm-asd-Wan_Animate_God_Mode_V3.json)
- **Model files referenced.** — [JSON](https://wanx-troopers.github.io/workflows/wan/hmm-asd-Wan_Animate_God_Mode_V3.json)
  - Diffusion: `wan2.2_animate_14B_bf16.safetensors`, `wan2.2_t2v_low_noise_14B_fp16.safetensors`.
  - LoRAs: `wan2.2_animate_14B_relight_lora_bf16`, `i2v_lightx2v_low_noise_model`, `t2v_lightx2v_low_noise_model`.
  - Encoders/VAE: `umt5_xxl_fp8_e4m3fn_scaled`, `clip_vision_h`, `wan_2.1_vae`.
  - Preprocessors: `sam2.1_hiera_base_plus`, `vitpose_h_wholebody_model.onnx`, `yolov10m.onnx`, `yolox_l.onnx`, `dw-ll_ucoco_384_bs5.torchscript.pt`.
  - Post: `rife49.pth`, `1xSkinContrast-SuperUltraCompact.pth`.
  - Bypassed (mode 4) LoRAs: `BreastsLoRA_ByHearmemanAI_HighNoise-000070`, `Sadie01_LowNoise`, `Sydney01_LowNoise`.
- **Frame, size and sampler settings.** — [JSON](https://wanx-troopers.github.io/workflows/wan/hmm-asd-Wan_Animate_God_Mode_V3.json)
  - `WanAnimateToVideo` 832x480 widget defaults, length 77; Width/Height primitives 720x1280.
  - `VHS_LoadVideo` force_rate 16, frame_load_cap 81; "Video Length In Frames (auto generated)" = 254.
  - Three KSamplers: main 4 steps cfg 1 euler/simple denoise 1.0; a T2V low-noise refine pass 4 steps cfg 2.2 `res_2s` denoise 0.15; a face-preserve pass 4 steps cfg 1 denoise 0.13.
  - Shift 8; RIFE x2 to 32 fps; a 512x512 face crop.
  - Note in the file: "Change the expand value to around 100 if doing a face swap or 200-250 if doing an upper body swap".
  - Sample prompt is a woman in a bikini dancing.
- **Origin of the repost.** The wiki's Wan Animate section (2026.06) says: "Wan_Animate_God_Mode_V3.json wf used by ASD for WanAnimate" (the `hmm-asd-` filename prefix). The wiki is "a completely unofficial and highly opinionated collection" and links CC0 for its own content. — [wanx-troopers Wan Animate page](https://wanx-troopers.github.io/wan-animates.html); [wanx-troopers home](https://wanx-troopers.github.io/)
- **Commercial product.** "Wan Animate / SCAIL 2 God Mode - ComfyUI Workflow", $99, seller HearmemanAI, 108 members: "You get the full Wan Animate God Mode V3 and V4 set plus the new SCAIL 2 pack." No licence, redistribution or commercial-use terms are shown on the page. — [whop.com](https://whop.com/hearmemanai/wan-animate-god-mode/)

### Inferences
- The workflow is paid, community-exclusive content that a third party reposted. The wiki's CC0 notice cannot relicense someone else's workflow. With no licence statement, default copyright applies to whatever is protectable in the graph. Do not ship or redistribute this JSON; study the techniques and rebuild from the MIT-licensed official templates.
- The techniques are reusable ideas on top of stock Wan 2.2 Animate: a low-denoise second pass through the Wan 2.2 T2V low-noise model to restore skin texture, a face-masked third pass for identity, a 1x skin-contrast upscaler model, and RIFE interpolation to 32 fps.
- It targets a large GPU (bf16 34.5 GB Animate model plus fp16 T2V on a RunPod template), not a 24 GB local card as shipped.
- It needs about 8 custom node packs, including GPL-3.0 packs and an AGPL-origin YOLOv10 detector, which is the opposite of the zero-custom-node Animate 2 template.

### Gaps
- I did not locate HearmemanAI's own terms (Discord or Patreon). A search summary said an earlier "V2" was free on Patreon; I did not verify that.
- What V4 or the SCAIL 2 pack changes is unknown (paid content).

## 6. ComfyUI as a programmatic backend

### Takeaway
ComfyUI (GPL-3.0, 147.6k stars, weekly releases, v0.46.0 on 2026-11-18) exposes a simple unauthenticated HTTP + WebSocket job API that a custom service can drive with an API-format workflow JSON. The integration is well trodden. The real risks are exposure (no auth; an active 2026 cryptomining campaign against exposed instances) and custom-node supply chain.

### Cited Findings
- **Routes.** `POST /prompt`, `GET /prompt`, `GET/POST /queue`, `GET/POST /history`, `GET /history/{prompt_id}`, `GET /view`, `POST /upload/image`, `POST /upload/mask`, `POST /interrupt`, `POST /free`, `GET /object_info[/{node_class}]`, `GET /system_stats`, `GET /models[/{folder}]`, `GET /features`, `/ws`. — [docs.comfy.org routes](https://docs.comfy.org/development/comfyui-server/comms_routes). Current `server.py` also has `GET /api/jobs`, `GET /api/jobs/{job_id}`, `POST /api/jobs/{job_id}/cancel` and `POST /api/jobs/cancel`. — [server.py](https://github.com/Comfy-Org/ComfyUI/blob/master/server.py)
- **Submit contract (`POST /prompt`).**
  - Request fields: `prompt` (the API-format node graph), optional `client_id`, optional client-supplied `prompt_id` (must be a canonical lowercase UUID), `number`/`front` for queue priority, `extra_data`, `partial_execution_targets`.
  - Success returns `{"prompt_id", "number", "node_errors"}`.
  - Validation failure returns HTTP 400 with `{"error": {type, message, details, extra_info}, "node_errors": {...}}`. — [server.py](https://github.com/Comfy-Org/ComfyUI/blob/master/server.py)
- **Reference client.** Connect `ws://host/ws?clientId=<uuid>`, POST `{"prompt", "client_id", "prompt_id"}`, wait for an `executing` message with `node: null` for that `prompt_id`, then read `GET /history/{prompt_id}` and download each output via `GET /view?filename=&subfolder=&type=`. — [websockets_api_example.py](https://github.com/Comfy-Org/ComfyUI/blob/master/script_examples/websockets_api_example.py)
- **WebSocket events.** `status` (`exec_info.queue_remaining`), `execution_start`, `execution_cached`, `executing` (node id, `None` at the end), `progress` (`node`, `value`, `max`), `executed` (node UI output), `execution_success`, `execution_error`, `execution_interrupted`. — [docs.comfy.org messages](https://docs.comfy.org/development/comfyui-server/comms_messages)
- **Parameterising.** A successful submission is "validated and added to the execution queue". The workflow dict is keyed by node id with `class_type` and `inputs`, so client code edits `inputs` (file names, prompt text, seed, width, height, length) before posting. — [routes doc](https://docs.comfy.org/development/comfyui-server/comms_routes); [example](https://github.com/Comfy-Org/ComfyUI/blob/master/script_examples/websockets_api_example.py)
- **Network defaults.** `--listen` defaults to 127.0.0.1 and `--port` to 8188. Flags exist for TLS (`--tls-keyfile/--tls-certfile`), CORS (`--enable-cors-header`) and `--multi-user` ("per-user storage"). No password or token option appears in `cli_args.py`. — [cli_args.py](https://github.com/Comfy-Org/ComfyUI/blob/master/comfy/cli_args.py); [README](https://github.com/Comfy-Org/ComfyUI)
- **Platform and cadence.** "Supports all operating systems and GPU types (NVIDIA, AMD, Intel, Apple Silicon, Ascend)". Weekly release cycle with a new stable roughly every 2 weeks. "Commits outside of the stable release tags may be very unstable and break many custom nodes." `--offline` disables paid API nodes. — [README](https://github.com/Comfy-Org/ComfyUI)
- **Licence.** ComfyUI core is GPL-3.0; the official `workflow_templates` repo is MIT. — [ComfyUI](https://github.com/Comfy-Org/ComfyUI); [workflow_templates](https://github.com/Comfy-Org/workflow_templates)
- **GPL and a separate network service (FSF FAQ).**
  - "pipes, sockets and command-line arguments are communication mechanisms normally used between two separate programs. So when they are used for communication, the modules normally are separate programs. But if the semantics of the communication are intimate enough, exchanging complex internal data structures, that too could be a basis to consider the two parts as combined".
  - You may distribute GPL software alongside a proprietary system if they "communicate at arms length".
  - "The output of a program is not, in general, covered by the copyright on the code of the program." — [GPL FAQ: MereAggregation](https://www.gnu.org/licenses/gpl-faq.html#MereAggregation); [GPLInProprietarySystem](https://www.gnu.org/licenses/gpl-faq.html#GPLInProprietarySystem); [WhatCaseIsOutputGPL](https://www.gnu.org/licenses/gpl-faq.html#WhatCaseIsOutputGPL)
- **Custom nodes are in-process plugins.** "If the main program dynamically links plug-ins, and they make function calls to each other and share data structures, we believe they form a single combined program." — [GPL FAQ: GPLPlugins](https://www.gnu.org/licenses/gpl-faq.html#GPLPlugins). Pack licences: KJNodes GPL-3.0, VideoHelperSuite GPL-3.0, ComfyUI-Manager GPL-3.0, controlnet_aux Apache-2.0, WanVideoWrapper Apache-2.0, ComfyUI-GGUF Apache-2.0, rgthree MIT, Frame-Interpolation MIT (GitHub API, 2026-11-19). — [KJNodes](https://github.com/kijai/ComfyUI-KJNodes); [VideoHelperSuite](https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite)
- **Wrappers and clients (GitHub API, 2026-11-19).**
  - `Comfy-Org/comfy-cli`: GPL-3.0, 1,056 stars. — [repo](https://github.com/Comfy-Org/comfy-cli)
  - `runpod-workers/worker-comfyui`: AGPL-3.0, 750 stars, last push 2026-09-21. — [repo](https://github.com/runpod-workers/worker-comfyui)
  - `SaladTechnologies/comfyui-api`: MIT, 461 stars; "A simple API server to make ComfyUI easy to scale horizontally". — [repo](https://github.com/SaladTechnologies/comfyui-api)
  - `BennyKok/comfyui-deploy` (ComfyDeploy): AGPL-3.0, 1,539 stars. — [repo](https://github.com/BennyKok/comfyui-deploy)
  - `ViewComfy/ViewComfy`: AGPL-3.0, 677 stars, last push 2026-03-19. — [repo](https://github.com/ViewComfy/ViewComfy)
  - `mcmonkeyprojects/SwarmUI`: MIT, 4,797 stars. — [repo](https://github.com/mcmonkeyprojects/SwarmUI)
- **RunPod worker contract.** Standard `/run`, `/runsync`, `/health` endpoints. Input is `input.workflow` (API-format JSON) plus an optional `input.images[]` (name + base64). Output is `output.images[]` as base64 or S3 URLs, plus `output.errors`. "RunPod endpoints have request size limits (e.g., 10MB for /run, 20MB for /runsync)". Webhooks are supported. — [worker-comfyui README](https://github.com/runpod-workers/worker-comfyui)
- **Exposure incidents.** Censys found "more than 1,000 publicly accessible ComfyUI instances reachable without authentication" being conscripted into a cryptomining and proxy botnet (campaign found March 2026, reported 2026-04-07). Entry was via custom nodes that "expose endpoints capable of executing shell commands or arbitrary Python code without authentication", or via ComfyUI-Manager CVE-2025-67303 (before v3.38) to install a malicious node. Mitigations: Manager v3.38 or later and core v0.3.76 or later, a reverse proxy with TLS and credentials, auditing nodes, and restricting node installation to an admin. — [Cloud Security Alliance, 2026-04-08](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-workload-exposure-cryptomining-20260408/)
- **Supply-chain incidents.**
  - Early 2025: compromise of the `ultralytics` library and vulnerabilities in the ComfyUI_LLMVISION node. — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-workload-exposure-cryptomining-20260408/)
  - Comfy Registry: the packs `lonemilk-upscalernew-4k` and `upscaler-4k` were published Oct 17 to 19, flagged by "an internal security scanner", confirmed by a maintainer and banned Oct 21; 790 downloads. The post-mortem is dated 2026-01-11 and its internal year references are inconsistent (2024 vs 2025). — [blog.comfy.org](https://blog.comfy.org/p/upscaler-4k-malicious-node-pack-post)
  - CSA links the lonemilk packages to Akira Stealer. — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-workload-exposure-cryptomining-20260408/)

### Inferences
- A proprietary or MIT frontend or job service that talks to an unmodified ComfyUI over HTTP/WebSocket, sending workflow JSON and file names and receiving files and progress events, fits the FSF's "separate programs ... at arms length" pattern. GPL-3.0 has no network-use clause, so running ComfyUI as an internal service creates no obligation for the calling code. Obligations arise only if you distribute ComfyUI or modified or custom nodes (then that code is GPL), or if your code is loaded into ComfyUI's process as a custom node. Generated videos are not covered by the GPL. This is my reading, not legal advice.
- Avoid embedding AGPL wrappers (RunPod worker-comfyui, ComfyDeploy, ViewComfy) inside a proprietary service. Using them as separate deployed services is the same arms-length pattern, but AGPL's network clause applies if you modify them and expose them to users. `SaladTechnologies/comfyui-api` (MIT) and SwarmUI (MIT) are the permissive options.
- Run ComfyUI on localhost or a private network only, behind your own service, which should be the sole client. Add a reverse proxy with auth if the GPU box is remote (RunPod/Vast). Do not enable ComfyUI-Manager in production. Bake a pinned image (ComfyUI tag plus exact custom-node commits). Prefer workflows built from core nodes. Wan Animate 2 needs none, which makes it the lowest-risk motion-transfer workflow.
- The stock RunPod worker's `images[]` base64 input and 10 to 20 MB request limits do not suit driving videos. A studio would pass URLs and download inside a custom handler or node, or run a persistent pod and use `/upload/image` plus `/view` directly.
- Queueing is single-process FIFO with a priority number: one job at a time per ComfyUI instance. Scale out is one instance per GPU with your own dispatcher. Batch is N `POST /prompt` calls.
- Errors come in two layers that the adapter must map: synchronous HTTP 400 `node_errors` (missing model file, bad input type, missing node class) and asynchronous `execution_error` WebSocket events (OOM, runtime exceptions), plus a "WebSocket dropped" case that needs a `GET /history/{id}` or `GET /api/jobs/{id}` reconciliation path.

### Gaps
- I did not verify in docs that `POST /upload/image` accepts video files for the core `LoadVideo` node (this is common practice, but check it), nor the payload of `execution_error`, `progress_state` or binary preview frames, which the docs page omits.
- The stock RunPod worker's handling of video outputs (the README describes `output.images`) was not verified.
- Comfy Cloud's hosted API, its pricing, and whether it carries the Wan Animate 2 template for API use were not researched beyond the docs' "Run on Comfy Cloud" link.
- Current Comfy Registry scanning policy beyond "an internal security scanner" is undocumented in the sources I read.

## 7. WanGP (Wan2GP) capabilities, programmatic interfaces and code licence

### Takeaway
WanGP (v20.00, 2026-11-12; 12,022 stars; repo now `deepbeepmeep/WanGP`) is a single-maintainer Gradio "super app" with aggressive low-VRAM management. It ships Wan 2.2 Animate, Wan Animate 2 (plus distilled), SCAIL-2, SteadyDancer, VACE and H3-based Viggle tools with built-in preprocessing, and it exposes three official programmatic surfaces: headless CLI queue processing, an in-process Python API and a built-in MCP server. Its code is under a custom source-available "WanGP Community License 2.0" that allows internal and studio use and selling outputs, but forbids offering WanGP to third parties as a paid, ad-supported, hosted, API or SaaS service without a commercial licence.

### Cited Findings
- **Version and status.** "12th of November 2026: WanGP v20.00". — [README](https://github.com/deepbeepmeep/Wan2GP). GitHub API: `full_name` is `deepbeepmeep/WanGP` (the Wan2GP URL redirects), 12,022 stars, 1,905 forks, 1,398 open issues, last push 2026-11-17, licence "Other/NOASSERTION". — [repo](https://github.com/deepbeepmeep/Wan2GP)
- **Model families.** — [README](https://github.com/deepbeepmeep/Wan2GP)
  - Video: Wan 2.1/2.2 and derived models, MiniMax H3, LTX-2/2.3/2.5, Hunyuan Video 1/1.5, LongCat, Kandinsky, LTXV, MagiHuman.
  - Image: Fibo 2.0, Flux 3 Klein and Flux 1/2, MOSS Image/Edit, Krea 2, Qwen Image, Z-Image, SenseNova, Ideogram 4, HiDream.
  - Also audio/TTS, 3D and interactive world models.
- **Motion transfer and character models.** The recommended set for "Character animation and replacement" is SCAIL-2, Wan 2.2 Animate 2, Viggle Animate and Viggle Remake. "Wan 2.2 Animate 2 and its Distilled variant: transfer body motion, expressions and camera movement from a driving video to a reference character. The original Animate remains available." SCAIL-2: "Animate mode can direct multiple characters; replacement mode changes a person in an existing video ... Sliding windows support longer performances." Also VACE, Lynx, MultiTalk, InfiniteTalk, LongCat Avatar. — [MODELS.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/MODELS.md). The `defaults/` directory holds 309 model definitions including `animate.json`, `animate2.json`, `animate2_distilled.json`, `scail.json`, `scail2_14B.json`, `steadydancer.json`, `vace_14B*.json` and `viggle_*.json`. — [defaults/](https://github.com/deepbeepmeep/Wan2GP/tree/main/defaults)
- **Wan 2.2 Animate in WanGP.** Replace or Animate modes. "you will need first to stop by the Mat Anyone embedded tool, to extract the Video Mask". From v8.74 there is a relighting option when replacing and a no-mask animate mode; from v8.76 an alternative masking option fixes the "mask halo effect". It keeps the original soundtrack by default. — [CHANGELOG.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CHANGELOG.md)
- **Wan Animate 2 in WanGP.** Added in v12.45 (2026-08-09); "Wan2.2 Animate 2 Cache: up to 50% faster thanks to VRAM or RAM cache" (v12.53, 2026-08-16); quantized KV cache later, working "even with memory profiles 4 and 5". — [CHANGELOG.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CHANGELOG.md); [README](https://github.com/deepbeepmeep/Wan2GP). Default settings: 65 frames, 40 steps, dpm++, flow shift 5, guidance 3.0, fps taken from the control video; int8 convrot and bf16 checkpoints hosted at `DeepBeepMeep/Wan2.2`. — [defaults/animate2.json](https://github.com/deepbeepmeep/Wan2GP/blob/main/defaults/animate2.json)
- **Built-in preprocessing.** Pose, depth and flow extractors, a mask editor, a background remover (U2-Net, BiRefNet, Bria RMBG-2.0), Matanyone video masks, sliding windows ("Infinite Sliding Windows" in v20) and postprocessing (RIFE, FlashVSR, SeedVR, film grain). The docs flag that Bria RMBG-2.0 "weights permit non-commercial use; commercial use requires a separate agreement with Bria". — [README](https://github.com/deepbeepmeep/Wan2GP); [PROCESSING.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/PROCESSING.md)
- **VRAM claims.** "run select models with as little as 4 GB of VRAM"; supports "GTX 10XX, RTX 20XX, and newer cards"; v20 claims "15 seconds of H3 video at 1080p with only 8 GB of VRAM". — [README](https://github.com/deepbeepmeep/Wan2GP). Memory profiles 0 to 5; profile 4 is recommended ("runs models larger than your VRAM"); `--max-vram GB` emulates a smaller card. — [CLI.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CLI.md)
- **OS and GPU.** The manual install guide covers "Windows & Linux": NVIDIA GTX 10xx with PyTorch 2.7.1/CUDA 12.6, RTX 20xx to 50xx with Python 3.11/PyTorch 2.10/CUDA 13. — [INSTALLATION.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/INSTALLATION.md). AMD Radeon RDNA 2/3/3.5/4 via ROCm (TheRock wheels); some kernels are experimental. — [AMD-INSTALLATION.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/AMD-INSTALLATION.md). The README mentions one-click scripts for "Windows (.bat) and Linux/macOS (.sh)", but I found no Apple Silicon/MPS instructions in README, INSTALLATION.md or CLI.md. A `Dockerfile` and `run-docker-cuda-deb.sh` are in the repo root. — [README](https://github.com/deepbeepmeep/Wan2GP)
- **Headless CLI.** `python wgp.py --process my_queue.zip|my_settings.json [--dry-run] [--output-dir DIR]` processes a queue saved from the UI. Exit codes: 0 success, 1 error, 130 interrupted. — [CLI.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CLI.md)
- **Python API (`shared/api.py`).** "a lightweight in-process wrapper over WanGP's existing generation path". — [API.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/API.md)
  - `init(root=..., cli_args=[...])` returns a `WanGPSession`.
  - `submit_task(settings)`, `submit_manifest([...])`; `job.events.iter()` yields `progress`, `preview` and `stream` events.
  - `job.result()` returns `GenerationResult` (`success`, `generated_files`, `errors`); `job.cancel()`.
  - `list_model_defs()`, `get_default_settings(model_type)`, `get_model_schema(model_type)`.
  - Settings are the same dict the UI's "Export Settings" button produces. It keeps the last model loaded across requests.
  - "Any product that integrates WanGP should clearly disclose that it uses WanGP in both its user interface and its documentation."
- **MCP is built into WanGP itself.** README: "MCP Interface: external agents can access to all WanGP features and their activity is visible in the Web interface". — [README](https://github.com/deepbeepmeep/Wan2GP)
  - Launch: `--mcp` (headless, stdio by default), `--mcp-webui` (shares the queue with the web UI), `--mcp-transport stdio|sse|streamable-http`, `--mcp-port` (default 8000; address `http://127.0.0.1:8000/mcp`), `--mcp-api-version {1,2,2.1}`. MCP is off by default with the web UI. — [CLI.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CLI.md)
  - Tools (API v2.1): `wangp_generate(settings, wait=false, request_id=...)` returns a `job_id`; `wangp_session(action="get_job"|"cancel_job"|"wait_jobs"|"list_queue"|"cancel_queue_task"|"create_file_upload"|"create_file_download")`; `wangp_validate` (preflight, no model load); `wangp_postprocess`; `wangp_toolbox`; `wangp_io`; `wangp_list_gallery`; `wangp_templates`; `mcp_resource`. — [API.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/API.md)
  - Job semantics: `request_id` gives idempotent retries ("Reusing the ID with the same submission payload returns the original job"); durable receipts survive restart (`unknown_after_restart`); completed snapshots carry `status` `done|error|interrupted`; `get_job` can long-poll with `wait_s` up to 600. — [API.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/API.md)
  - File transfer: resumable upload tokens with an HTTP `PUT` URL; download URLs valid for 24 h with range reads. `--mcp-allow-read-file-system` is needed to pass arbitrary server paths. — [API.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/API.md)
- **Auth.** Web auth is "optional and off by default"; `--auth` enables one password for Gradio and Deepy. Network MCP has a separate OAuth login via `--mcp-auth`. "Every connected agent can read and cancel any queued task ... Keep the MCP address on localhost or a trusted network, or enable MCP OAuth." TLS flags and reverse-proxy guidance (including RunPod) are documented. — [AUTHENTICATION.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/AUTHENTICATION.md); [API.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/API.md)
- **Licence: "WanGP Community License 2.0" (`LICENSE.txt`, read in full).** — [LICENSE.txt](https://github.com/deepbeepmeep/Wan2GP/blob/main/LICENSE.txt)
  - Summary: "You may use WanGP for free, including inside a company ... You may use WanGP to create outputs and you may sell or license those outputs ... You may not sell WanGP itself, white-label it, embed it in a paid product, or offer paid API / SaaS / hosted / OEM access to it without a separate written reseller or commercial license."
  - Free Use (§1.8) includes "internal company use, internal business use, studio use, agency use, client work ... private deployment".
  - §3.2 permits private "Headless Usage, local-service mode, scripted mode, automated mode, or API mode for Free Use".
  - Restricted Commercialization (§1.9) includes "offering the Software through a paid, metered, sponsored, ad-supported, subscription, hosted, managed, API, SaaS, white-label, OEM, embedded, marketplace, platform, or similar product or service" and "enabling third parties to invoke ... the Software through Headless Usage, an API, an Integration ... in exchange for consideration".
  - Outputs (§6): free for any lawful purpose including sale. Credit ("Made with WanGP") is required only for a "Direct Output Sale"; "free publication or free sharing" needs no credit.
  - Integrations (§7.3): free, non-monetised wrappers must "clearly disclose WanGP use in reasonable documentation or an About section". §7.4: "A project is not subject to this License merely because it can interoperate with WanGP."
  - Scope: the licence covers only the licensor's own code. Third-party models and code keep their own licences (§2), with Apache-2.0, BSD-3-Clause and MIT texts under `docs/third_party_licenses`.
  - Acceptable-use clause (§10); termination after a 30-day cure period (§12.4). Commercial licence contact: deepbeepmeep@yahoo.com.

### Inferences
- WanGP is source-available, not open source in the OSI sense: it restricts field of use and commercial redistribution. For a small team's internal studio producing its own YouTube/TikTok videos, the licence reads as permissive (internal and studio use, headless and API modes, outputs freely usable). Ad-monetised publishing of videos is not a "Direct Output Sale" (the principal value of the transaction is not the output itself), so no credit appears to be required. The "ad-supported" wording in §1.9(b) refers to offering the Software as a service, not to monetising outputs. This is my reading, not legal advice.
- The licence becomes a blocker if the "AI Generation Studio" is ever offered to outside users as a paid, ad-supported or hosted product with WanGP behind it (§5.2(g): "exposing the Software to customers or end users as a paid feature, add-on, or monetized backend component"). ComfyUI's GPL has no such restriction.
- A custom frontend that drives WanGP must disclose WanGP in its UI and docs (API.md statement, §7.3). This is cheap, but it is a product requirement.
- WanGP's API is task-level (one flat settings dict per job) with preprocessing, model download, sliding windows and VRAM management handled inside. That is much less plumbing than node graphs, and the MCP v2.1 contract already provides idempotency, job receipts, long-polling, cancel and file transfer.
- Risks: a single maintainer; very fast churn (v8.x in autumn 2025 to v20.00 in November 2026, with the MCP contract already at its third version); 1,398 open issues; pinned PyTorch/CUDA/kernel combinations; no documented Mac GPU path. Pin a commit and pin `--mcp-api-version`.

### Gaps
- No WanGP-published minimum VRAM or timing specifically for Animate 2 or SCAIL-2 was found (only the general "as little as 4 GB for select models").
- I did not test or read the MCP tool schemas beyond API.md. Whether MCP streamable-http emits progress notifications or the client must poll `get_job` should be checked in API.md's "Streaming Events" and v2 sections.
- Whether WanGP's Gradio endpoints are a supported API is undocumented. The docs steer integrators to the Python API and MCP.
- The licence's version history (when 2.0 replaced earlier terms) and the cost of a commercial licence were not researched.
- Exact pose and mask models used by WanGP's Animate preprocessing (DWPose vs ViTPose, SAM version) were not verified from source.

## 8. Model-weight and preprocessor licences for commercial YouTube/TikTok use

### Takeaway
The Wan family (2.1, 2.2, VACE, Fun, Animate, Animate 2), SCAIL-2, SteadyDancer, lightx2v LoRAs, Qwen Image/Edit, Z-Image, FLUX.1 schnell and FLUX.2 klein 4B are permissively licensed (Apache-2.0 or MIT) and safe for commercial video production. The problem items are HunyuanVideo (licence does not apply in the EU, UK or South Korea), FLUX dev models (non-commercial model use), LTX-2 (paid licence at $10M revenue or more), InsightFace models (non-commercial) and AGPL YOLO code.

### Cited Findings

Summary table (licence fields read from Hugging Face / GitHub on 2026-11-19; the bullets below give the quoted clauses):

| Item | Licence | Condition that matters for a monetised channel | Source |
| --- | --- | --- | --- |
| Wan 2.1 / 2.2 base, VACE, Fun Control | Apache-2.0 | None | [HF](https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B) |
| Wan 2.2 Animate 14B | Apache-2.0 | None on weights; standard preprocessing uses YOLOv10 (AGPL code) | [HF](https://huggingface.co/Wan-AI/Wan2.2-Animate-14B) |
| Wan Animate 2 (base, distilled) | Apache-2.0 | None; no preprocessors needed | [HF](https://huggingface.co/Wan-AI/Wan2.2-Animate-2-14B) |
| SCAIL-2 | MIT (HF) / Apache-2.0 (GitHub) | None on weights; masks use SAM 3 (custom SAM License) | [HF](https://huggingface.co/zai-org/SCAIL-2) |
| SteadyDancer-14B | Apache-2.0 | None | [HF](https://huggingface.co/MCG-NJU/SteadyDancer-14B) |
| lightx2v LoRAs | Apache-2.0 | None | [HF](https://huggingface.co/lightx2v/Wan2.2-Lightning) |
| HunyuanVideo, HunyuanVideo-1.5 | Tencent Hunyuan Community | Does not apply in EU, UK, South Korea; outputs may not be used outside the territory | [LICENSE](https://github.com/Tencent-Hunyuan/HunyuanVideo/blob/main/LICENSE.txt) |
| LTX-2 / LTX-2.3 weights | LTX-2 Community License | Paid licence at $10M+ annual revenue; Attachment A restrictions | [LICENSE-2](https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2) |
| FLUX.1 dev, FLUX.2 dev, FLUX.2 klein 9B | FLUX non-commercial | Model use for revenue-generating activity not permitted; outputs may be used commercially | [LICENSE](https://github.com/black-forest-labs/flux/blob/main/model_licenses/LICENSE-FLUX1-dev) |
| FLUX.1 schnell, FLUX.2 klein 4B | Apache-2.0 | None | [HF](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) |
| Qwen Image, Qwen Image Edit (incl. 2511) | Apache-2.0 | None | [HF](https://huggingface.co/Qwen/Qwen-Image) |
| Z-Image, Z-Image Turbo | Apache-2.0 | None | [HF](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) |
| SDXL base 1.0 | OpenRAIL++ | Use-based restrictions only | [HF](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) |
| SAM 2 / 2.1, DWPose, ViTPose, YOLOX | Apache-2.0 | None | [sam2](https://github.com/facebookresearch/sam2) |
| YOLOv10, Ultralytics YOLO | AGPL-3.0 | Copyleft with network clause on the code | [yolov10](https://github.com/THU-MIG/yolov10) |
| InsightFace models | Non-commercial research only | Not usable in a commercial pipeline | [repo](https://github.com/deepinsight/insightface) |
| ComfyUI core (code) | GPL-3.0 | No restriction on use as a separate service | [repo](https://github.com/Comfy-Org/ComfyUI) |
| WanGP (code) | WanGP Community License 2.0 | Internal use and output sales allowed; no paid/ad-supported/hosted exposure to third parties | [LICENSE.txt](https://github.com/deepbeepmeep/Wan2GP/blob/main/LICENSE.txt) |

- **Wan.** HF card licence `apache-2.0` for Wan2.1-I2V-14B-720P, Wan2.1-VACE-14B, Wan2.2-I2V-A14B, Wan2.2-Animate-14B, Wan2.2-Animate-2-14B and alibaba-pai/Wan2.2-Fun-A14B-Control. — [Wan2.2-Animate-14B](https://huggingface.co/Wan-AI/Wan2.2-Animate-14B); [Wan2.2-Animate-2-14B](https://huggingface.co/Wan-AI/Wan2.2-Animate-2-14B); [Wan2.1-VACE-14B](https://huggingface.co/Wan-AI/Wan2.1-VACE-14B); [Wan2.2-Fun-A14B-Control](https://huggingface.co/alibaba-pai/Wan2.2-Fun-A14B-Control). Repacks: Comfy-Org Wan 2.2 repackaged apache-2.0; Kijai/WanVideo_comfy_fp8_scaled apache-2.0; Kijai/WanVideo_comfy has no licence field. — [Comfy-Org](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged); [Kijai fp8](https://huggingface.co/Kijai/WanVideo_comfy_fp8_scaled); [Kijai/WanVideo_comfy](https://huggingface.co/Kijai/WanVideo_comfy)
- **Accelerators and derived models.** lightx2v/Wan2.2-Lightning apache-2.0; MeiGen-AI/InfiniteTalk apache-2.0; SteadyDancer-14B apache-2.0; UniAnimate-DiT mit; SCAIL-2 mit (HF) / Apache-2.0 (GitHub). — [lightx2v](https://huggingface.co/lightx2v/Wan2.2-Lightning); [InfiniteTalk](https://huggingface.co/MeiGen-AI/InfiniteTalk); [SteadyDancer](https://huggingface.co/MCG-NJU/SteadyDancer-14B); [UniAnimate-DiT](https://huggingface.co/ZheWang123/UniAnimate-DiT); [SCAIL-2](https://huggingface.co/zai-org/SCAIL-2)
- **HunyuanVideo and HunyuanVideo-1.5 (Tencent Hunyuan Community License).** "THIS LICENSE AGREEMENT DOES NOT APPLY IN THE EUROPEAN UNION, UNITED KINGDOM AND SOUTH KOREA AND IS EXPRESSLY LIMITED TO THE TERRITORY". "You must not use, reproduce, modify, distribute, or display the Tencent Hunyuan Works, Output or results of the Tencent Hunyuan Works outside the Territory". A separate licence is needed above 100 million monthly active users. — [HunyuanVideo LICENSE](https://github.com/Tencent-Hunyuan/HunyuanVideo/blob/main/LICENSE.txt); [HunyuanVideo-1.5 LICENSE](https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5/blob/main/LICENSE)
- **LTX-2 / LTX-2.3.** HF licence `ltx-2-community-license-agreement` (licence dated 2026-01-05). It grants use "for any purpose, subject to the restrictions set forth in Attachment A; provided however, that Entities with annual revenues of at least $10,000,000 (the 'Commercial Entities') are required to obtain a paid commercial use license"; affiliates are aggregated for the threshold. The GitHub code repo is Apache-2.0. — [LICENSE-2](https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2); [HF LTX-2](https://huggingface.co/Lightricks/LTX-2); [repo](https://github.com/Lightricks/LTX-2). The older Lightricks/LTX-Video card says licence `other`. — [HF](https://huggingface.co/Lightricks/LTX-Video)
- **FLUX.1 [dev] (Non-Commercial License v1.1.1).** "use (a) for revenue-generating activity, (b) in direct interactions with or that has impact on end users, or (c) to train, fine tune or distill other models for commercial use, in each case is not a Non-Commercial Purpose." But: "You may use Output for any purpose (including for commercial purposes), except as expressly prohibited herein. You may not use the Output to train, fine-tune or distill a model that is competitive". — [LICENSE-FLUX1-dev](https://github.com/black-forest-labs/flux/blob/main/model_licenses/LICENSE-FLUX1-dev)
- **FLUX.2 [dev] (FLUX [dev] Non-Commercial License v2.0).** Same structure: weights "for your non-commercial and non-production use"; outputs usable "for any purpose (including for commercial purposes)". — [LICENSE-FLUX-DEV](https://github.com/black-forest-labs/flux2/blob/main/model_licenses/LICENSE-FLUX-DEV). HF: FLUX.2-dev and FLUX.2-klein-9B are `flux-non-commercial-license` (gated); FLUX.2-klein-4B is apache-2.0; FLUX.1-schnell is apache-2.0. — [FLUX.2-dev](https://huggingface.co/black-forest-labs/FLUX.2-dev); [klein-4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B); [klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B); [schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell)
- **Qwen and Z-Image.** Qwen-Image, Qwen-Image-Edit and Qwen-Image-Edit-2511 are apache-2.0; Z-Image-Turbo and Z-Image are apache-2.0. — [Qwen-Image](https://huggingface.co/Qwen/Qwen-Image); [Qwen-Image-Edit-2511](https://huggingface.co/Qwen/Qwen-Image-Edit-2511); [Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo); [Z-Image](https://huggingface.co/Tongyi-MAI/Z-Image)
- **SDXL.** `openrail++`. — [HF](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0)
- **Preprocessors.**
  - SAM 2 / 2.1: Apache-2.0. — [facebookresearch/sam2](https://github.com/facebookresearch/sam2); [HF](https://huggingface.co/facebook/sam2.1-hiera-base-plus)
  - SAM 3 (used by SCAIL-2 masks): custom "SAM License" (last updated 2025-11-19) with redistribution conditions and trade-control/military end-use restrictions. — [sam3 LICENSE](https://github.com/facebookresearch/sam3/blob/main/LICENSE)
  - DWPose: Apache-2.0 (repo and `yzd-v/DWPose` weights). — [repo](https://github.com/IDEA-Research/DWPose); [HF](https://huggingface.co/yzd-v/DWPose)
  - ViTPose: Apache-2.0. — [repo](https://github.com/ViTAE-Transformer/ViTPose)
  - YOLOX (`yolox_l.onnx`, used by DWPose): Apache-2.0. — [repo](https://github.com/Megvii-BaseDetection/YOLOX)
  - YOLOv10 (`yolov10m.onnx`, used by Wan Animate's official preprocessing and the purz/God Mode workflows): repo AGPL-3.0. — [THU-MIG/yolov10](https://github.com/THU-MIG/yolov10)
  - Ultralytics: AGPL-3.0. — [repo](https://github.com/ultralytics/ultralytics)
  - NLF (SCAIL pose-driven mode): repo MIT, but community note: "NLF model license ... means you can't use it ... in commercial capacity ... research only license". These conflict; check the weights' licence. — [isarandi/nlf](https://github.com/isarandi/nlf); [wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)
  - InsightFace: "The code of InsightFace is released under the MIT License ... The training data containing the annotation (and the models trained with these data) are available for non-commercial research purposes only." — [repo](https://github.com/deepinsight/insightface)
  - FLUX.1-Kontext-dev is an optional dependency of Wan 2.2 Animate's "enhanced pose retargeting" preprocessing. — [UserGuider.md](https://github.com/Wan-Video/Wan2.2/blob/main/wan/modules/animate/preprocess/UserGuider.md)
- **MiniMax H3 (context).** Secondary coverage describes a community licence with a revenue threshold (about $20M), a mandatory "MiniMax H3" attribution in commercial interfaces, and a territory clause excluding the US, EU, UK and South Korea. Search-result summaries; licence text not read. — [The Batch](https://www.deeplearning.ai/the-batch/minimaxs-state-of-the-art-video-model-is-only-minimally-open); [the-decoder.com](https://the-decoder.com/chinas-minimax-h3-is-the-first-open-model-to-top-an-ai-video-ranking/)

### Inferences
- The cleanest commercial stack for dance motion transfer: Wan Animate 2 (Apache-2.0) with no preprocessors; a character image from Qwen Image, Z-Image, FLUX.1 schnell or FLUX.2 klein 4B (all Apache-2.0); lightx2v LoRA (Apache-2.0). Nothing in that chain carries a non-commercial, territorial or revenue condition.
- Wan 2.2 Animate's weights are Apache-2.0, but its standard preprocessing pulls in a YOLOv10 detector whose upstream code is AGPL-3.0 (the status of ONNX weight exports is legally debated) and optionally FLUX.1-Kontext-dev (non-commercial). Use the DWPose/YOLOX route (Apache-2.0), or skip to Animate 2, if licence cleanliness matters.
- FLUX dev: the licence text lets you use outputs commercially, but running the dev weights inside a revenue-generating production workflow is not a "Non-Commercial Purpose". A monetised channel's pipeline should therefore not depend on FLUX.1/2 dev or klein 9B without a BFL commercial licence. Use klein 4B or schnell instead. This is my reading, not legal advice.
- HunyuanVideo should be excluded outright if the operator or audience-facing use is in the EU, UK or South Korea. The licence prohibits use of outputs outside its territory as well.
- LTX-2 is fine for a small team under $10M annual revenue (affiliates aggregated), but Attachment A's use restrictions still apply and should be read.
- Any face-swap or face-restore step using InsightFace models (inswapper, buffalo_l, common in "face preserve" community workflows) is non-commercial only. The God Mode V3 workflow avoids InsightFace: its face pass uses pose keypoints and SAM2.
- None of these licences removes third-party rights risk in the inputs: the choreography, the performer's likeness in the driving video and the music are separate from model licensing.

### Gaps
- LTX-2 "Attachment A" restrictions and the Tencent licence's acceptable-use details were not read line by line.
- The licences of the `vitpose_h_wholebody` ONNX export and `yolov10m.onnx` as redistributed in community HF repos were not checked individually.
- MimicMotion's `other` licence text, Animate-X and One-to-All licences, and the MiniMax H3 licence text were not read.
- Platform-side rules (YouTube/TikTok AI-content disclosure labels) are outside this note's scope.

## 9. Integration estimate and which backend should be primary

### Takeaway
A minimal adapter is roughly a one-working-week task for either backend. ComfyUI is the better primary backend for a small team because of its licence (GPL, arms-length, no restriction on how the studio is offered), its ecosystem, hardware coverage, day-zero native support for Wan Animate 2 and SCAIL-2 with core nodes, and a stable job API. WanGP is the better choice only when VRAM is tight (16 GB or less) or when its built-in preprocessing and task-level API outweigh its single-maintainer and custom-licence risks.

### Cited Findings
- **ComfyUI job surface.** `POST /upload/image` -> `POST /prompt` (returns `prompt_id` or HTTP 400 `node_errors`) -> `/ws?clientId=` events (`progress`, `executing`, `execution_error`, `execution_success`) -> `GET /history/{prompt_id}` -> `GET /view`; `POST /interrupt`; `GET /api/jobs/{id}` and cancel endpoints. — [server.py](https://github.com/Comfy-Org/ComfyUI/blob/master/server.py); [websockets_api_example.py](https://github.com/Comfy-Org/ComfyUI/blob/master/script_examples/websockets_api_example.py); [messages doc](https://docs.comfy.org/development/comfyui-server/comms_messages)
- **Animate 2 on ComfyUI is self-contained.** The official template uses core nodes only, loops internally to cover the whole driving video, and needs ComfyUI 0.36.0 or later. — [docs](https://docs.comfy.org/tutorials/video/wan/wan-animate-2)
- **ComfyUI stability caveats.** Weekly releases; "Commits outside of the stable release tags may be very unstable and break many custom nodes". — [README](https://github.com/Comfy-Org/ComfyUI). No built-in auth; an active exploitation campaign against exposed instances in 2026. — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-workload-exposure-cryptomining-20260408/)
- **WanGP job surface.** MCP `wangp_validate` -> `wangp_generate(wait=false, request_id)` -> `wangp_session get_job/wait_jobs/cancel_job` -> `create_file_upload` / `create_file_download`; or the Python `session.submit_task(settings)` with `job.events` and `job.result()`; or the CLI `--process` with exit codes 0/1/130. — [API.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/API.md); [CLI.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CLI.md)
- **WanGP licence constraints on integrators.** A disclosure duty for integrations and a ban on exposing WanGP to third parties as a paid, ad-supported or hosted backend without a commercial licence. — [LICENSE.txt](https://github.com/deepbeepmeep/Wan2GP/blob/main/LICENSE.txt); [API.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/API.md)
- **WanGP project risk indicators.** One maintainer account, 1,398 open issues, v20.00 on 2026-11-12, MCP contract versions 1, 2 and 2.1 coexisting. — [repo](https://github.com/deepbeepmeep/Wan2GP); [CLI.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/CLI.md)
- **Hardware reach.** ComfyUI: NVIDIA, AMD, Intel, Apple Silicon. — [ComfyUI README](https://github.com/Comfy-Org/ComfyUI). WanGP: NVIDIA and AMD on Windows/Linux, with claimed lower VRAM floors. — [WanGP README](https://github.com/deepbeepmeep/Wan2GP)

### Inferences
All figures below are my estimates for one experienced backend engineer; none comes from a source.

**What a minimal adapter must do (both backends)**
1. Accept a job (character image, driving video, prompt, size, seed, model preset) and stage the inputs on the GPU host.
2. Submit and get a durable job id.
3. Stream or poll progress.
4. Fetch output files to studio storage.
5. Map errors into a small taxonomy: validation, missing model, OOM, runtime, cancelled, backend lost.
6. Persist metadata: inputs, the full parameter set or workflow JSON, backend and model versions, timings, output paths.
7. Cancel and time out.

**ComfyUI adapter: about 5 to 8 engineer-days minimal, 10 to 15 hardened**

| Work item | Days |
| --- | --- |
| Export two workflows (Animate 2 motion transfer, Wan 2.2 I2V) to API format; a template layer that patches node inputs by node id or title | 1 to 1.5 |
| HTTP client: upload, `/prompt` with a client-chosen UUID, 400 `node_errors` mapping | 1 |
| WebSocket progress consumer with reconnect and `/history` / `/api/jobs` reconciliation | 1 to 1.5 |
| Output retrieval (`/view`), storage, metadata | 0.5 to 1 |
| Cancel, timeouts, error taxonomy (OOM detection from `execution_error` text) | 0.5 to 1 |
| Reproducible GPU image: pinned ComfyUI tag, models pre-downloaded (about 26 GB for Animate 2 int8 + UMT5 + CLIP vision + VAE + LoRA), localhost bind, reverse proxy | 1 to 2 |
| Each additional workflow afterwards (SCAIL-2 with SAM3 masks is the heavier one) | 0.5 to 1 each |
| Hardening: multi-GPU dispatch, retry policy, version-upgrade regression clips, custom-node pinning and audit | +5 to 7 |

Main risks: silent workflow breakage on ComfyUI upgrades (node inputs renamed, subgraph and loop node changes; the Animate 2 template depends on new loop nodes); UI-format versus API-format confusion, since subgraphs must be flattened by the frontend's API export; custom-node supply chain; an unauthenticated port; and VRAM/OOM behaviour that varies with resolution and length.

**WanGP adapter: about 3 to 6 engineer-days minimal, 7 to 10 hardened**

| Path | Days | Notes |
| --- | --- | --- |
| A. MCP streamable-http (recommended) | 3 to 5 | MCP client plumbing 1; settings templates exported from the UI 0.5; upload via PUT token and download URL 0.5 to 1; `wangp_validate` + `wangp_generate(wait=false, request_id)` + `get_job` long-poll 1; error and metadata mapping 0.5 to 1; MCP OAuth or localhost binding 0.5 |
| B. In-process Python API | 3 to 4 | Richest progress and preview events, but the job service must live in WanGP's Python environment and process. Ties the service to WanGP's dependency pins and makes the licence's "included/embedded" question sharper |
| C. CLI `--process` | 1 to 2 | For an overnight batch MVP. No live progress beyond console parsing; models reload per invocation |

Main risks: API and MCP contract churn; bus factor; settings keys that are internal and can change between versions (for example `video_prompt_type` letter codes such as "UV"); the licence boundary if the studio is ever opened to outside users; no Mac GPU path; and one process handles one queue, so multi-GPU means multiple instances.

**Recommendation**
- **Primary: ComfyUI**, starting with the official Wan Animate 2 template and the Wan 2.2 I2V template. Add SCAIL-2 as the second motion engine after a bake-off.
  - Licence headroom: GPL at arms length does not restrict whether the studio is later offered to others. WanGP's licence does.
  - Lowest supply-chain surface for the main use case: Animate 2 needs only core nodes.
  - Largest ecosystem and fastest model support: Animate 2 was native on release day and SCAIL-2 on its release day.
  - Broad hardware and cloud options (RunPod, Vast, Comfy Cloud).
  - A stable, simple job API with many reference clients.
- **Secondary or fallback: WanGP.** Run it (a) as the low-VRAM path if the box has 16 GB or less, (b) as a quick operator UI for manual experiments and preprocessing (Matanyone masks, sliding windows), or (c) as an MVP backend if the team wants results in days and accepts the disclosure duty and the "internal use only" licence posture. Its MCP v2.1 contract (idempotent `request_id`, receipts, file tokens) is more job-service-ready out of the box than ComfyUI's raw API.
- **Keep the adapter interface backend-neutral** (submit, status, cancel, fetch) so both can sit behind it. The model files are different repacks: `Comfy-Org/Wan-Animate-2` versus `DeepBeepMeep/Wan2.2`, each about 16.7 GB int8 for Animate 2, so budget disk for both if both run.
- **If the studio is strictly internal and the GPU is small,** the ranking can flip. WanGP's VRAM management and built-in preprocessing would then save more engineering time than ComfyUI's ecosystem provides.

### Gaps
- No independent, measured comparison of ComfyUI versus WanGP speed or VRAM on the same model and card was found. WanGP's low-VRAM advantage is the maintainer's claim, and ComfyUI's current offloading (plus int8 convrot support) may have narrowed it.
- Engineer-day estimates are unvalidated and assume an experienced backend engineer and a single Linux GPU host. Windows hosts, multi-tenant auth or serverless autoscaling would add time.
- I did not verify that ComfyUI's "Export (API)" correctly flattens the Animate 2 template's subgraphs and `StartLoop`/`EndLoop` nodes for headless submission. Test this on day one.
- Actual throughput (seconds of output per GPU-hour) for Animate 2 and SCAIL-2 on a 24 GB card is unknown, so capacity planning needs a local benchmark.
