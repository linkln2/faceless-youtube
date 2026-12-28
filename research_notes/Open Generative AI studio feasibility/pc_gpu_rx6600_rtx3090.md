# PC GPU feasibility for local generative AI: RX 6600 8 GB (existing) vs used RTX 3090 24 GB (planned)

Research date: 2026-11-19. All figures are dated in-line. "Measured/reported" means a source states the number; "extrapolated" means I derived it. Many late-2026 price and benchmark pages are SEO/affiliate-style blogs or automated trackers; where a number rests on one of those it is flagged. Where a figure came from a search-result snippet and I did not open the page, it is marked "(snippet)". No installs, downloads or purchases were made.

## 1. CPU sanity check: does an "Intel Core i5-14100K" exist, and what do the real candidates imply?

### Takeaway
No "i5-14100K" turned up anywhere: Intel's spec pages list a Core i3-14100 / 14100F / 14100T (4 cores) and a Core i5-14600K / KF, and a search for "i5-14100" returned nothing. The owner must read the exact model from Task Manager or the BIOS, because the three plausible candidates differ in core count (4 vs 10 vs 14), in whether the 13th/14th-gen instability issue applies (only the 14600K class), and in PSU headroom. None of them is a meaningful bottleneck for GPU diffusion.

### Cited Findings
- Intel lists a Core i3-14100 (12M cache, up to 4.70 GHz, Intel 7), with DDR4 support up to 3200 MT/s — [Intel SKU 236774](https://www.intel.com/content/www/us/en/products/sku/236774/specifications.html)
- The i3-14100 is 4 P-cores / 8 threads; retail listings describe it the same way — [Memory Express](https://www.memoryexpress.com/Products/MX00128914)
- The i3-14100 supports PCIe 5.0 on the 16-lane CPU link, DDR4-3200 and DDR5-4800, 60 W base power — [Chipversus](https://chipversus.com/hardware/cpu/core-i3-14100); Intel's page for the sibling i3-14100F shows PCIe 5.0 and 4.0 configurations — [Intel SKU 236786](https://www.intel.com/content/www/us/en/products/sku/236786/specifications.html)
- A web search for "i5-14100" specifications returned only i3-14100-family results and nothing for an i5-14100 (search run 2026-11-19) — [Intel SKU 236774](https://www.intel.com/content/www/us/en/products/sku/236774/specifications.html)
- Core i5-14400: 10 cores (6P+4E) / 16 threads, up to 4.7 GHz — [Memory Express](https://www.memoryexpress.com/Products/MX00128917); 65 W base, 148 W maximum turbo power, DDR4 or DDR5 up to 192 GB — [Sportskeeda](https://sportskeeda.com/gaming-tech/intel-core-i5-14400-specs-availability-price)
- Core i5-14600K: 14 cores (6P+8E) / 20 threads, up to 5.3 GHz — [Memory Express](https://www.memoryexpress.com/Products/MX00127136); Intel lists DDR4 up to 3200 MT/s; base power 125 W and maximum turbo power 181 W; PCIe 5.0/4.0 — [Intel SKU 236799](https://www.intel.com/content/www/us/en/products/sku/236799/specifications.html)
- Intel's list of products NOT affected by the Vmin Shift instability includes "13th and 14th Gen i5 (non-K) & i3 desktop processors" — so i3-14100/F and i5-14400 are outside the affected group — [Intel community post](https://community.intel.com/t5/Processors/Intel-Core-13-14th-Gen-Instability-Update-Future-Products/m-p/1627440)
- Early Intel guidance on the instability focused on unlocked K/KF/KS desktop parts, explicitly including the Core i5-14600K and KF alongside i7-14700K/KF and i9-14900K/KF/KS — [Igor's Lab](https://www.igorslab.de/en/intels-official-notes-on-intels-core-13th-and-14th-gen-kkfks-instability-reports-june-2024/)
- Intel's root cause: a clock tree circuit in the IA core that is vulnerable to reliability aging under elevated voltage and temperature — [Intel root-cause post](https://community.intel.com/t5/Blogs/Tech-Innovation/Client/Intel-Core-13th-and-14th-Gen-Desktop-Instability-Root-Cause/post/1633944)
- Intel's support article on Vmin Shift Instability was last reviewed 2025-12-12; guidance is latest BIOS plus Intel Default Settings — [Intel article 000102331](https://www.intel.com/content/www/us/en/support/articles/000102331.html)
- Microcode 0x12F (released 2025-05-01) supplements 0x12B; Intel says it does not change performance and does not alter the root-cause determination — [Neowin](https://www.neowin.net/news/intel-says-latest-13th14th-gen-cpu-instability-bug-firmware-does-not-impact-performance/)
- Arrow Lake / Lunar Lake and 13th/14th-gen mobile parts are unaffected; the issue is confined to 13th/14th-gen desktop — [Tom's Hardware](https://www.tomshardware.com/pc-components/cpus/intel-arrow-lake-and-lunar-lake-cpus-are-unaffected-by-crashing-issues-vmin-shift-instability-issue-only-impacts-13th-and-14th-gen-cpus?rand=12330)

### Inferences
- Most likely real identities: **i3-14100 / i3-14100F** (the "14100" digits match; no K version exists in the results), or a mis-remembered **i5-14400** or **i5-14600K**. All three sit on LGA1700 and all three run on DDR4 boards, consistent with the owner's "DDR4".
- PCIe: every candidate gives the GPU slot a PCIe 5.0-capable x16 link from the CPU. An RTX 3090 is a PCIe 4.0 card, so the link is not a constraint. NVMe speed depends on the board's M.2 slot (CPU-attached Gen4 x4 on most LGA1700 boards) — check the board manual.
- DDR4 vs DDR5 is fixed by the motherboard, not the CPU. A DDR4 board means the 64 GB upgrade must be DDR4, which is the generation whose prices rose fastest in 2026 (see section 7).
- CPU bottleneck: diffusion sampling is GPU-bound. A 4-core i3 mainly costs time in model loading, CPU-side text encoding when the encoder is offloaded, video encode/interpolation and dataset preprocessing for LoRA training. It does not change it/s materially. Not benchmarked in any source found.
- PSU sizing worst case: 350 W GPU + 181 W CPU (14600K turbo) + ~75 W rest ≈ 600 W sustained; with an i3-14100 it is closer to 350 + 60–110 + 75 ≈ 500 W. An 850 W unit covers both on paper (see section 6 for transients).
- Non-F candidates have an iGPU. Driving the monitor from the iGPU would leave the full 24 GB of the 3090 free for models. Not sourced; standard practice.
- If the chip is a 14600K: confirm the BIOS carries microcode 0x12B/0x12F and Intel Default Settings before running long, hot GPU jobs. If it is an i3 or a non-K i5, the issue does not apply.

### Gaps
- I did not find an Intel page enumerating every 14th-gen SKU, so "i5-14100K does not exist" rests on absence from Intel's SKU pages and search results, not on an explicit Intel statement.
- Intel's warranty extension for affected CPUs was not verified in this session.
- No source measured diffusion speed on a 3090 paired with a 4-core i3 specifically.

## 2. RX 6600 (Navi 23, gfx1032, 8 GB): which software stacks actually support it, on Linux and Windows?

### Takeaway
The RX 6600 is absent from every official AMD ROCm support matrix I could open (Linux and Windows list RX 7000/9000 and PRO cards only). It runs only through unofficial or community paths — the `HSA_OVERRIDE_GFX_VERSION=10.3.0` trick on Linux, ZLUDA, or TheRock's per-architecture wheels that now publish a gfx1032 build — and I found no dated 2026 benchmark for this exact card on any of them.

### Cited Findings
**ROCm on Linux**
- AMD's "ROCm on Radeon" Linux compatibility page (shown as ROCm 7.2.1 under the docs' "latest" tag, fetched 2026-11-19) lists RX 9060/9060 XT/9070/9070 XT/9070 GRE, RX 7900 XTX/XT/GRE, RX 7800 XT, RX 7700/7700 XT, Radeon PRO W7900/W7800/W7700 and AI PRO R9600/R9700 variants. No RX 6000 card is listed — [AMD ROCm Linux matrix](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/native_linux/native_linux_compatibility.html)
- A community install guide maps the RX 6600 family to gfx1032 under ROCm/TheRock, says ZLUDA is needed for gfx101x/gfx900/gfx803, and states that ROCm/TheRock is faster and uses less VRAM than ZLUDA — [CS1o Stable-Diffusion-Info wiki](https://github.com/CS1o/Stable-Diffusion-Info/wiki/Webui-Installation-Guides)
- A 2026 troubleshooting guide says the RX 6600 (gfx1032) needs `HSA_OVERRIDE_GFX_VERSION=10.3.0` because ROCm ships no library build for that exact architecture, and reports that on gfx1031/gfx1032 cards ROCm 6.4.3 and later have shipped builds where the override loads a model and then segfaults on the first prompt (context: Ollama, not ComfyUI; attribution from snippet) — [runaihome](https://runaihome.com/blog/amd-gpu-not-detected-rocm-hsa-override-fix-2026/)
- A ROCm GitHub issue reports the 10.3.0 override "still doesn't work" and only pegs the GPU clock (date and ROCm version unclear) — [ROCm issue 2527](https://github.com/ROCm/ROCm/issues/2527)
- March 2025: a Reddit user reported ComfyUI working on an RX 6600 after exporting `HSA_OVERRIDE_GFX_VERSION=10.3.0` (pre-ROCm 7) — [r/comfyui](https://redlib.reallyaweso.me/r/comfyui/s/SdKC4G5fOv)
- February 2026: a blog documents Ollama running on mixed RX 7700 XT + RX 6600 under ROCm, showing the card is still being used for compute in 2026 (LLM, not diffusion) — [tkamucheka](https://tkamucheka.github.io/2026/02/08/ollama-dual-rocm-gpu)
- AMD's own ComfyUI-on-Linux guide targets RX 9000 and RDNA 3 cards, lists 8 GB as the minimum VRAM for RX 7000-series, and quotes SDXL 1024×1024, 20 steps at about 5.2 s on its own (RX 9000) hardware — [AMD ROCm blog](https://rocm.blogs.amd.com/artificial-intelligence/comfyui-radeon-9000/README.html)

**ROCm / PyTorch on Windows**
- AMD's first Windows PyTorch support arrived as a ROCm 6.4.4 preview (September 2025) covering RX 9000 (RDNA 4), RX 7000 (RDNA 3) and Ryzen AI 300 / AI Max APUs — [Wccftech](https://wccftech.com/amd-rocm-6-4-4-pytorch-support-windows-radeon-9000-radeon-7000-gpus-ryzen-ai-apus/amp/)
- AMD's Windows compatibility page (ROCm 7.2.1, PyTorch 2.9, Python 3.12, Windows 11; fetched 2026-11-19) lists RX 9070/9070 XT, AI PRO R9700, RX 9060 XT, RX 7900 XTX, PRO W7900 (and Dual Slot), RX 7700. No RX 6000 card. The page also says the entire ROCm stack is not yet supported on Windows and FP8 is RDNA 4 only — [AMD ROCm Windows matrix](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html)
- The ROCm 7.10.0 preview matrix lists Windows 11 25H2 for RX 7900 XTX/XT/GRE, 7800 XT and 7700 XT and says previews support only some Instinct, Radeon and Ryzen parts — [ROCm 7.10.0 preview matrix](https://rocm.docs.amd.com/en/7.10.0-preview/compatibility/compatibility-matrix.html)
- TheRock (AMD's open ROCm build system) publishes Windows PyTorch wheels per GPU architecture, and the Wan2GP AMD guide's table includes the row "RDNA 2 | gfx1032 | RX 6650 XT, RX 6600 XT, RX 6600", installed from `https://stable.repo.amd.com/rocm/whl-next/` with a version string of "PyTorch: 2.13.0+rocm10.0.0" — [Wan2GP AMD-INSTALLATION.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/AMD-INSTALLATION.md)
- The same guide warns: "On RDNA 2 and older, PyTorch has no flash attention kernel, so attention runs noticeably slower than on RDNA 3 and newer." — [Wan2GP AMD-INSTALLATION.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/AMD-INSTALLATION.md)
- A Level1Techs proof-of-concept ran native ROCm on Windows 11 on an RX 6750 XT (RDNA 2) and states other RDNA 2 cards (6600 / 6600 XT / 6700 XT) were "not yet tested" and may need 10.3.0 vs 10.3.1 or a rocBLAS rebuild — [Level1Techs](https://forum.level1techs.com/t/guide-poc-native-vllm-rocm-7-15-on-windows-11-for-amd-rx-6750-xt-rdna2-no-wsl2-54-2-tok-s/253889)
- October 2025: AMD moved Radeon RX 5000 and 6000 series to "maintenance mode" for drivers, with new game support listed only for RX 7000/9000 — [PCWorld](https://www.pcworld.com/article/2958799/radeon-6000-gpus-were-brand-new-3-years-ago-amds-already-dropping-support.html)

**ZLUDA, DirectML, Amuse, Vulkan**
- ZLUDA's documentation says it supports Radeon RX 5000 series and newer; its standard Windows build has no machine-learning support, so PyTorch apps need a different build — [ZLUDA docs](https://zluda.readthedocs.io/latest/print.html)
- August 2024: a user with an RX 6600 XT (same gfx1032 silicon family, 8 GB) reported generating SD 1.5, SDXL, Flux and SD3 images through comfyui-zluda, with no timings — [r/FluxAI](https://lr.sudovanilla.org/r/FluxAI/comments/1eztuch/flux_on_amd_gpus_rdna3_wzluda)
- An RX 6700 XT (12 GB) user reported about 3.7 s/it for an SDXL model under ZLUDA and compared it with ROCm on Linux as "about 3X slower" (two search summaries disagreed on which side was slower) — [lshqqytiger discussion 408](https://github.com/lshqqytiger/stable-diffusion-webui-amdgpu/discussions/408)
- Flux under ZLUDA on RDNA 2 was reported as very slow in August 2024: 10–20 s/it on an RX 6800 XT and 12.5 s/it on an RX 6900 XT, versus about 1.3–2 s/it on RDNA 3 — [r/FluxAI](https://lr.sudovanilla.org/r/FluxAI/comments/1eztuch/flux_on_amd_gpus_rdna3_wzluda)
- Tom's Hardware's 45-GPU Stable Diffusion benchmark reported that the 8 GB RX 6650 XT, 6600 XT and 6600 failed to render a single image in its SDXL test (older tooling; taken from the forum thread summary, the article body would not load) — [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/stable-diffusion-benchmarks)
- ZLUDA was reported failing on newer AMD hardware for Wan: on a Radeon 8060S it detected the GPU but failed once computation began, and the author switched to TheRock's native wheel — [lilting.ch](https://lilting.ch/en/articles/radeon-8060s-rocm-fastwan-wan-i2v)
- DirectML is in maintenance mode / sustained engineering: Microsoft says it remains supported but new feature development moved to Windows ML — [DirectML README mirror](https://theresanaiforthat.com/company/microsoft/repository/DirectML/); [ONNX Runtime docs commit](https://app.semanticdiff.com/gh/microsoft/onnxruntime/commit/d6123fb9a4805b31ab060edc764b7a070abcc56c)
- AMD's Amuse 3.0 announcement (April 2025) benchmarks RX 9070 XT, 7900 XTX/XT/GRE, 7800 XT and Ryzen AI Max+ systems; no RX 6000 card appears in its table — [AMD blog](https://www.amd.com/en/blogs/2025/experience-amd-optimized-models-and-video-diffusio.html)
- stable-diffusion.cpp (Vulkan): an issue reports SDXL on an 8 GB RX 6600 nearly fills VRAM during UNet compute, forcing VAE decode into fragmented slices; no timings given — [sd.cpp issue 761](https://github.com/leejet/stable-diffusion.cpp/issues/761)
- stable-diffusion.cpp added Z-Image support in December 2025; a Vulkan example uses a Z-Image Turbo Q3_K_M GGUF at 1024×1024, 8 steps with `--offload-to-cpu`, no timing — [sd.cpp PR 1020](https://github.com/leejet/stable-diffusion.cpp/pull/1020)
- Lower bound from an older 8 GB Radeon: Flux schnell via sd.cpp Vulkan on an RX 580 8 GB took about 838 s of sampling for 4 steps at 1024×1024 (about 14 minutes per image) and needed `--vae-tiling` — [dev.to / aivisionslab](https://dev.to/aivisionslab/running-flux-schnell-12b-llms-on-a-legacy-amd-rx-580-8gb-via-native-vulkan-full-1aa8)
- City96-style Flux GGUFs reportedly fail to load in stable-diffusion.cpp (`new_sd_ctx_t failed`); the leejet-hosted GGUFs load — [Hugging Face forum](https://discuss.huggingface.co/t/flux-1-schnell-on-8gb-vram-amd-no-cuda-the-gguf-format-mismatch-that-wastes-hours/177010)

### Inferences
- "AMD is supported" does not transfer to this card. Official support is RDNA 3/4 only. RX 6600 support is community-grade on every path, on a card whose drivers are in maintenance mode.
- Three realistic routes, in decreasing order of expected usefulness (not verified on this card in 2026):
  1. Windows + TheRock gfx1032 wheel (the route Wan2GP now documents).
  2. Linux + PyTorch-ROCm with `HSA_OVERRIDE_GFX_VERSION=10.3.0`, with a known risk that newer ROCm builds segfault with the override, so an older pinned ROCm/PyTorch may be needed.
  3. ComfyUI-ZLUDA on Windows.
- stable-diffusion.cpp Vulkan is the vendor-neutral fallback that needs no ROCm at all, but it is the slowest.
- Expected speed class (extrapolated, not measured on an RX 6600): SD 1.5 at 512² is comfortable; SDXL at 1024² is workable but tight, likely tens of seconds to a couple of minutes per image depending on path; Flux/Z-Image-class 6–12B models only as low-bit GGUF with CPU offload, likely minutes per image on ZLUDA/Vulkan given the 10–20 s/it reported on far faster RDNA 2 cards.
- A version conflict is unresolved: AMD's docs "latest" tag shows ROCm 7.2.1, while Wan2GP's guide installs wheels labelled "+rocm10.0.0" from a "whl-next" index. These may be different release trains (stable docs vs TheRock next-gen builds). I could not confirm.

### Gaps
- No dated 2026 benchmark for an RX 6600 on SD 1.5 / SDXL / Flux GGUF / Z-Image Turbo was found on any stack. Every speed above is from a different card or from 2024–2025.
- No test of the TheRock gfx1032 Windows wheel on an actual RX 6600 was found; the Wan2GP table lists the architecture but earlier copies of that guide said listed parts were not necessarily tested.
- AMD HIP SDK support list for RX 6600 was not retrieved.
- Amuse's current minimum-GPU requirements and whether it runs on RX 6600 were not confirmed.
- torch-directml's current status was not confirmed; ncnn and KoboldCpp image generation on this card were not researched.

## 3. RX 6600: Wan2GP, video generation in 8 GB, and the verdict

### Takeaway
Wan2GP now says it runs on RDNA 2 and publishes a gfx1032 install path, but that is a recent, Windows-only, attention-slowed path with no reported RX 6600 results. Independent 2025 testing found Radeon cards impractical for Wan 2.2 14B at 480p and up, so the RX 6600 box should be treated as an SD 1.5/SDXL image machine, not a video machine.

### Cited Findings
- Wan2GP's README says it runs on "RDNA 4, 3, 3.5, and 2 hardware" and points to an AMD installation guide; it says select models run "with as little as 4 GB of VRAM" and supports "GTX 10XX, RTX 20XX, and newer cards". Latest changelog entry: WanGP v20.00 dated 2026-11-12 — [Wan2GP README](https://github.com/deepbeepmeep/Wan2GP)
- The Wan2GP AMD guide covers Windows 10/11 only with "the official ROCm PyTorch wheels built by TheRock", Python 3.12; it does not mention ZLUDA or Linux; RX 6600 is listed under gfx1032; RDNA 2 lacks the flash-attention kernel so attention is "noticeably slower"; its only memory advice is to lower resolution or pick a lower-VRAM memory profile — [Wan2GP AMD-INSTALLATION.md](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/AMD-INSTALLATION.md)
- Older mirrored copies of the same guide covered only RDNA 3 / 3.5 and summarised "Radeon RX 7900 GOOD, RX 9700 BAD, RX 6800 BAD", so RDNA 2 support is a later addition — [Hugging Face mirror](https://huggingface.co/vidfom/wan2gp/blob/main/docs/AMD-INSTALLATION.md)
- Wan2GP's README lists Wan 2.1/2.2 and derivatives, LTX-2/2.3/2.5, Hunyuan Video 1/1.5, LongCat, Kandinsky and image models including Flux 1/2, Qwen Image and Z-Image; it gives no minutes-per-clip figures for specific GPUs — [Wan2GP README](https://github.com/deepbeepmeep/Wan2GP)
- Chimolog's 40-GPU Wan 2.2 benchmark (published 2025-08-10, updated 2025-08-28; Kijai wrapper, Wan 2.2 I2V A14B GGUF Q6_K, lightx2v, 8 steps, 81 frames, 128 GB RAM) found: Radeon cards were not practical at 480p or 720p; the RX 7900 XTX was the best Radeon at 360p, close to an RTX 5060 Ti; 8 GB cards could only run 480p on RTX 50-series hardware; 720p was not possible on any card with 12 GB or less; only 11 of 40 cards completed 720p; older GeForce/Radeon needed 10+ minutes for a 5 s 480p clip — [Chimolog](https://chimolog.co/?p=108958)
- NVIDIA 8 GB bound (measured, one author): an RTX 4060 8 GB generated a Wan 2.2 I2V clip in 111 s using the 14B "Rapid" distilled model at 4 steps with `--lowvram`, swapping a 22 GB model through system RAM — [lilting.ch](https://lilting.ch/en/articles/wan22-comfyui-rtx4060-i2v)
- NVIDIA 8 GB bound (measured): FramePack F1 on an RTX 4060 Laptop 8 GB took about 56 minutes for a 5 s clip, with system RAM, not VRAM, the limiting factor — [lilting.ch](https://lilting.ch/en/articles/local-long-video-fastwan-framepack-rocm)
- Wan 2.2 TI2V-5B at FP8 needs about 6 GB at 480p and about 8 GB at 720p (guide figure) — [wan27.org](https://wan27.org/blog/wan-2-2-requirements-guide)
- An RTX 4060 8 GB is quoted at about 4–6 minutes for a 5 s 480p clip with the 1.3B model (guide figure, method unstated) — [runaihome](https://runaihome.com/blog/wan-video-local-ai-gpu-guide-2026/)
- Wan 2.2 14B with GGUF Q3/Q4 and T5 offload is quoted at about 6–8 GB VRAM at 480p; AnimateDiff on the 8 GB tier at 512×512, 8–16 frames is quoted at 15–20 minutes (author's table, unsourced; updated 2026-08-18) — [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)

### Inferences
- Bound on expectations: even on NVIDIA with CUDA, flash attention and mature offloading, 8 GB yields roughly 2–6 minutes per 5 s 480p clip with distilled/small models and up to an hour with FramePack. The RX 6600 is slower silicon than an RTX 4060 for compute, lacks flash attention under ROCm, and has less mature offload paths. Expect a multiple of those times if it runs at all (extrapolation).
- Plausible-but-unproven candidates on the RX 6600 via Wan2GP: Wan 2.1 1.3B at 480p and Wan 2.2 5B / LTX distilled at low resolution. Wan 14B GGUF with heavy offload needs a ~22 GB model streamed through 32 GB system RAM on an untested AMD path — treat as not workable.
- Verdict: worth at most a short, time-boxed experiment (an evening) for SD 1.5/SDXL images through ComfyUI-ZLUDA or the TheRock wheel. Not worth setup effort for Wan-class video. The box is effectively limited to SD 1.5/SDXL-class images.

### Gaps
- No user report of Wan2GP running on an RX 6600 or any 8 GB RDNA 2 card was found (issues tracker not searched exhaustively).
- No LTX or Wan 5B timing on any 8 GB Radeon was found.
- Storage needs per model were not sourced; system RAM evidence is in section 5.

## 4. RTX 3090 24 GB: what it runs in late 2026 and how fast

### Takeaway
A 3090 runs the whole current open stack (Flux.1, Z-Image, Qwen Image, Wan 2.1/2.2 14B with GGUF/fp8 and 4–8-step LoRAs, Wan Animate, LTX-2.x, HunyuanVideo 1.5) and can train image LoRAs. Reported times cluster around 15–26 s per Flux.1-dev image and single-digit minutes per 5 s 480p Wan clip with speed LoRAs, rising to roughly 13–19+ minutes at 720p without them. Most 3090-specific numbers come from weak secondary sources, so treat them as ranges.

### Cited Findings
**Video**
- Chimolog (measured, Aug 2025; Wan 2.2 I2V A14B Q6_K, lightx2v, 8 steps as 2+2+4, 81 frames): at 720p (1280×704) the RTX 5060 Ti 16 GB is "roughly on par with RTX 3090"; RTX 4090 at 480p (800×448) about 1.5 minutes per 5 s clip; RTX 5090 at 480p just over 1 minute and at 720p under 3 minutes; RTX 5080 at 480p almost 2 minutes; RTX 5070 Ti about 1.6–1.7× the speed of a 5060 Ti — [Chimolog](https://chimolog.co/?p=108958)
- Wan 2.1 on a 3090: a 40-step 720p output "can take up to or over 50 minutes"; with the 4-step lightx2v method "around 5 minutes" — [rentry wan21kguide](https://rentry.co/wan21kguide)
- May 2025 Reddit report, Wan 2.1 I2V 14B on a 3090 with no speed LoRA: about 1,080 s (18 minutes) at 720p for both GGUF and safetensors, about 980 s at 480p — [r/StableDiffusion](https://reddit.birdcat.cafe/r/StableDiffusion/comments/1ktqnsr/real_slow_generations_using_wan21_i2v_720_or_480)
- A 2026 guide table lists RTX 3090, Wan 2.2 14B, 5 s at 720p: about 13 minutes (int8) and about 19 minutes (FP16); speed-LoRA use not stated and the page has inconsistencies — [dev.to / runaihome](https://dev.to/jovan_chan_9500711396d4e6/wan-21-22-and-27-for-local-ai-video-generation-which-gpu-can-actually-run-it-2026-guide-12ka)
- Scaling rule from a guide updated 2026-08-18: add 40–50% to RTX 4090 times; example Wan 14B about 6 minutes on a 4090 and about 9 minutes on a 3090 (estimate, not a measurement; the same page elsewhere says the 4090 is 40–70% faster) — [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)
- VRAM for Wan 2.2 14B: full FP16 with T5 on GPU is 50 GB+; GGUF Q5 about 11–16 GB — [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)
- RunPod's guide puts 16–24 GB cards (RTX 3090, RTX 4080) at 14B models at 480p and suggests a 4090 for 720p — [RunPod](https://www.runpod.io/articles/guides/comfyui-wan-2-2)
- Wan 2.2 Animate 14B: a community figure of about 7 s per frame at 640×480 on a 3090, i.e. roughly 9–10 minutes for an 81-frame (5 s) clip (snippet; original benchmark not located) — [wan27.org](https://wan27.org/blog/wan-2-2-requirements-guide)
- Wan 2.2 Animate 14B "requires 16GB VRAM minimum but performs best with 24GB"; 6–8 minutes per clip on RTX 3090 or 4090 hardware (guide claim, settings unstated) — [Apatero](https://apatero.com/blog/wan22-animate-14b-character-animation-guide-2025)
- LTX-2.3 distilled via Wan2GP (int8) on a 3090: about 72 s for a 5 s 720p clip; LTX-2.0 about 180 s on the same card with Wan2GP profile 4 — [LoreMotion](https://loremotion.pages.dev/blog/ltx-video-2-3-vs-ltx-2)
- The same site lists Wan 2.1 14B bf16 at about 110 s for 5 s 720p on a 3090, which conflicts with every other Wan 14B figure above unless a step-distilled setup was used — [LoreMotion](https://loremotion.pages.dev/blog/ltx-video-2-3-vs-wan-2-1); contradicted by [r/StableDiffusion](https://reddit.birdcat.cafe/r/StableDiffusion/comments/1ktqnsr/real_slow_generations_using_wan21_i2v_720_or_480)
- LTX-2.3 memory: FP8 at 720p about 16 GB, Q4 GGUF at 960×544 about 10 GB, 4K FP16 about 44 GB (official 4K spec 32 GB) — [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/); another source says LTX-2.3 needs a 32 GB RTX 5090 — [Magic Hour](https://magichour.ai/blog/ltx-2-3-vs-wan-2-2)
- HunyuanVideo 1.5 (8.3B): about 14 GB with offloading — [Magic Hour](https://magichour.ai/blog/ltx-2-3-vs-wan-2-2); about 24 GB standard, and about 75 s for a distilled 720p ~5 s clip on an RTX 4090 (author table, unsourced) — [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)
- Original HunyuanVideo (13B) at Q4 took about 240 s for a 5 s clip on a 3090 — [LoreMotion](https://loremotion.pages.dev/blog/ltx-video-2-3-vs-hunyuanvideo)

**Images**
- Flux.1 dev on a 3090 at 1024×1024, 20 steps: 0.82 it/s, 24.39 s per image (hosting-company benchmark; precision not stated) — [GigaGPU](https://gigagpu.com/flux-1-on-rtx-3090-benchmark/)
- Flux.1 dev FP8 on a 3090: estimated about 14–18 s, derived from community reports rather than measured; reference RTX 5090 at 5.46 s (3.66 it/s) from the ComfyUI benchmark discussion — [runaihome](https://runaihome.com/blog/flux-vs-sdxl-vs-sd15-cost-per-image-2026/)
- Z-Image Turbo on a 3090: about 10 s per 1024×1024 image at 8 steps (install-guide table, conditions unclear) — [Codersera](https://codersera.com/blog/z-image-turbo-install-guide-and-flux-vs-dall-e-comparison/amp/)

**LoRA training**
- Z-Image Turbo LoRA: about one hour on an RTX 3090 versus about 40 minutes on a 4090 (single blog, November 2025) — [stablediffusiontutorials](https://www.stablediffusiontutorials.com/2025/11/z-image-turbo-lora-training.html)
- ai-toolkit ships 24 GB example configs for Flux, with a 3090-class 24 GB card as its reference hardware — [ostris/ai-toolkit](https://github.com/ostris/ai-toolkit)
- Wan 2.2 14B LoRA in ai-toolkit: 24 GB is a baseline only with careful settings (short clips, quantization); 48 GB+ recommended for comfort — [RunComfy](https://www.runcomfy.com/trainer/ai-toolkit/wan-2-2-t2v-14b-lora-training)
- A cost guide estimates 2–4 hours for one Wan 2.2 14B video LoRA on an RTX 4090 (estimate, not a 3090 measurement) — [Spheron](https://www.spheron.network/blog/fine-tune-flux2-wan-lora-cost-gpu-cloud-2026/)

### Inferences
- Extrapolated 3090 times for the Chimolog workflow (Wan 2.2 I2V 14B Q6, lightx2v, 8 steps, 81 frames), applying a 1.4–1.7× slowdown to the measured 4090 result: about 2–2.5 minutes at 480p. At 720p the 3090 matched a 5060 Ti 16 GB; with the 5090 under 3 minutes and typical 5090:3090 ratios of 2.5–3×, expect roughly 7–9 minutes. These are my estimates; the measured 3090 bars are in chart images I could not read.
- Working planning ranges for a 3090 (5 s, 81 frames): 480p with 4–8-step LoRA about 2–5 minutes; 720p with LoRA about 5–10 minutes; 720p at 20–40 steps without LoRA about 15–50 minutes; Wan Animate at 480p about 6–10 minutes per 5 s.
- Wan Animate character-LoRA style image training (Flux / Z-Image) is clearly feasible in about 1–3 hours. Wan 14B LoRA training fits only with image datasets or very short low-resolution clips and likely runs several hours on a 3090 (4090 estimate of 2–4 h plus the 40–50% scaling rule gives about 3–6 h).
- The 3090 lacks the native FP8/NVFP4 acceleration paths of RTX 40/50 cards, so its gap to newer cards widens on models distributed in those formats.

### Gaps
- No 3090 benchmark for Flux.2 dev, Qwen Image / Qwen Image Edit, or SDXL it/s was found with settings. An unattributed snippet reported Flux.2 dev in 4-bit taking 134.6 s per image on an RTX 5090 with 11.4 GB spilling to system RAM; I could not tie it to a page.
- No timing or VRAM data for InfiniteTalk or other lip-sync models on a 3090.
- No HunyuanVideo 1.5 timing on a 3090.
- No sourced maximum practical clip length/resolution for Wan Animate on 24 GB.
- No measured musubi-tuner or ai-toolkit wall-clock time for a Wan character LoRA on a 3090.
- Most 3090 numbers come from hosting/affiliate blogs without stated methodology.

## 5. Why 64 GB system RAM is recommended for Wan 14B, and whether 32 GB works

### Takeaway
Wan 2.2 14B is two 14B expert models (high-noise and low-noise) plus a large text encoder, and ComfyUI/Wan2GP park whatever is not on the GPU in system RAM. One guide reports load-time RAM spikes above 30 GB, which makes 32 GB a borderline configuration that needs quantized models and a large pagefile. Sourcing here is thin.

### Cited Findings
- Wan 2.2 14B workflows run a high-noise model for the first part of the steps and a low-noise model for the rest, using two samplers — [ComfyUI docs](https://docs.comfy.org/tutorials/video/wan/wan2_2.md)
- A Wan 2.2 install guide reports the model loading phase "will briefly spike your system RAM to 30GB+ before offloading to VRAM", and lists the fixes for RAM maxing out as a 60 GB+ Windows pagefile, upgrading to 64 GB RAM, or dropping to a Q5 GGUF (snippet attribution) — [NeuroCanvas guide](https://neurocanvas-web.pages.dev/blog/install-wan-2-2-comfyui-guide/)
- On an 8 GB card, a 22 GB Wan 14B distilled model was streamed through system RAM with `--lowvram` — [lilting.ch](https://lilting.ch/en/articles/wan22-comfyui-rtx4060-i2v)
- FramePack on an 8 GB laptop was limited by system RAM rather than VRAM — [lilting.ch](https://lilting.ch/en/articles/local-long-video-fastwan-framepack-rocm)
- The most thorough public Wan 2.2 GPU benchmark used 128 GB DDR5 to keep RAM from being a variable — [Chimolog](https://chimolog.co/?p=108958)
- Full-precision Wan 2.2 14B with T5 on GPU exceeds 50 GB, so on a 24 GB card part of the stack always lives in system RAM — [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)

### Inferences
- Rough arithmetic (not sourced): two Q6–Q8 or fp8 14B experts at about 12–15 GB each, plus a UMT5-XXL text encoder at about 6–11 GB, plus VAE and OS/browser, lands at 40–50 GB resident if nothing is evicted. With 32 GB the system must evict and reload a model at the high-to-low switch on every generation, or swap to the pagefile, which adds time and SSD wear.
- 32 GB works with Q4–Q5 GGUFs, a GGUF/fp8 text encoder, a large pagefile on NVMe and nothing else open. 64 GB removes the reload penalty and is what makes 14B workflows comfortable. On a 24 GB card the RAM, not the GPU, is then the first thing to fix.

### Gaps
- No official RAM requirement from Wan's authors, ComfyUI or Wan2GP was found. Wan2GP's README gives no general RAM figure.
- One tutorial claims 480p needs "about 41 GB of RAM" without saying system RAM or VRAM; not usable.

## 6. Used RTX 3090: late-2026 price, risks, physical/power fit, and alternatives

### Takeaway
The used 3090 is no longer cheap. US trackers in November 2026 show asks of roughly $1,550–2,000 and rising, at or above its 2020 MSRP of $1,499, and European retailer/renewed listings sit near €2,700–2,800. It probably remains the lowest-cost route to 24 GB because every alternative has inflated more, but guides quoting $650–1,300 are stale.

### Cited Findings
**Price**
- eBay US asking prices, 2026-11-11: median $1,996; middle 50% $1,790–2,150; cheapest $1,550; median held near $1,800 until late October; listings fell from 88 to 59 in four weeks. Asks, not sold prices; one count per seller — [GPU Dojo](https://gpudojo.com/market-notes/2026-11-11-rtx-3090-asks-rise)
- November 2026 average of the three cheapest eBay listings per day: $1,569 (daily range $1,492–1,697), up 19.6% against the lowest average of the prior three months ($1,312); MSRP $1,499 — [GPU Poet](https://gpupoet.com/gpu/learn/price/november-2026/nvidia-geforce-rtx-3090)
- 2026-11-14: average $1,626 across 313 eBay US used listings, "fair asking range" $1,540–1,660, up 29% over 90 days (tracker citing resaleprices.com; snippet) — [OpenClawDC](https://openclawdc.com/gear/rtx-3090/)
- Earlier 2026 figures now out of date: roughly $1,000–1,300 used (guide updated 2026-08-18) — [InsiderLLM](https://insiderllm.com/guides/local-ai-video-generation/)
- EU, 2026-11-19: lowest new €2,790 (amazon.fr), lowest "Renewed" €2,743 (amazon.de), 3-month median €2,218, 12-month median €1,990, 12-month low €1,200; data aggregated from retailers, not private sales — [GPUPrix EU](https://gpuprix.com/de/eu/gpus/geforce-rtx-3090)
- German commentary describes the 3090 as hot property on the used market because of 24 GB VRAM for local AI and advises buying used rather than new — [Borncity](https://borncity.com/news/nvidia-rtx-3090-der-ungekroente-ki-koenig-des-gebrauchtmarkts/)

**Alternatives**
- RTX 5090: resale $5,986 in October 2026 (3× the $1,999 MSRP, up 89% since July), new on Amazon $7,351; RTX 4090 resale up 38% since July to 1.9× MSRP, "likely from buyers priced out of the 5090"; RTX 5070 Ti resale up 17% in a month. Method: average of 3 cheapest eBay/Amazon listings; report published 2026-11-01 — [GPU Poet market report](https://gpupoet.com/gpu/market-report/gpu-market-report-november-2026)
- November 2026 listings: PNY RTX 5080 $1,579 (MSRP $999), PNY RTX 5070 Ti 16 GB $1,269.99 (MSRP $749), a Gigabyte Aorus RTX 5090 at $3,340, RTX 5060 Ti 16 GB $799.99 (launch $429) — [Tech Insider](https://tech-insider.org/nvidia-rtx-50-prices-rise-november-2026-rtx-5090-3340/)
- Tom's Hardware's index lists $769 as the best RTX 5060 Ti 16 GB price — [Tom's Hardware](https://www.tomshardware.com/news/lowest-gpu-prices)
- Used RTX 4090 at $2,350–2,500 in August 2026 — [BuySellRam](https://www.buysellram.com/blog/nvidia-consumer-gpu-price-report-august-2026/)
- Further RTX 50 price increases of up to $500 over present MSRPs were reported for November 2026 (tip-based report) — [HotHardware](https://hothardware.com/news/geforce-rtx-50-gpus-tipped-for-big-price-hikes-this-month)
- RTX 50 Super (24 GB 5080 Super / 5070 Ti Super): not released; as of 2026-08-31 no official date, price or announcement — [Tech Insider](https://tech-insider.org/ca/?p=1085); an early-2027 release is rumoured — [PC Gamer](https://www.pcgamer.com/hardware/graphics-cards/schrodingers-gpu-set-for-an-early-2027-release-as-the-dead-alive-24-gb-rtx-5080-super-box-is-shaken-once-more/)
- In the Wan 2.2 14B Q6 720p test an RTX 5060 Ti 16 GB roughly matched an RTX 3090, and 720p failed on every card with 12 GB or less — [Chimolog](https://chimolog.co/?p=108958)
- AMD: the RX 7900 XTX was the best Radeon in the Wan 2.2 test but only at 360p, with Radeon impractical at 480p+ (Aug 2025) — [Chimolog](https://chimolog.co/?p=108958)

**Risks, size, power**
- RTX 3090 Founders Edition: 350 W board power, 750 W recommended PSU, 2× 8-pin via an included 12-pin adapter, 313 mm long, 138 mm tall, three slots — [PCWorld review](https://www.pcworld.com/article/3575998/nvidia-geforce-rtx-3090-founders-edition-review.html)
- Partner cards vary in length, e.g. 294 mm (PNY XLR8 Revel Epic-X) and 320 mm (Gigabyte Vision OC) — [MaxMyBuild](https://www.maxmybuild.com/graphics-cards/geforce-rtx-3090)
- Transients: oscilloscope testing showed roughly 1 ms spikes to about 570 W on a 3090 FE — [Gamers Nexus](https://youtu.be/wnRyyCsuHFQ)
- A quality 850 W unit (Corsair RM850x is the usual example) is reported to handle a 3090; budget 850 W units are the usual failure point — [Tom's Hardware forum](https://forums.tomshardware.com/threads/corsair-rm850x-rtx-3090.3735291)
- One user's reboots under load on an 850 W unit were attributed to spikes tripping protection and were fixed with a 1000 W unit (anecdote) — [MSFS forum](https://forums.flightsimulator.com/t/pc-restart-automatically/334545)
- Replacing the 3090's thermal pads improved GDDR6X temperatures by about 25 °C — [Tom's Hardware](https://www.tomshardware.com/uk/news/replacing-geforce-rtx-3090-thermal-pads-improves-temps-by-25c)
- A miner's 3090 was observed with memory sitting at its 110 °C cutoff; mining cards may have run 24/7 for months or years, wearing fans and drying pads — [PCWorld via PressReader](https://www.pressreader.com/usa/pcworld/20220901/282351158588575)
- A 2026 buying guide advises testing rather than rejecting ex-mining cards, checking "Memory Junction Temperature" in HWiNFO under sustained load (target below about 100 °C; GDDR6X throttles at 110 °C), listening for worn fan bearings, and budgeting about $25–30 for a repad — [OpenClawDC](https://openclawdc.com/blog/how-to-buy-a-used-rtx-3090-safely/)

### Inferences
- The 3090's back-side GDDR6X (half of the 24 GB sits on the rear of the PCB) is why memory-junction temperature, not core temperature, is the thing to test. Diffusion and training load VRAM continuously, so a card that passes a gaming test can still throttle. Ask the seller for a 15-minute load screenshot with memory junction temperature visible.
- Connector: FE uses the 12-pin adapter fed by 2× 8-pin; many partner cards use 3× 8-pin (not sourced in this session). Either way the PSU needs separate PCIe cables rather than daisy-chained pigtails. The 3090 predates 12VHPWR.
- 850 W is adequate with a quality unit for any of the candidate CPUs. Sustained draw is about 500–600 W. The risk is cheap units reacting to millisecond transients.
- Value ranking for this workload in November 2026 (my synthesis of the prices above):
  - 16 GB cards (5060 Ti at about $770–800, 5070 Ti at about $1,270) are new, warrantied, faster per watt and support FP8/NVFP4, and a 5060 Ti matched a 3090 in one Wan 720p test. They lose on anything that needs more than 16 GB resident: LoRA training of Flux/Wan-class models, less-quantized 14B, Wan Animate at higher resolution, LTX-2.3 at fp8 720p.
  - 24 GB alternatives cost far more: used 4090 at about $2,350–3,000, 5090 at $3,340–7,350.
  - So the used 3090 is still the cheapest 24 GB CUDA card, but at about $1,550–2,000 its premium over a new 5060 Ti 16 GB is now about $800–1,200 rather than near zero, and it comes with no warranty and a 5–6-year-old cooler. If 24 GB is needed for training or Animate, the 3090 remains the pick. If the work is mostly distilled-LoRA inference, a new 16 GB card is a defensible cheaper choice.
- Waiting for a 24 GB RTX 50 Super is a bet on an unannounced product with an early-2027 rumour and a memory-shortage headwind.

### Gaps
- No private-sale used price for the EU (Kleinanzeigen, eBay.de sold listings, Willhaben, OLX) was found. The €2,743 figure is a retailer "Renewed" listing and probably overstates private-sale prices. The owner should check sold listings directly.
- All US figures are asking prices; sold prices are typically lower.
- No late-2026 price found for RTX 4060 Ti 16 GB, RX 7900 XTX, RX 9070 XT or Intel Arc cards; Intel options were not researched for diffusion suitability.
- 3× 8-pin partner-card configuration and 3090 sustained power under diffusion load (as opposed to gaming) were not sourced.

## 7. Total upgrade cost, power draw, and electricity cost per generation

### Takeaway
With late-2026 prices the full upgrade (used 3090 + 64 GB DDR4 + 2 TB NVMe + 850 W PSU) lands around $2,400–3,250, roughly double what guides written a year earlier imply, because of the DRAM/NAND surge and the 3090's rise. Electricity is negligible by comparison: about €0.11–0.15 per hour under load, or about €0.01–0.03 per 5 s video clip.

### Cited Findings
- DDR4 64 GB kits rose from near $150 to around $400–600 during the 2025–2026 shortage — [TechRadar](https://www.techradar.com/pro/is-ram-the-new-bitcoin-ddr4-memory-prices-are-rising-so-fast-some-tracker-graphs-are-running-out-of-space-and-i-fear-2026-could-well-see-a-10x-price-rise)
- Tom's Hardware's RAM price index shows a G.Skill Trident Z RGB DDR4-3600 C18 64 GB kit at a best US price of $119, which conflicts with the shortage-era figures and may be a stale entry — [Tom's Hardware RAM index](https://www.tomshardware.com/pc-components/ram/ram-price-index-2026-lowest-price-on-ddr5-and-ddr4-memory-of-all-capacities)
- 2 TB NVMe drives that cost $120–150 a year earlier listed at $300–480 in mid-2026; cause is DRAM line reallocation to HBM for AI, with NAND on separate lines and rising less than RAM — [ComputingForGeeks](https://computingforgeeks.com/why-ram-and-storage-prices-increased/)
- Shortages are forecast to last until 2028; 64 GB DDR5 at about $500 — [TweakTown](https://www.tweaktown.com/news/109222/ram-shortages-are-here-until-2028-64gb-ddr5-is-now-500-256gb-ddr4-costs-over-3000/index.html)
- RTX 3090 board power is 350 W; NVIDIA's recommended PSU is 750 W — [PCWorld review](https://www.pcworld.com/article/3575998/nvidia-geforce-rtx-3090-founders-edition-review.html)
- Used RTX 3090 asks: about $1,550–2,000 (US, November 2026) — [GPU Dojo](https://gpudojo.com/market-notes/2026-11-11-rtx-3090-asks-rise); [GPU Poet](https://gpupoet.com/gpu/learn/price/november-2026/nvidia-geforce-rtx-3090)

### Inferences
- Cost build-up (US asking prices, extrapolated):

  | Part | Low | High | Basis |
  |---|---|---|---|
  | Used RTX 3090 | $1,550 | $2,000 | November 2026 trackers |
  | 64 GB DDR4 (2×32) | $400 | $600 | TechRadar range |
  | 2 TB NVMe | $300 | $480 | mid-2026 listings |
  | 850 W Gold PSU | $120 | $170 | my estimate, not sourced |
  | Total | about $2,370 | about $3,250 | |

  In the EU expect similar or higher numbers in euros (VAT, and the €2,700+ renewed listings); a private-sale 3090 could pull the total down.
- Cheaper RAM route: if the current 32 GB is 2×16 and the board has four slots, adding a matched 2×16 kit reaches 64 GB for roughly half the 2×32 price, at some risk of mixed-kit instability.
- Wall power under diffusion load (estimate): GPU about 300–350 W + CPU about 40–100 W + board/drives/fans about 50 W, divided by about 0.9 PSU efficiency ≈ **0.45–0.50 kW**.
- Formulas:
  - Cost per hour (€) = P_wall (kW) × tariff (€/kWh)
  - Cost per generation (€) = P_wall (kW) × t (minutes) / 60 × tariff (€/kWh)
  - Break-even count = upgrade cost / (cloud price per generation − local electricity per generation)
- Worked values at 0.45–0.50 kW and €0.25–0.30/kWh:

  | Job | Time | Energy | Electricity cost |
  |---|---|---|---|
  | One hour under load | 60 min | 0.45–0.50 kWh | €0.11–0.15 |
  | Flux.1-dev image | about 25 s | about 0.003 kWh | about €0.001 |
  | Wan 480p clip with speed LoRA | 3 min | 0.023–0.025 kWh | €0.006–0.008 |
  | Wan 720p clip with speed LoRA / Animate 480p | 10 min | 0.075–0.083 kWh | €0.019–0.025 |
  | Wan 720p clip, no speed LoRA | 18 min | 0.135–0.150 kWh | €0.034–0.045 |
  | 3-hour LoRA training run | 180 min | 1.35–1.50 kWh | €0.34–0.45 |

- Illustration only (the cloud price is an assumption, not sourced): at €2,500 capex, a €0.20 cloud clip and €0.02 of electricity, break-even is about 2,500 / 0.18 ≈ 13,900 clips. The decision therefore hinges on volume and on capex, not on the electricity tariff. Failed generations and idle draw count against the local side.

### Gaps
- No sourced late-2026 price for an 850 W PSU, and no EU retail prices for DDR4 64 GB or 2 TB NVMe.
- A search snippet quoted "64GB DDR4-3200 kits cost around $469" from an October 2026 tracker; I could not tie it to a page.
- No measured wall-power figure for a 3090 system running ComfyUI/Wan; 0.45–0.50 kW is derived from board power.
- Idle power and the effect of power-limiting the 3090 (commonly done at about 250–280 W) were not sourced.

## 8. Tesla M10 (4× Maxwell, 8 GB each, 32 GB total): why it is unsuitable

### Takeaway
The M10 is four separate low-end Maxwell GPUs on one board, not a 32 GB GPU, and Maxwell has been dropped from current CUDA and driver branches, so it cannot hold a Wan 14B model on one GPU and is cut off from current PyTorch/CUDA builds.

### Cited Findings
- NVIDIA's product brief specifies four Maxwell GPUs, 32 GB GDDR5 total as 8 GB per GPU, 2,560 CUDA cores total (640 per GPU), 225 W maximum — [NVIDIA Tesla M10 product brief](https://images.nvidia.com/content/pdf/tesla/Tesla-M10-Product-Brief.pdf)
- The card was designed for enterprise desktop virtualization (VDI density), not compute — [Tom's Hardware](https://www.tomshardware.com/news/nvidia-grid-tesla-m10-gpu,31819.html)
- NVIDIA dropped Maxwell, Pascal and Volta from the CUDA Toolkit with the next major release after 12.x (CUDA 13) — [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/nvidia-to-drop-cuda-support-for-maxwell-pascal-and-volta-gpus-with-the-next-major-toolkit-release)
- The 580 driver branch is the last to support Maxwell, Pascal and Volta GPUs — [Tom's Hardware](https://www.tomshardware.com/pc-components/gpu-drivers/nvidia-to-axe-maxwell-pascal-and-volta-gpus-with-end-of-driver-support-580-series-drivers-will-be-the-last-to-support-gtx-900-and-1000-cards)
- NVIDIA directs developers who must keep targeting these architectures to CUDA 12.9 and driver branch 580 — [NVIDIA developer blog](https://developer.nvidia.com/blog/navigating-gpu-architecture-support-a-guide-for-nvidia-cuda-developers)
- Wan2GP's stated floor is "GTX 10XX, RTX 20XX, and newer cards", i.e. Pascal and up, which excludes Maxwell — [Wan2GP README](https://github.com/deepbeepmeep/Wan2GP)
- For scale, a GTX 1050 Ti (one generation newer than Maxwell) needed about 70 minutes for a 5 s 360p Wan 2.2 clip — [Chimolog](https://chimolog.co/?p=108958)

### Inferences
- Diffusion models do not pool VRAM across GPUs: each sampler step needs the working set on one device, so the M10 behaves as four 8 GB cards, each with 640 Maxwell cores (GTX 750 Ti class). A 14B model cannot be split across them in ComfyUI or Wan2GP in any practical way.
- Each M10 GPU would be slower than the GTX 1050 Ti figure above, on a frozen CUDA 12.x / driver 580 stack, with passive server cooling that needs forced airflow. It is not a route to Wan 14B or modern image models.

### Gaps
- No direct report of anyone running Stable Diffusion or Wan on a Tesla M10 was found.
- Whether current PyTorch wheels still include Maxwell (sm_52) kernels was not verified.
