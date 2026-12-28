# Local AI image/video generation on Apple M4 Pro, 24 GB unified memory (as of 2026-11-19)

Reading notes for the report writer:

- All figures below were collected on 2026-11-19 through web search and page fetches. Page contents were read through a summarising fetch tool, so individual numbers were not re-verified against raw page text. Treat single-source numbers as indicative.
- "Measured" means the source reports a timed run on named hardware. "Community/secondary" means a blog repeating unnamed community reports. "Extrapolation" is mine and is confined to the Inferences subsections.
- I found very few measured numbers for the exact target (M4 Pro, 24 GB). The closest calibration points are an M4 Pro 64 GB (mflux README), M1 Max 64 GB (several sources) and secondary "M4 Pro 24 GB community reports".
- The model landscape moved in 2026: current runtimes list FLUX.2 klein, FLUX 3 Image Klein, Qwen Image 2.1 (7.1B), Krea 2, Ideogram 4, LTX-2.3/2.5, MiniMax-H3 alongside the models named in the brief. Where the brief's model (e.g. Flux Kontext, Qwen Image Edit 2509) has been overtaken, I say so.

## 1. stable-diffusion.cpp on Apple Silicon / Metal: current state

### Takeaway
stable-diffusion.cpp (sd.cpp) has the broadest model coverage of any runtime (it lists essentially every family in the brief plus day-0 support for new 2026 models) and has a Metal backend, but its Metal path is the least trustworthy option on a Mac: open or historical issues report unsupported Metal ops, order-of-magnitude slowdowns versus ComfyUI on the same Mac, and a silent blank-image bug with Z-Image on M5. It is not the runtime to build a Mac workflow on; it is a reasonable engine on a remote CUDA/Vulkan box.

### Cited Findings
- README model list (fetched 2026-11-19). Image: SD1.x, SD2.x, SD-Turbo, SDXL, SDXL-Turbo, SD3/SD3.5, FLUX.1-dev/schnell, FLUX.2-dev/FLUX.2-klein, FLUX.3 Image Klein / Klein Base, Chroma, Chroma1-Radiance, Qwen Image, Qwen Image 2.1, Z-Image, Anima, PixArt, plus many newer families (Krea2, Ideogram4, ERNIE-Image, Ovis-Image, HiDream-O1-Image, MiniMax-H3-Image and others). Image editing: FLUX.1-Kontext-dev, "Qwen Image Edit series", LongCat Image Edit and others. Video: Wan2.1/Wan2.2 (Wan2.1 VACE mentioned in news), MiniMax-H3, LTX-2.3/LTX-2.5, HunyuanVideo 1.5. Upscale: ESRGAN, SeedVR2, RelayVSR. — [stable-diffusion.cpp README](https://github.com/leejet/stable-diffusion.cpp)
- Backends listed: CPU (AVX/AVX2/AVX512), CUDA, Vulkan, Metal, OpenCL, SYCL. The README has no Metal-specific performance notes; it points to general performance and backend-selection guides. — [stable-diffusion.cpp README](https://github.com/leejet/stable-diffusion.cpp)
- Weight formats: PyTorch checkpoints, safetensors and GGUF; a convert mode writes `.gguf` or `.safetensors`. — [stable-diffusion.cpp README](https://github.com/leejet/stable-diffusion.cpp)
- Identity/conditioning features per README: "LoRA support, same as stable-diffusion-webui"; "Control Net support with SD 1.5" (no other families listed); "PhotoMaker support"; the fetch also reported IP-Adapter for SD1.5/SDXL. PuLID is not mentioned on the README. — [stable-diffusion.cpp README](https://github.com/leejet/stable-diffusion.cpp)
- Project is very active: newest news item is dated 2026-11-11 ("Day-0 support for MiniMax-H3-Image"). — [stable-diffusion.cpp README](https://github.com/leejet/stable-diffusion.cpp)
- Issue #1030 (Z-Image-Turbo, Apple M3, macOS 26.1): reporter measured about 600 s per step in sd.cpp versus about 19 s/it in ComfyUI on the same machine. — [sd.cpp issue #1030](https://github.com/leejet/stable-diffusion.cpp/issues/1030)
- Issue #1145 (filed Dec 2025; Z-Image Q3): MacBook Air M1 16 GB on Metal about 20 s/iteration versus about 2 s/iteration on an RTX 1000 Ada 6 GB (CUDA). — [sd.cpp issue #1145](https://github.com/leejet/stable-diffusion.cpp/issues/1145)
- Issue #1990 (opened 2026-09-18, built from master 2026-09-17; Apple M5 Max 128 GB): Z-Image-Turbo GGUF (Q8_0 and Q4_K) on Metal "silently outputs blank white PNGs (exit 0)" when the Metal tensor API is active. Workaround `GGML_METAL_TENSOR_DISABLE=1`. With the workaround, 864×480, 8 steps took about 28 s total. Issue was open with no maintainer comment or linked fix when fetched. Same reporter: MiniMax-H3 video, 22 frames at 864×480, 20 steps, about 2 min on the same machine. — [sd.cpp issue #1990](https://github.com/leejet/stable-diffusion.cpp/issues/1990)
- Hands-on write-up (2025-12-02, M1 Max 64 GB, Qwen-Image-Edit-2509): the published macOS sd.cpp binary was CPU-only and very slow; the self-built Metal binary failed with an unsupported op `PAD` and needed `--vae-on-cpu --clip-on-cpu`; Q8_0 took about 9 min for 20 steps; a Vulkan/MoltenVK build (Q4_K_S, 512×512) took about 20 min; the 4-step Lightning LoRA was not usable in sd.cpp at that time. On the same Mac, ComfyUI with ComfyUI-GGUF took about 3–4 min per two-image edit and Draw Things (8-bit model + Lightning LoRA) was described as "super fast" (no number). — [soywiz, Running Qwen Image Edit 2509 GGUF on a Mac](https://soywiz.com/qwen_image_edit/)
- A positive Metal data point for a small model: Anima Turbo AIO Q4 GGUF via `sd-cli` on Metal, M2 Max, 512×768, 4 steps: 11.13 s internal / 13.65 s wall (date not stated on page). — [ultra-fast-image-gen README](https://github.com/newideas99/ultra-fast-image-gen)
- A research fork reports up to 4.79× whole-pipeline speed-up over stock sd.cpp on an M1 Pro, i.e. stock Metal performance left substantial headroom at the time of that paper (reported via search summary; paper not opened). — [arXiv 2412.05781](https://arxiv.org/pdf/2412.05781)

### Inferences
- The pattern across issues is that sd.cpp's Metal backend (inherited from ggml) works acceptably for UNet/small-DiT models but is fragile for the newer large DiTs with LLM text encoders (Z-Image, Qwen): missing ops, fallbacks to CPU, and at least one silent-corruption bug. Every direct same-Mac comparison I found (issue #1030, soywiz) had sd.cpp slower than ComfyUI MPS or Draw Things, never faster.
- The M5 Max "28 s for 864×480, 8 steps" shows sd.cpp can be fast when the Metal path is healthy, but that is a 40-core-GPU-class machine at 0.41 MP; it does not transfer to an M4 Pro at 1.5 MP.
- sd.cpp remains attractive as a single small binary for a remote NVIDIA box (CUDA/Vulkan), where its model breadth and GGUF support are real advantages.

### Gaps
- No sd.cpp benchmark on any M4 Pro was found. No sd.cpp Flux.1/FLUX.2 s/it figures on M-series were found.
- Whether the `PAD` Metal op gap and the Lightning-LoRA limitation (both observed Dec 2025) are fixed in Nov 2026 builds was not verified.
- Whether official macOS release binaries now ship with Metal enabled was not verified (the releases section did not render in the fetch).
- PuLID / InstantID / FLUX.2 multi-reference support in sd.cpp: not mentioned in README; not confirmed either way.

## 2. Alternatives on Apple Silicon: Draw Things, mflux/MLX, ComfyUI (MPS), Core ML, others

### Takeaway
For this Mac the two serious runtimes are Draw Things (native Metal app, free, GPL-v3 engine, quantised model zoo, CLI, HTTP/MCP API, LoRA training, remote offload) and mflux (MLX, CLI/Python, strongest for FLUX.2 klein, Z-Image and Qwen-family, with training). ComfyUI on PyTorch MPS works and is the most flexible, but is slower, cannot load fp8 weights, and needs GGUF nodes to stay within 24 GB.

### Cited Findings
**Draw Things**
- Engine repo `draw-things-community` is GPL-v3 ("alternative licenses may be available"); the app itself is maintained in a private monorepo and its licence is not stated in the README. — [draw-things-community README](https://raw.githubusercontent.com/drawthingsai/draw-things-community/main/README.md)
- The app is described as "completely free" on macOS/iOS with no subscription or paywall for local generation. — [heyuan110, Draw Things guide (2026-02-15)](https://www.heyuan110.com/posts/ai/2026-02-15-draw-things-ultimate-guide/)
- `draw-things-cli` is "the local inference and LoRA training CLI"; `generate --model flux_2_klein_4b_q6p.ckpt --prompt ...`; installs via Homebrew `--HEAD`; defaults to the sandboxed app's Models folder, overridable with `--models-dir` / `DRAWTHINGS_MODELS_DIR`. — [draw-things-community README](https://raw.githubusercontent.com/drawthingsai/draw-things-community/main/README.md)
- Release cadence and model support (draw-things-community releases): v26.1023.0 (23 Oct 2026) FLUX.3 [klein] series and MOSS Image, and gRPCServerCLI-macOS and draw-things-cli run directly on macOS; v26.1014.0 M3 Ultra / M4 Max performance gains (no figures); v26.0928.0 Qwen Image 2.1 series, SpinQuant 4-bit S variant for lower RAM; v26.0910.1 MiniMax H3; v1.20260716.0 Ideogram 4 and Krea 2, 6-bit S formats; v1.20260410.1 (11 Apr 2026) LoRA training for FLUX.2 [klein] 4B/9B, Z Image and Qwen Image via draw-things-cli, plus an 8-bit S speed-up on M4 using the Apple Neural Engine; v1.20260418.1 ERNIE Image and Anima with training, and a Z-Image LoRA training crash fix. — [draw-things-community releases](https://github.com/drawthingsai/draw-things-community/releases)
- Z Image Base support arrived in app v1.20260207.0; an "8-bit S" quantisation variant aimed at M5 chips arrived in v1.20260330.0. — [Draw Things on X, Feb 2026](https://x.com/drawthingsapp/status/2021400404714725596); [Draw Things on X, Mar 2026](https://x.com/drawthingsapp/status/2039160023612571875)
- Draw Things' own Z-Image Turbo post (2025-12-09): its implementation is "up to 54% faster" than other (unnamed) implementations across Apple devices; per-step Z-Image is 1.01–1.23× faster than FLUX.1 [dev], 1.31–1.41× faster than Qwen Image; 6-bit Z Image Turbo occupies about 4 GiB fully loaded, Qwen Image about 11 GiB. No device names or absolute seconds in the text. — [Draw Things, Quantify Z Image Turbo efficiency gains](https://releases.drawthings.ai/p/quantify-z-image-turbo-efficiency)
- Draw Things says Qwen Image runs about 10% slower than FLUX.1 like-for-like; on iPhone 17 Pro, 1024×1024 takes just over 50 s for FLUX and around 65 s for Qwen Image (reported via search summary). — [Draw Things, Introducing Qwen Image support](https://releases.drawthings.ai/p/introducing-qwen-image-support)
- Video and other models reported in Draw Things: Wan 2.2 5B, Hunyuan Video, Stable Video Diffusion, Wan 2.1 1.3B, SkyReels v2 I2V 1.3B, LTX-2 / LTX-2.3. — [heyuan110 guide](https://www.heyuan110.com/posts/ai/2026-02-15-draw-things-ultimate-guide/); [note.com/stomyyy (2026-08-31)](https://note.com/stomyyy/n/n71d10a0be99a?hl=en)
- FLUX.2 [klein] in Draw Things: multi-reference (up to 10 images) and FLUX.2 [klein] 9B KV support are reported (via search summary of a guide and a release note). — [bitdoze, AI images on Mac (updated 2026-08-09)](https://www.bitdoze.com/ai-images-mac/); [Draw Things downloads/release notes](https://drawthings.ai/downloads/)
- HTTP API server: enabled in Settings ("API Server"), default port 7860; "Bridge Mode" lets other devices send generation requests; an MCP integration exposes `check_status`, `get_config`, `generate_image`, `transform_image`. JavaScript scripting API with `pipeline`, `canvas`, `filesystem`, `requestFromUser`. — [heyuan110 guide](https://www.heyuan110.com/posts/ai/2026-02-15-draw-things-ultimate-guide/)
- Metal FlashAttention v2 is stated to cut memory 20–25% versus v1. — [Draw Things wiki, LoRA Training](https://wiki.drawthings.ai/wiki/LoRA_Training)
- Limitation noted Dec 2025: Draw Things' Qwen Image Edit accepted only one input image at that time. — [soywiz](https://soywiz.com/qwen_image_edit/)

**mflux (MLX)**
- Supported image models per README (Nov 2026): Z-Image (6B), Krea 2 (12B), FLUX.2 (4B and 9B), FLUX 3 Image Klein (5.6B), Iris-3B, Ideogram 4 (9B), ERNIE-Image (8B), Ming-Image, MOSS-Image, SenseNova-U1.5, Anima (2B), Boogu Image (10B), FIBO 2, Qwen Image (20B), Qwen Image 2.1 (7.1B); SeedVR2 upscaling; Depth Pro. FLUX.1 (12B) is now listed as "Legacy" with Canny ControlNet, Kontext editing, Fill and Redux features. — [mflux README](https://raw.githubusercontent.com/filipstrand/mflux/main/README.md)
- LoRA inference: "LoRA support (multi-LoRA, scales, library lookup), including LyCORIS LoKr on FLUX.1 and FLUX.2". Training column is "Yes" for Z-Image, Krea 2, FLUX.2, Iris-3B, ERNIE-Image, Anima, FIBO 2 and Qwen Image 2.1. — [mflux README](https://raw.githubusercontent.com/filipstrand/mflux/main/README.md)
- Quantisation options 3, 4, 5, 6 and 8 bit, plus a low-RAM mode. — [ModelFit guide (updated 2026-10-24)](https://modelfit.io/guides/local-image-generation-mac/)
- FLUX.2 in mflux: variants klein 4B (default), klein 9B, klein 9B KV, base 4B/9B (non-distilled, for training); `mflux-generate-flux2-edit --image-paths ...` gives multi-image reference editing; KV caching is automatic with reference images; FLUX.2 [dev] is not mentioned. — [mflux FLUX.2 README](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/flux2/README.md)
- The repository now resolves under `mflux-community/mflux` (PRs and docs are there). — [mflux PR #910](https://github.com/mflux-community/mflux/pull/910)

**ComfyUI on PyTorch MPS**
- ComfyUI Desktop needs macOS 13+ on Apple Silicon and uses the PyTorch MPS backend. — [ModelFit guide](https://modelfit.io/guides/local-image-generation-mac/)
- PyTorch MPS does not support the Float8_e4m3fn dtype, so fp8_scaled models and FP8 text encoders will not load; int8 (convrot) only ran after a dequantise patch and was slower than BF16. — [Jutsu Studio, Wan 2.2 on a Mac (2026-10-20, updated 10-28)](https://jutsustudio.com/blog/wan-2-2-mac/)
- Loading fp8 safetensors on MPS upcasts to fp16/fp32 (2–4× memory), which pushed a 64 GB M1 Max into heavy swap; GGUF via ComfyUI-GGUF is the workable route. — [soywiz](https://soywiz.com/qwen_image_edit/)
- MPS failure modes: missing operator (use `PYTORCH_ENABLE_MPS_FALLBACK=1`), float64 tensors (not flag-fixable), OOM watermark errors; batching multiple prompts on MPS can crash. — [localaimaster, Local image generation on Mac](https://localaimaster.com/blog/local-image-generation-mac)
- A CPU-only PyTorch build can make Flux take about an hour per image; anything over 10 min for Flux on an M4 suggests the GPU is not in use. — [heyuan110, Mac mini M4 comparison (2026-02-15)](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/)

**Apple Core ML Stable Diffusion**
- Apple's ml-stable-diffusion published benchmarks stop at M2-class hardware: SDXL base 1024×1024, 20 steps: 37 s on MacBook Pro M2 Max, 20 s on Mac Studio M2 Ultra. — [localaimaster](https://localaimaster.com/blog/local-image-generation-mac)

**Others**
- Turbo MLX: MIT-licensed native macOS app with an MLX Swift engine (FLUX.2 Klein, Z-Image Turbo, Qwen-Image 2512, Qwen-Image Edit 2511, LTX-2.3/2.5 video with sound), with a published M1 Max benchmark table dated 2026-09-30. — [turbo-mlx README](https://github.com/rinste/turbo-mlx)
- DiffusionBee is described as abandoned / not for new setups; Flux Dev at 704×704, 25 steps took about 6 min on M4 Pro 24 GB. — [bitdoze](https://www.bitdoze.com/ai-images-mac/); [heyuan110 comparison](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/)
- "There is no official matched-hardware benchmark establishing a universal app speed winner." — [ModelFit guide](https://modelfit.io/guides/local-image-generation-mac/)

### Inferences
- Ranking for reliability on this Mac (my judgement from the evidence above): Draw Things (most optimised Metal path, built-in quantised models sized for RAM, active monthly releases) ≥ mflux (clean MLX, scriptable, good for FLUX.2 klein/Z-Image, memory heavier unless quantised) > ComfyUI MPS + GGUF (flexible, slower, dtype pitfalls) > sd.cpp Metal (see section 1).
- The "Draw Things is 20–40% faster than ComfyUI" claim repeated by blogs is not a measured ComfyUI comparison: the source figure is Metal FlashAttention versus Core ML GPU. Draw Things' own "up to 54% faster" claim names no competitors. Directionally Draw Things is the fastest, but the margin is not established.
- FLUX.1 (dev/schnell/Kontext) is now a legacy tier in mflux; FLUX.2 klein and Z-Image are the families current Mac runtimes are optimising for.

### Gaps
- DiffusionKit (Argmax) status in late 2026: nothing found in this session.
- Whether the Draw Things HTTP API is Automatic1111-compatible (`/sdapi/v1/txt2img`): widely stated historically but not confirmed by any source fetched here.
- Whether Draw Things supports Qwen Image Edit 2511 and multi-image Qwen edits in Nov 2026: not confirmed.
- Draw Things support for Wan 2.2 14B specifically, and for Wan Animate: not confirmed.

## 3. Concrete benchmarks and what fits in 24 GB

### Takeaway
Measured data points on M4 Pro-class hardware: FLUX.2 klein 4B about 20–27 s per 1024×1024 image (mflux, M4 Pro 64 GB, bf16, 4 steps); secondary reports put SDXL at 20–40 s, Flux.1 dev Q6_K at 50–90 s and Z-Image Turbo at 60–80 s on an M4 Pro 24 GB. The 20B Qwen models and FLUX.2 [dev] are the ones that do not fit comfortably in 24 GB.

### Cited Findings
Benchmarks (all 1024×1024 unless noted):

| Model | Hardware | Runtime / quant | Steps | Time | Type | Source |
|---|---|---|---|---|---|---|
| FLUX.2 klein 4B | M4 Pro 64 GB | mflux, bf16, small text encoder | 4 | ~20 s (27 s with native encoder) | measured | [mflux FLUX.2 README](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/flux2/README.md) |
| FLUX.2 klein 4B | M1 Max 64 GB | Turbo MLX native / mflux | 4 | 27 s / ~30 s (512²: 9 s; edit 640×512: 17 s) | measured 2026-09-30 | [turbo-mlx](https://github.com/rinste/turbo-mlx) |
| FLUX.2 klein 4B | M1 Max 64 GB | mflux and iris.c | n/s | 30–40 s | measured 2026-04-30 | [lilting.ch](https://lilting.ch/en/articles/flux2-klein-apple-silicon) |
| FLUX.2 klein 4B | M4 Pro 48 GB | Rapid-MLX CLI (whole job) | n/s | ~272 s | community, outlier | [Rapid-MLX](https://github.com/raullenchai/Rapid-MLX) |
| FLUX.2 klein 4B | M3 16 GB | ComfyUI | n/s | ~70–83 s | measured | [darkroom-mcp PR #21](https://github.com/Matthew-Nelson/darkroom-mcp/pull/21) |
| FLUX.2 klein 9B | M4 Max / M3 Max / M2 Max | not stated (unquantised, 29 GB requirement) | n/s | 85 / 105 / 145 s | secondary (2026-02-03) | [lilting.ch](https://lilting.ch/en/articles/flux2-klein-apple-silicon) |
| FLUX.2 klein 9B | M1 Max 64 GB | mflux q4 | n/s | 5 min 37 s (1 min 51 s at 512 px) | headline only | [lilting.ch](https://lilting.ch/en/articles/flux2-klein-apple-silicon) |
| FLUX.2 dev | M4 Max 48 GB+ | Draw Things Q4 | n/s | ~60 s | unsourced secondary | [bitdoze](https://www.bitdoze.com/ai-images-mac/) |
| FLUX 3 Image Klein (5.6B) | M1 Max 64 GB | Turbo MLX / mflux 0.23 | 16 | 140 s / 146 s | measured | [turbo-mlx](https://github.com/rinste/turbo-mlx) |
| Z-Image Turbo | M4 Pro 24 GB | ComfyUI MPS | 9 | ~60–80 s | community range | [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/) |
| Z-Image Turbo | M1 Max 64 GB | mflux 4-bit | 8 | 102.4 s | measured (third-party) | [ModelFit](https://modelfit.io/guides/local-image-generation-mac/) |
| Z-Image Turbo 4-bit | M1 Max 64 GB | Turbo MLX, save-memory | 9 | ~1.5 min (8-bit at 768²: 52 s) | measured | [turbo-mlx](https://github.com/rinste/turbo-mlx) |
| Z-Image Turbo (quantised) | M2 Max | not stated | 7 | 14 s at 512², 31 s at 768² | measured, undated | [ultra-fast-image-gen](https://github.com/newideas99/ultra-fast-image-gen) |
| Z-Image Turbo | M3 16 GB | ComfyUI | n/s | ~223–225 s | measured | [darkroom-mcp PR #21](https://github.com/Matthew-Nelson/darkroom-mcp/pull/21) |
| Flux.1 dev Q6_K | M4 Pro 24 GB | Draw Things | 20 | ~50 s | community/secondary | [bitdoze](https://www.bitdoze.com/ai-images-mac/) |
| Flux.1 dev Q6_K | M4 Pro 24 GB | ComfyUI MPS | 20 | ~50–90 s | community/secondary | [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/) |
| Flux.1 dev 5-bit | M3 Pro 18 GB | Draw Things | n/s | 295 s | published (third-party) | [ModelFit](https://modelfit.io/guides/local-image-generation-mac/) |
| SD 3.5 Large 5-bit | M3 Pro 18 GB | Draw Things | n/s | 248 s | published (third-party) | [ModelFit](https://modelfit.io/guides/local-image-generation-mac/) |
| SDXL | M4 Pro 24 GB | ComfyUI MPS | 25 | ~20–40 s | community range | [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/) |
| SDXL base | M2 Max / M2 Ultra | Apple Core ML | 20 | 37 s / 20 s | measured (Apple) | [localaimaster](https://localaimaster.com/blog/local-image-generation-mac) |
| SDXL base fp16, 1344×768 | M2 Pro 16 GB | ComfyUI | 20 | ~190 s | published (third-party) | [ModelFit](https://modelfit.io/guides/local-image-generation-mac/) |
| SD 1.5, 512² | M4 Pro 24 GB | ComfyUI MPS | 20 | ~5–10 s | community range | [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/) |
| Qwen-Image-2.1 (7.1B) BF16 | M5 Pro 48 GB | n/s | 20 | 124 s | published (third-party) | [ModelFit](https://modelfit.io/guides/local-image-generation-mac/) |
| Qwen-Image 2512 (20B) | M1 Max 64 GB | Turbo MLX, save-memory | 20 | 10 min | measured | [turbo-mlx](https://github.com/rinste/turbo-mlx) |
| Qwen-Image Edit 2511 | M1 Max 64 GB | Turbo MLX; mflux | 20 | 4.5 min at 512²; mflux 12.4 min at 672×880 | measured | [turbo-mlx](https://github.com/rinste/turbo-mlx) |
| Qwen Image Edit (mflux 4-bit) + Lightning LoRA | M1 16 GB | mflux | 4 | 6 min 17 s (59 min 35 s at 20 steps; 12 min 14 s with LoRA baked in, due to swap) | measured (model card) | [HF: qwen-image-edit-lightning-mflux-q4-full](https://huggingface.co/Ouinche/qwen-image-edit-lightning-mflux-q4-full) |
| Krea 2 Turbo mixed-4/8 | M1 Max 32 GB | n/s | 8 | ~263 s | published (third-party) | [ModelFit](https://modelfit.io/guides/local-image-generation-mac/) |

Memory and fit:
- Peak memory at 1024 px on M1 Max (Turbo MLX table): Z-Image Turbo 4-bit 8.5 GB, 8-bit ~13.6 GB; FLUX.2 klein 4B 14.1 GB in mflux, 10.1 GB native; FLUX 3 Image Klein 11.2 GB (30 GB at 2048 px); Qwen-Image 2512 21.3 GB with save-memory (~43 GB without); Qwen-Image Edit 2511 33 GB at 672×880 without save-memory. The same app states minimum RAM: Z-Image Turbo 4-bit 16 GB, 8-bit 24 GB; FLUX.2 klein 4B 24 GB; Qwen-Image 2512 and Edit 2511 32 GB. — [turbo-mlx](https://github.com/rinste/turbo-mlx)
- mflux FLUX.2 klein 4B loaded weights: 16.0 GB bf16, 8.6 GB at `-q 8`, 4.6 GB at `-q 4` (native text encoder); 10.0 / 5.8 / 3.6 GB with the small text encoder. Downloads: ~15 GB for klein 4B, ~32 GB for klein 9B; klein text encoder ~8.0 GB. — [mflux FLUX.2 README](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/flux2/README.md)
- Draw Things: 6-bit Z Image Turbo ~4 GiB fully loaded; Qwen Image ~11 GiB. — [Draw Things Z Image post](https://releases.drawthings.ai/p/quantify-z-image-turbo-efficiency)
- ModelFit 24 GB tier (download-size based, not measured peak): runs FLUX.1 [dev], FLUX.2 [klein] 9B qint8 (stated), Qwen-Image-2.1 (stated), SDXL, SD 3.5 Large; "unknown" for FLUX 3 Image Klein (20.3 GB build), Krea 2 Turbo (19.2 GB), Z-Image-Turbo (12.1 GB build); FLUX.2 [dev] (34.8 GB build) estimated not to fit. FLUX.2 [dev] int4 is stated to run at 32 GB. — [ModelFit](https://modelfit.io/guides/local-image-generation-mac/)
- Flux.1 dev file sizes: FP16 ~24 GB, Q8 ~13 GB, Q6_K ~10 GB, Q4_KS ~7 GB; suggested RAM 48 GB+ / 32 GB+ / 24 GB / 16 GB respectively; Q6_K called the M4 Pro 24 GB sweet spot. — [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/); [bitdoze](https://www.bitdoze.com/ai-images-mac/)
- bitdoze's rating for M4 Pro 24 GB: SD1.5 yes, SDXL yes, FLUX.1 yes (Q6_K), FLUX.2 partial (klein 4B). — [bitdoze](https://www.bitdoze.com/ai-images-mac/)
- macOS itself uses about 1–2 GB; Apple Silicon performance is "very sensitive to memory pressure" and swapping slows generation significantly. — [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/); [localaimaster](https://localaimaster.com/blog/local-image-generation-mac)
- Rough work-per-image heuristic (parameters × steps): Z-Image Turbo 6B × 8 ≈ 48; SDXL ≈ 60–90; FLUX.1 dev 12B × 20–30 ≈ 240–360. — [localaimaster](https://localaimaster.com/blog/local-image-generation-mac)
- Quality context (Arena blind votes, snapshot 2026-10-07, hosted checkpoints not quantised local builds): Qwen-Image-2.1 #19 of 82, FLUX.2 [dev] #38, Z-Image-Turbo #59, FLUX.1 [dev] #78, SD 3.5 Large #81. — [ModelFit](https://modelfit.io/guides/local-image-generation-mac/)

### Inferences
(All extrapolations; none measured on the target machine.)
- Calibration: on the one model with both data points, an M4 Pro (20–27 s) is about as fast as or slightly faster than an M1 Max (27–30 s). I therefore treat M1 Max timings as a conservative proxy for M4 Pro. The 24 GB M4 Pro is commonly the 16-core-GPU configuration, while the 64 GB benchmark machine is probably the 20-core-GPU one; allow roughly 20% slower for that. 
- Resolution scaling: 1024×1536 has 1.5× the pixels of 1024×1024; for DiT models expect roughly 1.5–1.8× the time.
- Extrapolated M4 Pro 24 GB, 1024×1536 portrait:
  - FLUX.2 klein 4B, 4 steps, 8-bit or 6-bit: about 35–60 s (about 25–35 s at 1024²).
  - Z-Image Turbo, 8–9 steps, 6/8-bit: about 90–150 s (about 60–100 s at 1024²); possibly better in Draw Things given its claimed lead, unverified.
  - SDXL fine-tune, 25 steps at its native ~1 MP portrait bucket (e.g. 832×1216): about 20–40 s.
  - Flux.1 dev Q6_K, 20 steps: about 80–160 s. The "~50 s at 1024²" Draw Things figure is a secondary community number that sits uneasily with the 295 s published for an M3 Pro 18 GB; I would plan on the upper half of the 50–90 s range at 1024².
  - Qwen-Image-2.1 (7.1B), 20 steps, quantised: roughly 2.5–4 min at 1024² (from 124 s on a faster M5 Pro at BF16). Low confidence.
  - Qwen Image / Qwen Image Edit 20B: only viable in a 4–6 bit build with a 4-step Lightning LoRA; expect on the order of 1–4 min per edit and little memory headroom. Low confidence.
- Fits in 24 GB with headroom (weights + text encoder under ~14 GB): SDXL, Z-Image Turbo (4–8 bit), FLUX.2 klein 4B (4–8 bit), FLUX 3 Image Klein (save-memory/quantised), Flux.1 dev/schnell/Kontext at Q4–Q6, Qwen-Image-2.1 at 4-bit.
- Tight (close other apps; expect occasional swap): FLUX.2 klein 4B bf16 with native text encoder in mflux (16 GB loaded, 14.1 GB peak reported), FLUX.2 klein 9B at 8-bit, Z-Image 8-bit at >1 MP, Qwen Image 20B at 6-bit in Draw Things (~11 GiB model plus text encoder), Krea 2 Turbo.
- Does not fit sensibly: FLUX.2 [dev], Qwen Image / Qwen Image Edit in MLX at 8-bit or bf16 (21–33 GB peaks), anything fp8/fp16 over ~12B in ComfyUI MPS.
- The Rapid-MLX "272 s for klein 4B on M4 Pro 48 GB" is an outlier against three sources at 20–40 s and likely includes download/load or a non-distilled configuration; I would not weight it.

### Gaps
- No measured Flux Kontext timing on any M-series Mac was found.
- No measured FLUX.2 klein 9B / 9B KV multi-reference edit timing on M4 Pro was found.
- No measured Draw Things timings with named M4 Pro hardware from a primary source; Draw Things' own posts publish relative charts, not seconds.
- No published peak-memory measurements on a 24 GB machine; all fit statements derive from larger-RAM machines or file sizes.
- Chroma and SD3.5 on M4 Pro: no timings found (SD 3.5 Large only on M3 Pro 18 GB).

## 4. Identity / consistency tooling on the Mac: LoRA inference, LoRA training, reference-image editing

### Takeaway
LoRA inference is available in every Mac runtime. LoRA training on a 24 GB Mac is feasible for SDXL (at 512–768 px), Z-Image and FLUX.2 klein 4B through Draw Things or mflux, but no source gives measured Apple Silicon training times for the newer models; mflux's own docs warn about memory even at 32–36 GB. Reference-image editing is practical locally with FLUX.2 klein 4B (about 17–30 s per edit on comparable hardware); Qwen Image Edit 2509/2511 is slow and memory-bound on 24 GB.

### Cited Findings
- Draw Things LoRA training, official wiki (last updated 2025-05-30): base models SDXL Base 1.0 (and 8-bit), FLUX.1 [dev], Kwai Kolors, SD3 Medium 3.5 (experimental). SDXL RAM: up to ~30 GB at 1024×1024, ~20 GB at 768×768, ~12 GB at 512×512. FLUX.1 [dev] is "RAM-heavy and slower". Runs take "30 minutes to 4.5 hours"; newer/larger models longer. Memory levers: Memory Saver Balanced/Minimal, Just-in-Time weights, Metal FlashAttention v2, disable text-encoder co-training. 5–20 images, rank 8–32, 1,500–2,000 steps. — [Draw Things wiki, LoRA Training](https://wiki.drawthings.ai/wiki/LoRA_Training)
- Draw Things added LoRA training for FLUX.2 [klein] 4B/9B, Z Image and Qwen Image via draw-things-cli in v1.20260410.1 (11 Apr 2026), with a Z-Image training crash fix in v1.20260418.1. — [draw-things-community releases](https://github.com/drawthingsai/draw-things-community/releases)
- Blog guidance: at least 16 GB for Draw Things training, "24GB+ more comfortable"; QLoRA lets training run on quantised weights; a Mac mini M4 16 GB can train SDXL LoRAs; built-in captioners Blip2 and Moondream2. — [heyuan110 guide](https://www.heyuan110.com/posts/ai/2026-02-15-draw-things-ultimate-guide/)
- mflux training: `mflux-train --config train.json`; FLUX.2 base (non-distilled) variants are the training targets; edit fine-tuning with paired `*_in`/`*_out` images is supported; "Training on a 32–36 GB Mac: enable gradient checkpointing and `quantize: 8`, or the edit training run can be killed". No training times given. — [mflux FLUX.2 README](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/flux2/README.md)
- NVIDIA reference points (not Mac): BFL says a FLUX.2 klein LoRA run lands under 24 GB VRAM and under 60 minutes; third-party guides report ~85 min for klein 4B on an RTX 4090, ~3.3 h for klein 9B with quantisation on 24 GB, ~2 h for Z-Image, and Z-Image training VRAM of ~13 GB at 512 px / ~15 GB at 1024 px (figures via search summary; pages not individually opened). — [HF blog, Fine-tune FLUX.2 klein with a LoRA](https://huggingface.co/blog/black-forest-labs/flux-2-klein-lora); [modl guide](https://modl.run/guides/train-character-lora/); [OmniChar](https://www.omnichar.org/lora-training)
- Reference editing in mflux: `mflux-generate-flux2-edit` accepts one or more reference images; klein 9B KV uses KV caching for faster multi-reference editing. — [mflux FLUX.2 README](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/flux2/README.md)
- BFL: klein 4B is Apache 2.0; klein 9B and 9B KV are under the FLUX Non-Commercial License; 9B KV is faster than 4B for multi-reference editing via KV caching (via search summary). — [black-forest-labs/flux2](https://github.com/black-forest-labs/flux2)
- Measured edit timings on M1 Max 64 GB (2026-09-30): FLUX.2 klein 4B edit 640×512 in 17 s; FLUX 3 Image Klein edit to 768×576 in 1¾ min; SenseNova-U1.5 edit 1024² in 33 s; Qwen-Image Edit 2511 512² 20 steps 4.5 min, 33 GB peak at 672×880. — [turbo-mlx](https://github.com/rinste/turbo-mlx)
- Qwen Image Edit 2509 on M1 Max 64 GB (Dec 2025): ComfyUI-GGUF two-image edit ~3–4 min; sd.cpp Q8 ~9 min for 20 steps; Draw Things 8-bit with Lightning LoRA at 2 steps "super fast" (no figure). — [soywiz](https://soywiz.com/qwen_image_edit/)
- Qwen-Image-Edit-2511 has an official 4-step Lightning LoRA; ComfyUI's turbo mode defaults to 4 steps, CFG 1. — [ComfyUI docs, Qwen-Image-Edit-2511](https://docs.comfy.org/tutorials/image/qwen/qwen-image-edit-2511)
- Flux Kontext dev is listed as requiring a paid BFL licence for commercial use in a 2026 comparison; mflux now files FLUX.1 (incl. Kontext) under "Legacy". — [builderai.tools comparison](https://builderai.tools/blog/ai-image-editing-flux-kontext-qwen-image-edit-step1x); [mflux README](https://raw.githubusercontent.com/filipstrand/mflux/main/README.md)
- sd.cpp identity features: PhotoMaker, LoRA, ControlNet for SD1.5 only; PuLID not listed. — [stable-diffusion.cpp README](https://github.com/leejet/stable-diffusion.cpp)
- ComfyUI has no built-in local LoRA training, per one guide. — [heyuan110 guide](https://www.heyuan110.com/posts/ai/2026-02-15-draw-things-ultimate-guide/)

### Inferences
- For a consistent AI-influencer character on this Mac, the cheapest reliable recipe is: generate/curate a reference set, train a character LoRA on Z-Image (Apache 2.0) or FLUX.2 klein base 4B (Apache 2.0) with draw-things-cli or mflux, then run inference on the distilled/turbo model. Expect training to take multiple hours on M4 Pro (GPU reference is 1.5–2 h on an RTX 4090, and the Mac is several times slower); an overnight run is the realistic planning unit. This is an extrapolation with no Mac measurement behind it.
- 24 GB is below the 32–36 GB machine on which mflux already needs gradient checkpointing plus 8-bit; mflux training on 24 GB should be considered at-risk, with Draw Things' QLoRA/Memory Saver path the more likely to succeed. Training klein 9B, Qwen Image 20B or Flux.1 dev LoRAs on 24 GB should be assumed impractical.
- Licence matters for a monetised influencer: klein 4B, Z-Image Turbo and Qwen models are Apache 2.0; klein 9B/9B KV, Flux.1 dev and Kontext dev are non-commercial without a paid licence.
- LoRA-free consistency via multi-reference editing is realistic with FLUX.2 klein 4B (tens of seconds per edit). Qwen Image Edit 2511 is the stronger editor but belongs on a remote GPU for this RAM tier.

### Gaps
- No measured LoRA training time or peak memory on any M4 Pro for Z-Image, FLUX.2 klein or SDXL.
- kohya_ss / sd-scripts and ostris ai-toolkit on MPS: no 2026 evidence found either way in this session.
- PuLID, InstantID, IP-Adapter FaceID on Mac runtimes (Draw Things, mflux): not confirmed.
- Flux Kontext speed/memory on Mac: no data.

## 5. Video on Apple Silicon (Wan, LTX, Hunyuan, FramePack, Wan Animate, Wan2GP)

### Takeaway
Local video on an M4 Pro 24 GB is test-grade only: small models (Wan 2.1 1.3B, Wan 2.2 5B, SkyReels v2 1.3B) take tens of minutes per second of footage on base-M4 hardware, Wan 2.2 14B took 1 h 23 min for 2 seconds at 480p on an M1 Max 64 GB, and the fastest reported option (LTX-2.3 4-bit, 3.5 min for 5 s at 768×512) peaks at 18 GB and is specified for 32 GB. Wan Animate is not realistically feasible, and Wan2GP documents only NVIDIA/AMD GPUs.

### Cited Findings
- Wan 2.2 T2V 14B GGUF Q4_K_S, ComfyUI MPS, M1 Max 64 GB: 832×480, 33 frames (~2 s), 10+10 steps: 1 h 22 min 45 s (about 4 min per sampling step). — [Jutsu Studio (2026-10-20)](https://jutsustudio.com/blog/wan-2-2-mac/)
- Wan 2.2 T2V A14B Q4 on MLX (mlx-video), M5 Max 128 GB: 512×320, 81 frames, 10 steps: 10 min 25 s, 16.37 GiB peak; 768×512, 81 frames: 36 min 53 s; BF16 peaks at 41.48 GiB. — [Jutsu Studio](https://jutsustudio.com/blog/wan-2-2-mac/)
- "The MLX package says 24 GB is enough only for short, low-guidance tests"; 16 GB: TI2V-5B at small sizes; 32–64 GB: 14B at Q4/Q5, "an hour or more for about 2 seconds at 480p". — [Jutsu Studio](https://jutsustudio.com/blog/wan-2-2-mac/)
- Wan 2.2 Animate: 14B model is 34.55 GB in BF16, 11.5 GB at Q4_K_M before the text encoder; MLX ports do not support it; no Apple Silicon timings; recommendation is to render on an NVIDIA machine or via a cloud model and treat local runs as tests. — [Jutsu Studio](https://jutsustudio.com/blog/wan-2-2-mac/)
- Draw Things on a Mac mini M4 16 GB (article dated 2026-08-31): about 20–25 min per second of footage (24 frames) at 512×896 with SkyReels v2 I2V 1.3B 8-bit; 97 frames (~4 s) took over an hour, up to two; Wan 2.2 5B worked for text-to-video but image-to-video was not supported in Draw Things per the author; LTX-2, LTX-2.3, Hunyuan and Wan 2.1 14B were ruled out as impractically slow on 16 GB; FramePack has no official macOS support. — [note.com/stomyyy](https://note.com/stomyyy/n/n71d10a0be99a?hl=en)
- Turbo MLX on M1 Max 64 GB (2026-09-30): LTX-2.3 4-bit, 5 s clip with sound at 768×512: 3.5 min, 18 GB peak; 8-bit: 4 min, 37 GB peak; LTX-2.5 5 s 768×512: 3¾ min, 19 GB peak; LTX-2.5 10 s 1024×576 image-to-video: 13 min. Stated minimum RAM: 32 GB for LTX-2.3 4-bit and LTX-2.5, 64 GB for LTX-2.3 8-bit. — [turbo-mlx](https://github.com/rinste/turbo-mlx)
- sd.cpp on M5 Max 128 GB: MiniMax-H3 video, 22 frames at 864×480 with audio, 20 steps: about 2 min. — [sd.cpp issue #1990](https://github.com/leejet/stable-diffusion.cpp/issues/1990)
- sd.cpp lists Wan2.1/2.2, LTX-2.3/2.5, HunyuanVideo 1.5 and MiniMax-H3 as supported video models. — [stable-diffusion.cpp README](https://github.com/leejet/stable-diffusion.cpp)
- A generic guide claims 3–5 min per 5-second Wan 2.2 clip on "M2 Pro 16 GB" minimum spec; this is unmeasured and inconsistent with every measured figure above (via search summary). — [stevenvideo.com](https://www.stevenvideo.com/blog/wan-22-ai-video-tutorial)
- Wan2GP / WanGP (v20.00, 2026-11-12): README lists only NVIDIA (GTX 10XX and newer) and AMD (RDNA 2–4) GPUs; manual install uses CUDA wheels (cu128/cu130); no mention of Apple Silicon or MPS. "macOS" appears only in "one-click scripts for Windows (.bat) and Linux/macOS (.sh)". Features: "WanGP API", "MCP Interface: external agents can access to all WanGP features", and headless mode (`python wgp.py --process my_queue.zip`). — [Wan2GP README](https://github.com/deepbeepmeep/Wan2GP)

### Inferences
- Extrapolation for M4 Pro 24 GB: Wan 2.2 14B Q4 would be in the region of an hour or more for ~2 s at 480p (M1 Max-class speed) with almost no memory headroom once the UMT5 text encoder is loaded: not usable. Wan 2.2 5B / Wan 2.1 1.3B at ~480p should be a few times faster than the base-M4 16 GB figures (the M4 Pro has roughly 1.6–2× the GPU cores and no 9 GB ceiling), i.e. perhaps 5–12 min per second of footage: usable for a single test shot, not for production.
- LTX-2.3/2.5 at 4-bit is the only video family with single-digit-minute clips on M1 Max-class hardware, but an 18–19 GB peak against a stated 32 GB minimum means a 24 GB Mac would run it at the edge of swap. It might work with everything else closed; treat as experimental.
- Wan Animate / motion transfer: not feasible locally on this Mac in any useful sense (no MLX support, 14B model, extra pose/face preprocessors, MPS dtype limits).
- Wan2GP should be treated as a CUDA/AMD-only tool for a remote box; its `.sh` naming of macOS does not amount to MPS support. Its API/MCP interface is nonetheless relevant as a remote back end.

### Gaps
- No measured video timing on an M4 Pro 24 GB for any model.
- No Wan 2.2 TI2V-5B timing on Apple Silicon from a source naming a Pro/Max chip.
- HunyuanVideo and FramePack on Apple Silicon: no measured timings found (FramePack only noted as lacking official macOS support).
- Wan2GP GitHub issues were not searched for community MPS forks or macOS reports.
- Whether Draw Things now supports Wan 2.2 5B image-to-video and Wan lightning LoRAs was not confirmed.

## 6. Remote rendering driven from the Mac

### Takeaway
Three mature patterns exist: (a) ComfyUI on the GPU box with `--listen`, driven over its REST/WebSocket API across LAN or Tailscale; (b) Draw Things on the Mac with its Server Offload feature pointed at a self-hosted `gRPCServerCLI` (Linux CUDA Docker image or another Mac), or at Draw Things' own paid Cloud Compute; (c) WanGP's API/MCP/headless modes on an NVIDIA/AMD box. ComfyUI is the most general but unauthenticated and without API stability guarantees; Draw Things offload is the most seamless for a Mac-native UI.

### Cited Findings
- ComfyUI binds to localhost by default; `--listen 0.0.0.0 --port 8188` exposes it; REST and WebSocket share one port (`ws://<host>/ws?clientId=...`). The official self-hosting docs warn the raw API has no compatibility guarantee across releases. — [ComfyUI docs, self-hosting](https://docs.comfy.org/development/deploy/self-hosting.md); [ComfyUI server comms overview](https://docs.comfy.org/development/comfyui-server/comms_overview.md)
- ComfyUI has no authentication by default; exposing it needs a firewall or an authenticating reverse proxy; guides recommend Tailscale rather than port forwarding and advise against public exposure. — [dev.to, ComfyUI API tutorial 2026](https://dev.to/jovan_chan_9500711396d4e6/comfyui-api-tutorial-2026-automate-image-generation-3j2j); [dev.to, ComfyUI on Linux production setup](https://dev.to/jovan_chan_9500711396d4e6/comfyui-on-linux-production-setup-in-2026-systemd-caddy-and-remote-access-that-actually-works-1n53)
- Draw Things `gRPCServerCLI`: self-hostable server the app connects to through "Server-Offload" on your network; packaged for macOS (`gRPCServerCLI-macOS`) and CUDA Linux (Docker image `drawthingsai/draw-things-grpc-server-cli`); README lists RTX 20xx/30xx/40xx and says A100–H100 should work; RTX 20xx needs `--no-flash-attention`. — [draw-things-community README](https://raw.githubusercontent.com/drawthingsai/draw-things-community/main/README.md)
- The Docker image uses CUDA 12.4.1 (NVIDIA driver ≥ 550.54.15); building from source targets Ubuntu 22.04 with CUDA, Swift, Bazel and cuDNN (via search summary). — [Docker Hub: draw-things-grpc-server-cli](https://hub.docker.com/r/drawthingsai/draw-things-grpc-server-cli)
- New gRPC server Docker images ship with most Draw Things releases through Oct 2026 (e.g. v26.1023.0, v26.1014.0 with CUDA-side Qwen Image 2.1 improvements). — [draw-things-community releases](https://github.com/drawthingsai/draw-things-community/releases)
- Draw Things "Cloud Compute" offloads generation to servers Draw Things runs; tiers are Local Only, Free, Draw Things+; Bridge Mode to Cloud Compute supports bring-your-own LoRAs (via search summary of release notes). Draw Things+ is listed at $8.99/month by third parties citing the App Store. — [Draw Things downloads/release notes](https://drawthings.ai/downloads/); [promptquorum review](https://www.promptquorum.com/power-local-llm/draw-things-review); [bitdoze](https://www.bitdoze.com/ai-images-mac/)
- Draw Things local HTTP API server on port 7860 with Bridge Mode for requests from other devices, plus MCP tools. — [heyuan110 guide](https://www.heyuan110.com/posts/ai/2026-02-15-draw-things-ultimate-guide/)
- A ComfyUI custom node pack bridging to the Draw Things gRPC server exists (ComfyUI-DrawThings-gRPC; an official `drawthingsai/draw-things-comfyui` repo also appears in search results). — [RunComfy node listing](https://www.runcomfy.com/comfyui-nodes/ComfyUI-DrawThings-gRPC)
- WanGP exposes an API ("add generative capabilities to your own apps"), an MCP interface with an OAuth setup guide, and a headless queue mode; the README does not document remote job submission details. — [Wan2GP README](https://github.com/deepbeepmeep/Wan2GP)

### Inferences
- For a custom Mac desktop/web "studio" front end, the ComfyUI API is the practical common denominator: every model in this document has a ComfyUI workflow on CUDA, workflows are JSON, and the WebSocket gives progress events. Costs: pin the ComfyUI version (no API stability promise), keep it on Tailscale/LAN only (no auth), and handle model/custom-node management on the server.
- Draw Things Server Offload is the lowest-effort route if the operator is happy using the Draw Things UI on the Mac; the constraint is that the server speaks Draw Things' own model format and gRPC protocol (not a generic API), and the README's GPU list stops at RTX 40xx.
- A hybrid is natural for this project: local Mac for stills with small models (section 7), remote box or cloud for Qwen Image Edit 20B, FLUX.2 dev, LoRA training of larger models and all video.

### Gaps
- SwarmUI as a Mac front end to remote ComfyUI back ends: no source found in this session.
- RTX 50-series support in `gRPCServerCLI`: not stated in the README text fetched.
- WanGP API endpoint details, auth model and stability: not documented on the README.
- Draw Things Cloud Compute limits, which models it serves, and exact Draw Things+ pricing from the primary pricing page: not verified.

## 7. Bottom line for M4 Pro 24 GB

### Takeaway
Use Draw Things as the primary runtime (with mflux as the scriptable alternative) and standardise on FLUX.2 klein 4B, Z-Image Turbo and an SDXL fine-tune; expect roughly 0.5–2.5 minutes per portrait still. Do not attempt FLUX.2 dev, 20B Qwen models at high precision, Wan 14B/Animate, or large-model LoRA training locally. Whether local beats per-image APIs is then a throughput-and-convenience question, not a capability one: the Mac can produce usable character stills, slowly.

### Cited Findings
- FLUX.2 klein 4B: ~20–27 s per 1024² image at 4 steps on M4 Pro 64 GB (mflux); Apache 2.0; multi-reference editing supported; 8.6 GB loaded at 8-bit; ~15 GB download in mflux (4.6 GB for a 4-bit app build). — [mflux FLUX.2 README](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/flux2/README.md); [turbo-mlx](https://github.com/rinste/turbo-mlx)
- Z-Image Turbo: ~60–80 s per 1024² image at 9 steps on M4 Pro 24 GB (ComfyUI, community range); ~4 GiB loaded at 6-bit in Draw Things; 5.9 GB (4-bit) or 11 GB (8-bit) download; Apache 2.0; LoRA training supported in Draw Things CLI and mflux. — [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/); [Draw Things Z Image post](https://releases.drawthings.ai/p/quantify-z-image-turbo-efficiency); [turbo-mlx](https://github.com/rinste/turbo-mlx); [draw-things-community releases](https://github.com/drawthingsai/draw-things-community/releases)
- SDXL: ~20–40 s per 1024² image at 25 steps on M4 Pro 24 GB (ComfyUI, community range); LoRA training documented in Draw Things at ~12 GB (512 px) to ~20 GB (768 px). — [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/); [Draw Things wiki](https://wiki.drawthings.ai/wiki/LoRA_Training)
- FLUX.2 [dev] build is 34.8 GB and is estimated not to fit 24 GB; Qwen-Image 2512 / Edit 2511 specify 32 GB minimum in an MLX app with 21–33 GB peaks. — [ModelFit](https://modelfit.io/guides/local-image-generation-mac/); [turbo-mlx](https://github.com/rinste/turbo-mlx)
- Disk: checkpoints are commonly 20–40 GB each unquantised; quantised Flux.1 files 7–13 GB; klein 4B ~15 GB, klein 9B ~32 GB, Qwen-Image Edit 2511 ~29 GB, LTX-2.3 4-bit 28.5 GB. — [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/); [mflux FLUX.2 README](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/flux2/README.md); [turbo-mlx](https://github.com/rinste/turbo-mlx)
- Apple Silicon is estimated at roughly 3–5× slower than an RTX 4090 and 2–3× slower than an RTX 4070 for image generation (article's estimate, not a benchmark). — [heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/)

### Inferences
(Recommendations and extrapolations.)
- Recommended runtime: Draw Things app plus `draw-things-cli` for batch work and LoRA training; mflux as a second tool where a Python/CLI pipeline or FLUX.2 multi-reference editing is wanted. Avoid sd.cpp-on-Metal and DiffusionBee. Use ComfyUI locally only if a specific workflow needs it, and then only with GGUF weights.
- Recommended models and expected time per 1024×1536 portrait on M4 Pro 24 GB (extrapolated; see section 3):
  1. FLUX.2 klein 4B (6–8 bit, 4 steps): about 35–60 s. Fast drafts plus multi-reference character edits. Apache 2.0.
  2. Z-Image Turbo (6–8 bit, 8–9 steps): about 90–150 s. Photoreal portraits; train the character LoRA here. Apache 2.0.
  3. SDXL photoreal fine-tune (25 steps, ~832×1216): about 20–40 s. Largest LoRA/ControlNet ecosystem, cheapest to train locally.
  Optional fourth: Qwen-Image-2.1 (7.1B, 4-bit) at roughly 2.5–4 min, if its quality is needed.
- Throughput implication: at ~1–2 min per image the Mac yields roughly 30–60 candidate stills per hour while being largely unusable for other heavy work; a remote RTX 4090-class box would be several times faster. Local generation is therefore best for iteration and low-volume production; high-volume batches, 20B edit models, LoRA training of larger bases and all video belong on a remote GPU or an API.
- Do not attempt locally: FLUX.2 [dev]; Qwen Image / Qwen Image Edit 20B at 8-bit or in MLX without aggressive quantisation; Flux.1 dev at Q8/fp16; Wan 2.2 14B; Wan Animate; LTX-2.3 8-bit; LoRA training for klein 9B, Qwen 20B or Flux.1 dev; any fp8 safetensors under ComfyUI MPS; Z-Image through sd.cpp Metal without checking for blank output.
- Disk budget for the recommended set (estimate): Z-Image Turbo 6–12 GB, FLUX.2 klein 4B 5–15 GB, SDXL checkpoint about 7 GB plus VAE/LoRAs, optional Qwen-Image-2.1 or a 6-bit Qwen Edit build 10–20 GB: plan about 40–60 GB, or 80–100 GB if LoRA training checkpoints and one video model are added.

### Gaps
- Per-image cloud API pricing was outside this note's scope, so no break-even calculation is given.
- No end-to-end measurement on the actual machine exists; a 15-minute local test (Draw Things, klein 4B and Z-Image Turbo at 1024×1536, median of 5 runs after warm-up, watching memory pressure) would replace every extrapolation in this section.
- Which M4 Pro variant the user has (16-core or 20-core GPU) is unknown and shifts all estimates by about 20%.
- Relative image quality of 6-bit/4-bit local builds versus hosted full-precision models for face consistency was not assessed by any source found.
