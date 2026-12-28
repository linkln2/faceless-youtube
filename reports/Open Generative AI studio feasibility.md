# Open Generative AI studio feasibility

Nov 19, 2026

## Bottom line

**Can we build and operate our own independent AI Generation Studio, on open-source components, without Higgsfield subscriptions?** Yes, but not on Open Generative AI, and not for free. The open engines and models now cover stills, image-to-video and driving-video motion transfer under licences that allow commercial use. Running them costs cents per clip on a rented GPU instead of a subscription. Two things remain unproven until the proof of concept runs: whether open motion transfer matches Kling on your dance material, and how many re-rolls a consistent character really takes.

**Which existing components should we reuse?**

| Reuse | For |
| --- | --- |
| ComfyUI, with the official Wan 2.2, Wan Animate 2 and SCAIL-2 templates | Video and motion transfer, behind our own job service |
| Draw Things or mflux, with Z-Image Turbo and FLUX.2 klein 4B | Character stills on the Mac |
| ai-toolkit on a rented GPU | Character LoRA training |
| AuraFace and MediaPipe | Automated identity and anatomy checks |
| RunPod or Vast.ai by the hour | GPU capacity until measurements justify buying |
| fal, Kling or Gemini APIs | Paid baseline and overflow |
| FilmCraft, FFmpeg, Kokoro, Whisper | Editing and export, unchanged |

**What we build ourselves** is small: a job service with backend adapters, the Character Identity Library, the quality checks, and history with cost tracking. That is about three weeks of work by my estimate.

**What we do not reuse:** Open Generative AI, its workflow builder, and its AI Influencer Studio. They are a front-end to the paid MuAPI service, and none of them stores a character or runs a job without it.

**Three facts that changed since the handoff was written**

- A used RTX 3090 now asks $1,550–2,000 in the US, so the full upgrade is $2,400–3,250. Renting is cheaper.
- "Wan Animate 2" is a real August 2026 model that needs no pose preprocessing and no custom ComfyUI nodes.
- Google shut down the Veo 3.1 preview models in the Gemini API on 22 October 2026.

**Next step:** approve the six items in section 13 and the four-day proof of concept can start.

**Addendum, 19 November:** sections A1–A5 near the end cover keeping face, apparent age, hair and outfit when a still is animated, including three methods to test against the Veo baseline.

## 1. Executive verdict

Open Generative AI is not a viable foundation for an independent studio: it is a front-end for MuAPI, and the parts you need most do not exist in it. This rests on reading the source at the 18 November 2026 commit, without running it.

- **No provider layer.** MuAPI's address is hard-coded in 12 files, and the model catalog is a dump of MuAPI's own schema.
- **No job system, asset store or database.** Each generation is a promise inside a screen; history is a short browser list of remote links.
- **No characters.** The AI Influencer Studio builds a prompt from trait pickers and calls one hosted model. Nothing is saved, and no identity mechanism exists anywhere in the code.
- **No local motion transfer.** The local engines do text-to-image and basic text- or image-to-video only, and only in the desktop build, which lacks the influencer and motion screens.
- **Small independent core.** About 2,500 lines of local-engine code are free of MuAPI, out of roughly 40,000 hand-written lines.

The project is a legitimate, actively developed MIT-licensed client for a paid API. It is simply a different product from the one you want to own.

The independent studio itself is feasible, because the open-source engines underneath are strong: ComfyUI, Wan Animate 2, SCAIL-2, Z-Image and FLUX.2 klein are all usable commercially and drivable from our own code. Sections 8, 9 and 12 cover how.

## 2. Verified feature inventory

The studios are real code, but almost every one is a form that sends a single request to MuAPI; the local engines and the character-related studios never exist in the same build. Inspection was read-only at commit [46cf201](https://github.com/Anil-matcha/Open-Generative-AI/commit/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a) (18 Nov 2026); nothing was installed or run, so runtime behaviour is inferred from code.

The repository holds two separate front-ends:

- **Web app:** Next.js plus a React studio library, 16 studio tabs, cloud-only, gated on a MuAPI key ([StandaloneShell.js](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/components/StandaloneShell.js#L679-L680)).
- **Desktop app:** an older plain-JavaScript app, the only thing Electron loads ([electron/main.js](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/electron/main.js#L46-L47)). It has Image, Video, Lip Sync and Cinema. Its Workflow and Agent pages are 26-line "web only" placeholders.

| Advertised feature | Build | What the code does | Works without MuAPI |
| --- | --- | --- | --- |
| Image Studio | Web and desktop | Form calling a MuAPI endpoint; desktop adds a local toggle | Desktop only, text-to-image |
| Video Studio | Web and desktop | Same pattern | Desktop only, through the user's own WanGP install |
| Lip Sync Studio | Web and desktop | MuAPI endpoint | No |
| Cinema Studio | Web and desktop | MuAPI endpoint with prompt presets | No |
| AI Influencer Studio | Web only | Trait picker that builds a prompt and makes one text-to-image call | No |
| Body Swap / Recast, Motion Control | Web only | MuAPI endpoints (Wan Animate, Kling motion control and others) | No |
| Workflow Studio, Agents, Design Agent | Web only | Wrappers around submodule components; data and execution live on MuAPI | No |
| Layers editor | Web only | Real client-side canvas editor, about 6,000 lines | Editing yes, generation no |
| "Hundreds of models" | Both | A 39,172-line [catalog file](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/packages/studio/src/models.js) synced from MuAPI's schema, about 551 entries | No |
| Explore Apps | Web only | Static card list with five links to external demo sites | Not applicable |

**Local inference, as implemented**

- **stable-diffusion.cpp:** downloaded at runtime, one process per image, six fixed models (Z-Image Turbo and Base, SDXL Base, three SD 1.5 checkpoints). Text-to-image only: no LoRA, image-to-image or ControlNet options are passed ([localInference.js](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/electron/lib/localInference.js)).
- **WanGP:** the user's own install, started as a command-line job or called over its MCP server on another machine. Seven models: Flux dev and Qwen Image for stills; Wan 2.1 1.3B, Wan 2.2, Hunyuan 1.5 and LTX-2 for text-to-video; Wan 2.2 image-to-video from a start frame ([wan2gpCatalog.js](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/electron/lib/wan2gpCatalog.js#L107-L137)).
- **Not available locally:** LoRA, reference images, control or driving video, motion transfer, Wan Animate. Those exist only as MuAPI endpoints.

Some desktop controls are dead: a Civitai LoRA box and a batch slider store values that the generate handler never reads ([ImageStudio.js](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/src/components/ImageStudio.js#L698-L712)).

**The AI Influencer Studio does not provide persistent identity.** It sends a prompt and an aspect ratio to one hard-coded hosted model, `nano-banana-pro` ([AiInfluencerStudio.jsx](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/packages/studio/src/components/AiInfluencerStudio.jsx#L375-L387)). The gallery is in-memory state, lost on reload. There is no character object, no stored references, no LoRA training, no embedding and no similarity check anywhere in the repository. "Up to 14 reference images" is a `maxImages: 14` attribute on a hosted edit model's catalog entry.

**History and metadata.** History is a capped browser list of 30–50 entries per studio, holding a remote URL, prompt and model. Input references and full parameters are not recorded, and there is no export. Local sd.cpp output is returned to the page and the file is deleted from disk.

## 3. Architecture and dependency analysis

The project is very active but is effectively a two-person client for MuAPI, with no CI, tests only around the local-engine helpers, stale hand-built releases and a pinned dependency set carrying dozens of published advisories. Forking it means inheriting all of that.

**Stack at the inspected commit**

| Item | Finding |
| --- | --- |
| Version | [package.json](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/package.json) 2.0.0; latest tag v2.0.0 from 23 May 2026, 326 commits behind `main` |
| Frameworks | Next 15.5.15, React 19.2.5, Electron 33.4.11, Vite 5.4.21. The README's "Next.js 14 / React 18" is stale. |
| Language | Plain JavaScript, no TypeScript, no lint configuration |
| Size | About 93,000 lines, of which 39,000 are the generated model catalog |
| Server side | A reverse proxy to MuAPI. No database, authentication or storage. |
| Duplication | The cloud studios and the MuAPI client are each implemented twice, once per front-end |

**Maintenance**

- **Activity:** 533 commits in nine months; last push 18 Nov 2026. Two people wrote 85% of them.
- **History:** current history starts 10 Feb 2026 as "Open-Higgsfield-AI", renamed on 13 Apr 2026. The GitHub repository itself dates from May 2023, and its first 209 forks are named `ChatPDF`, so the 35,342 stars are not a clean signal for this codebase. The star timeline could not be retrieved.
- **Who runs it:** MuAPI's [terms](https://muapi.ai/terms) name its operator as Vadoo Internet Services. One repository commit is authored from a vadoo.tv address, and the web shell carries a vadoo.tv banner. A search summary lists the repository owner as a Vadoo co-founder; that was not verified from a primary page.
- **Issues:** 251 in total, closed in a median of 1.4 days, but 63 were closed with no comment. Recurring themes are "not actually free" ([#322](https://github.com/Anil-matcha/Open-Generative-AI/issues/322), [#382](https://github.com/Anil-matcha/Open-Generative-AI/issues/382)) and broken local mode ([#404](https://github.com/Anil-matcha/Open-Generative-AI/issues/404), [#387](https://github.com/Anil-matcha/Open-Generative-AI/issues/387)).

**Tests and releases**

- **Tests:** 16 Node test files, all on local-inference helpers ([tests](https://github.com/Anil-matcha/Open-Generative-AI/tree/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/tests)). Nothing covers the MuAPI client, the studio screens or the proxy routes. There is no CI at all.
- **Releases are not verifiable builds.** Every asset was uploaded by hand from the owner's account; no release workflow exists. The macOS build is ad-hoc signed only and the README tells users to run `xattr -cr`. The Windows build is unsigned. There is no auto-updater.

**Dependencies**

| Package, pinned | Latest | Published advisories for the pinned version |
| --- | --- | --- |
| next 15.5.15 | 15.5.29 | 27, including 3 critical remote-code-execution issues ([example](https://github.com/advisories/GHSA-2464-fhr4-w9xw)) |
| electron 33.4.11 | 45.4.1 | 46, including a context-isolation bypass with no fix on the 33 line ([advisory](https://github.com/advisories/GHSA-h7rp-cf8h-j98x)) |
| axios 1.15.2 | 1.21.1 | 28 |

Two community pull requests fixing dependency CVEs ([#186](https://github.com/Anil-matcha/Open-Generative-AI/pull/186), [#352](https://github.com/Anil-matcha/Open-Generative-AI/pull/352)) were closed unmerged. Exploitability in this app was not tested.

**Workflow engine**

There is no open-source engine. [Vibe-Workflow](https://github.com/SamurAIGPT/Vibe-Workflow) is an MIT React canvas; save, load, run and status are all relayed to MuAPI's workflow endpoints ([NodeFlow.jsx](https://github.com/SamurAIGPT/Vibe-Workflow/blob/4fed75125da0c9bb9d94ad18f0b7746ed6531a9f/packages/workflow-builder/src/components/NodeFlow.jsx)).

| Question | Answer |
| --- | --- |
| Independent of MuAPI? | No. Its "backend" is a 440-line proxy with no database or queue. |
| Can it run local model jobs? | No |
| Async, retries, failures? | Polls every 3 s; no retry, cancel, batch or timeout; stops at the first failed node |
| Portable workflows? | No. Workflow data is stored only on MuAPI, with no file import or export. |
| Can it call ComfyUI or WanGP? | No plugin interface; seven hard-coded node types. A custom node would need our own executor behind the canvas. |
| Headless or batch? | Only as MuAPI cloud endpoints |

Its README claims "Self-Hosted & Private" and "No Vendor Lock-in"; the code contradicts both ([issue #13](https://github.com/SamurAIGPT/Vibe-Workflow/issues/13), unanswered).

**Is Electron necessary?** Not for us. It is required only for the project's own local engines, which are reachable solely through Electron. A studio that talks to ComfyUI over HTTP needs no desktop shell.

## 4. MuAPI dependency map

There is no provider abstraction: the MuAPI address is a string literal in 12 functional files, no environment variable changes it, and the app's own security policy only allows connections to `*.muapi.ai` ([middleware.js](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/middleware.js#L19)). Replacing MuAPI is possible but amounts to rewriting the data layer.

| Function | Tied to MuAPI | Evidence |
| --- | --- | --- |
| Every cloud generation | Yes | All 17 media functions end in one `submitAndPoll` routine ([muapi.js](https://github.com/Anil-matcha/Open-Generative-AI/blob/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/packages/studio/src/muapi.js#L64-L83)) |
| Model catalog | Yes | Generated from MuAPI's schema; the `provider` field is display grouping only |
| File uploads | Yes | Posted to MuAPI's upload endpoint |
| Workflows, Agents, Design Agent | Yes | Stored and executed on MuAPI's servers |
| Balance, cost, history | Yes | MuAPI account endpoints, polled every 30 s |
| Web server | Yes | The Next.js server is only a reverse proxy to MuAPI; no database or storage |
| Local sd.cpp and WanGP modules | No | About 2,500 lines in [electron/lib](https://github.com/Anil-matcha/Open-Generative-AI/tree/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a/electron/lib), reachable only through Electron |

The contract is simple: an API-key header, a POST per model endpoint, a result poll every two seconds, and a file upload call.

**What a swap would cost (my estimate)**

- **A MuAPI-compatible gateway in front of another backend:** about 12 files and 14 literal sites to change, plus a translation table for the endpoints and parameters of each model we keep.
- **Native fal, Replicate or ComfyUI support:** a rewrite of the data layer. Workflows, Agents, Design Agent, balance and cost would be lost, since they live on MuAPI.

**Can local and cloud coexist in one job system?** No job system exists. Each generation is an awaited promise inside a UI component. Local and cloud coexist only as a toggle on the desktop app that shares a history list. Retries cover network and server errors only, "batch" is one to four identical parallel requests, and local runs are one process at a time.

The maintainer's own position, in [issue #91](https://github.com/Anil-matcha/Open-Generative-AI/issues/91): "It currently works with external model providers as having a system powerful enough to run these models is not common."

MuAPI sees every prompt, upload and output.

## 5. Local inference on the Mac M4 Pro, 24 GB

The Mac can produce usable character stills locally at roughly 0.5–2.5 minutes per portrait, but it is not a video machine and stable-diffusion.cpp is the wrong runtime for it. No measured benchmark exists for an M4 Pro with 24 GB, so every figure for this exact machine is an extrapolation from nearby hardware.

**stable-diffusion.cpp on Metal is unreliable.** It has the broadest model list of any runtime and is actively developed, but every same-Mac comparison found had it slower than the alternatives, never faster.

- Z-Image Turbo ran at about 600 s per step on an M3, against 19 s in ComfyUI on the same machine ([issue #1030](https://github.com/leejet/stable-diffusion.cpp/issues/1030)).
- Z-Image on Metal silently writes blank white images on an M5 Max unless an environment variable is set; the issue was still open when read ([issue #1990](https://github.com/leejet/stable-diffusion.cpp/issues/1990)).
- A December 2025 write-up found the prebuilt macOS binary was CPU-only and a self-built Metal binary hit an unsupported operation ([soywiz](https://soywiz.com/qwen_image_edit/)).

It remains a reasonable engine on a remote NVIDIA box, where its CUDA and Vulkan backends are the mature ones.

**Recommended runtimes:** Draw Things first, mflux second, ComfyUI on MPS only when a specific workflow needs it.

- [Draw Things](https://github.com/drawthingsai/draw-things-community) is free, with a GPL-v3 engine, a command-line tool, a local HTTP API, LoRA training and offload to a self-hosted GPU server.
- [mflux](https://github.com/mflux-community/mflux) is the scriptable MLX option, with FLUX.2 multi-reference editing and training.
- ComfyUI on MPS cannot load fp8 weights, so it is workable only with GGUF files ([Jutsu Studio](https://jutsustudio.com/blog/wan-2-2-mac/)).

**Expected speed at 1024×1536 (extrapolated)**

| Model | Steps | Time per image | Licence | Fits in 24 GB |
| --- | --- | --- | --- | --- |
| FLUX.2 klein 4B | 4 | 35–60 s | Apache 2.0 | Yes |
| SDXL fine-tune (about 832×1216) | 25 | 20–40 s | OpenRAIL++ | Yes |
| Z-Image Turbo | 8–9 | 90–150 s | Apache 2.0 | Yes |
| Flux.1 dev, Q6\_K | 20 | 80–160 s | Non-commercial without a paid licence | Yes |
| Qwen-Image-2.1 (7.1B), 4-bit | 20 | 2.5–4 min, low confidence | Qwen Research License, non-commercial (corrected; see A3) | Tight |
| FLUX.2 dev; Qwen Image Edit 2511 (20B) |  | Not practical |  | No |

The closest measured anchor is FLUX.2 klein 4B at 20–27 s per 1024×1024 image on an M4 Pro with 64 GB ([mflux FLUX.2 README](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/flux2/README.md)). The other rows lean on M1 Max measurements ([turbo-mlx](https://github.com/rinste/turbo-mlx)) and community reports ([heyuan110](https://www.heyuan110.com/posts/ai/2026-02-15-mac-mini-local-image-generation/)).

**Identity tooling on the Mac.** LoRA inference works in every runtime. Draw Things added LoRA training for FLUX.2 klein, Z-Image and Qwen Image in April 2026 ([releases](https://github.com/drawthingsai/draw-things-community/releases)), but no Mac training times are published. Plan on an overnight run, and treat 24 GB as at risk: mflux already needs memory-saving settings on 32–36 GB machines. FLUX.2 klein 4B reference edits are quick, at 17 s for a 640×512 edit on an M1 Max.

**Video is test-grade only.**

- Wan 2.2 14B took 1 h 23 min for two seconds of 480p on an M1 Max with 64 GB ([Jutsu Studio](https://jutsustudio.com/blog/wan-2-2-mac/)).
- Small models in Draw Things took 20–25 minutes per second of footage on a base M4 ([note.com](https://note.com/stomyyy/n/n71d10a0be99a?hl=en)).
- LTX-2.3 at 4-bit made a five-second clip in 3.5 minutes on an M1 Max, but peaks at 18 GB and specifies 32 GB minimum.
- Wan Animate is not feasible: no MLX port exists.
- [Wan2GP](https://github.com/deepbeepmeep/Wan2GP) documents only NVIDIA and AMD GPUs, with no Apple Silicon support.

**Driving a remote GPU from the Mac works three ways.**

- ComfyUI started with `--listen` and reached over LAN or Tailscale is the most general. It has no authentication and no API stability guarantee ([ComfyUI docs](https://docs.comfy.org/development/deploy/self-hosting.md)).
- Draw Things can offload to its own server on a Linux NVIDIA box, which is the most seamless route from the Mac.
- WanGP exposes an API, an MCP interface and a headless queue mode.

**Is local better than cloud for stills?** For iteration and low volume, yes: the Mac costs nothing per image and holds the character LoRA. For high-volume batches, 20B edit models and larger LoRA training, a remote GPU or an API is faster.

Open question: a 15-minute timing test on the actual Mac (klein 4B and Z-Image Turbo in Draw Things at 1024×1536) would replace every extrapolation above.

## 6. AMD RX 6600 compatibility

The RX 6600 is not officially supported by AMD's compute stack on either Windows or Linux, and it should be treated as an SD 1.5 / SDXL image card at most, not a video card. No dated 2026 benchmark for this exact card was found on any software path.

**The CPU first.** No "i5-14100K" exists in Intel's listings. The likely real chip is an [i3-14100 or 14100F](https://www.intel.com/content/www/us/en/products/sku/236774/specifications.html) (4 cores), or a misremembered i5-14400 or [i5-14600K](https://www.intel.com/content/www/us/en/products/sku/236799/specifications.html). Please read the exact model from Task Manager. None of the three is a bottleneck for GPU diffusion, and all run on DDR4 boards. Only the 14600K is in the group affected by Intel's 13th/14th-generation instability issue; i3 and non-K i5 parts are [listed as unaffected](https://community.intel.com/t5/Processors/Intel-Core-13-14th-Gen-Instability-Update-Future-Products/m-p/1627440).

**Support by route**

| Route | OS | Status for the RX 6600 |
| --- | --- | --- |
| Official ROCm | [Linux](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/native_linux/native_linux_compatibility.html) and [Windows](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html) | Not listed. Only RX 7000, RX 9000 and PRO cards are. |
| ROCm with the 10.3.0 override | Linux | Worked for one ComfyUI user in March 2025. A 2026 guide reports crashes with the override on ROCm 6.4.3 and later ([runaihome](https://runaihome.com/blog/amd-gpu-not-detected-rocm-hsa-override-fix-2026/)). |
| Community ROCm wheels for this chip | Windows | Listed in [WanGP's AMD guide](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/AMD-INSTALLATION.md), which warns attention runs "noticeably slower" on RDNA 2. No user reports found. |
| ComfyUI with ZLUDA | Windows | Works for images on sibling cards. Flux ran at 10–20 s per step on much faster RDNA 2 cards in 2024 ([r/FluxAI](https://lr.sudovanilla.org/r/FluxAI/comments/1eztuch/flux_on_amd_gpus_rdna3_wzluda)). |
| stable-diffusion.cpp on Vulkan | Either | Runs without ROCm. Slowest option; SDXL nearly fills the 8 GB ([issue #761](https://github.com/leejet/stable-diffusion.cpp/issues/761)). |

AMD moved the RX 6000 series to maintenance-mode drivers in October 2025 ([PCWorld](https://www.pcworld.com/article/2958799/radeon-6000-gpus-were-brand-new-3-years-ago-amds-already-dropping-support.html)), so this will not improve.

**WanGP on this card.** The WanGP README now claims RDNA 2 support, on Windows only. Older copies of its AMD guide rated the stronger RX 6800 as "BAD", so this is a recent addition. A 40-GPU test in August 2025 found Radeon cards impractical for Wan 2.2 14B at 480p and above ([Chimolog](https://chimolog.co/?p=108958)).

**What 8 GB allows even on NVIDIA.** An RTX 4060 with 8 GB made a distilled Wan 2.2 clip in 111 s by streaming a 22 GB model through system RAM ([lilting.ch](https://lilting.ch/en/articles/wan22-comfyui-rtx4060-i2v)). The RX 6600 is slower silicon with a less mature software path, so expect a multiple of that if it runs at all.

**Verdict:** worth one time-boxed evening for SDXL images through ComfyUI with ZLUDA. Not worth any setup effort for Wan-class video, quantized or not.

**Tesla M10:** confirmed unsuitable. It is four separate 8 GB Maxwell GPUs ([NVIDIA product brief](https://images.nvidia.com/content/pdf/tesla/Tesla-M10-Product-Brief.pdf)), memory is not pooled, and CUDA 13 dropped Maxwell ([Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/nvidia-to-drop-cuda-support-for-maxwell-pascal-and-volta-gpus-with-the-next-major-toolkit-release)).

## 7. NVIDIA RTX 3090 assessment

A used RTX 3090 runs the whole current open stack, including Wan 2.2 Animate, but it is no longer cheap: US asking prices in November 2026 are about $1,550–2,000, and the full upgrade lands near $2,400–3,250. That is roughly double what older guides imply, and it moves the break-even against cloud far out.

**Reported speeds on a 3090.** Most figures come from secondary blogs without stated method, so read them as ranges.

| Job | Time | Source |
| --- | --- | --- |
| Flux.1 dev image, 1024×1024, 20 steps | 14–26 s | [GigaGPU](https://gigagpu.com/flux-1-on-rtx-3090-benchmark/) |
| Z-Image Turbo image, 8 steps | about 10 s | [Codersera](https://codersera.com/blog/z-image-turbo-install-guide-and-flux-vs-dall-e-comparison/amp/) |
| Wan 2.2 14B, 5 s at 480p, speed LoRA | 2–5 min | Extrapolated from [Chimolog](https://chimolog.co/?p=108958) |
| Wan 2.2 14B, 5 s at 720p, speed LoRA | 5–10 min | Extrapolated from [Chimolog](https://chimolog.co/?p=108958) |
| Wan 2.2 14B, 5 s at 720p, no speed LoRA | 13–19 min | [runaihome guide](https://dev.to/jovan_chan_9500711396d4e6/wan-21-22-and-27-for-local-ai-video-generation-which-gpu-can-actually-run-it-2026-guide-12ka) |
| Wan 2.2 Animate, 5 s at 640×480 | 6–10 min | [Apatero](https://apatero.com/blog/wan22-animate-14b-character-animation-guide-2025), [wan27.org](https://wan27.org/blog/wan-2-2-requirements-guide) |
| LTX-2.3 distilled, 5 s at 720p | about 72 s | [LoreMotion](https://loremotion.pages.dev/blog/ltx-video-2-3-vs-ltx-2) |
| Z-Image LoRA training | about 1 hour | [stablediffusiontutorials](https://www.stablediffusiontutorials.com/2025/11/z-image-turbo-lora-training.html) |

Not found for a 3090: FLUX.2 dev, Qwen Image Edit, lip-sync models, and a measured Wan LoRA training time.

**Why 64 GB of RAM.** Wan 2.2 14B is two 14B models plus a large text encoder, and whatever is not on the GPU sits in system RAM. One guide reports load spikes above 30 GB ([NeuroCanvas](https://neurocanvas-web.pages.dev/blog/install-wan-2-2-comfyui-guide/)). 32 GB works with Q4–Q5 quantized files and a large pagefile; 64 GB removes the reload penalty on every generation. Sourcing here is thin.

**Price and alternatives, November 2026 (US asking prices)**

| Card | VRAM | Price |
| --- | --- | --- |
| RTX 5060 Ti | 16 GB | $770–800 new |
| RTX 5070 Ti | 16 GB | about $1,270 new |
| Used RTX 3090 | 24 GB | $1,550–2,000 |
| RTX 5080 | 16 GB | about $1,580 new |
| Used RTX 4090 | 24 GB | $2,350–3,000 |
| RTX 5090 | 32 GB | $3,340–7,350 |

Sources: [GPU Dojo](https://gpudojo.com/market-notes/2026-11-11-rtx-3090-asks-rise), [GPU Poet](https://gpupoet.com/gpu/market-report/gpu-market-report-november-2026), [Tech Insider](https://tech-insider.org/nvidia-rtx-50-prices-rise-november-2026-rtx-5090-3340/), [BuySellRam](https://www.buysellram.com/blog/nvidia-consumer-gpu-price-report-august-2026/).

The 3090 is still the cheapest 24 GB CUDA card, but its premium over a new 16 GB card is now $800–1,200. In one Wan 2.2 720p test an RTX 5060 Ti 16 GB roughly matched a 3090 ([Chimolog](https://chimolog.co/?p=108958)). 24 GB matters for LoRA training, less-quantized 14B models and Wan Animate at higher resolution. If the work is mostly distilled inference, a new 16 GB card is a defensible cheaper choice. A 24 GB RTX 50 Super is unannounced and rumoured for early 2027 ([PC Gamer](https://www.pcgamer.com/hardware/graphics-cards/schrodingers-gpu-set-for-an-early-2027-release-as-the-dead-alive-24-gb-rtx-5080-super-box-is-shaken-once-more/)).

European private-sale prices are the main gap. Only retailer listings near €2,743 were found ([GPUPrix](https://gpuprix.com/de/eu/gpus/geforce-rtx-3090)), which probably overstate private sales. Check sold listings on eBay.de or Kleinanzeigen before deciding.

**Full upgrade cost (US asking prices)**

| Part | Low | High |
| --- | --- | --- |
| Used RTX 3090 | $1,550 | $2,000 |
| 64 GB DDR4 | $400 | $600 |
| 2 TB NVMe | $300 | $480 |
| 850 W PSU (estimate, not sourced) | $120 | $170 |
| Total | about $2,370 | about $3,250 |

DDR4 and NVMe prices rose sharply in the 2025–2026 memory shortage ([TechRadar](https://www.techradar.com/pro/is-ram-the-new-bitcoin-ddr4-memory-prices-are-rising-so-fast-some-tracker-graphs-are-running-out-of-space-and-i-fear-2026-could-well-see-a-10x-price-rise), [ComputingForGeeks](https://computingforgeeks.com/why-ram-and-storage-prices-increased/)). If the current 32 GB is two 16 GB sticks and the board has four slots, adding a second pair roughly halves the RAM cost.

**Power and fit.** The card draws 350 W, is about 313 mm long and takes three slots ([PCWorld](https://www.pcworld.com/article/3575998/nvidia-geforce-rtx-3090-founders-edition-review.html)). A quality 850 W supply is adequate; sustained system draw is about 500–600 W. Electricity is about €0.11–0.15 per hour under load at €0.25–0.30/kWh, or €0.02–0.03 for a ten-minute clip. The tariff does not drive the decision; capital cost and volume do.

**Buying used.** Ask for a 15-minute load test showing memory-junction temperature below about 100 °C, since half the memory sits on the back of the board. Budget $25–30 for new thermal pads ([OpenClawDC](https://openclawdc.com/blog/how-to-buy-a-used-rtx-3090-safely/)).

## 8. ComfyUI / WanGP integration feasibility

Both ComfyUI and WanGP can sit behind our own job service, and a minimal adapter for either is about one working week. ComfyUI should be the primary backend; WanGP is the low-VRAM fallback. Driving-video motion transfer is genuinely supported in open source, by two current models.

**Can Open Generative AI be the frontend?** Not as it stands; a new adapter is required either way. It has no ComfyUI integration at all. Its WanGP link sends only eight settings (model, prompt, negative prompt, resolution, steps, length, seed, start image), with no field for a reference or driving video, so Wan Animate cannot be reached through it. Its motion-control screens exist only in the web build, which talks only to MuAPI.

**Motion-transfer models**

| Model | Released | Licence | What it does | Needs |
| --- | --- | --- | --- | --- |
| [Wan 2.2 Animate](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate) | Sept 2025 | Apache 2.0 | Animate a character, or replace the performer in the video | Pose, face and mask preprocessing through custom nodes; 77-frame segments |
| [Wan Animate 2](https://github.com/Wan-Video/Wan-Animate-2) | Aug 2026 | Apache 2.0 | Animate a character from the raw driving video, no pose extraction | Core ComfyUI nodes only; ComfyUI 0.36 or later; 16.65 GB int8 model |
| [SCAIL-2](https://github.com/zai-org/SCAIL-2) | June 2026 | MIT / Apache | Animation and replacement, multi-character, mask-driven | Native in ComfyUI; slower |

"Wan Animate 2" is real: a new model from the Wan team with [native ComfyUI support](https://docs.comfy.org/tutorials/video/wan/wan-animate-2). Only animation is documented for it; replacement stays with Wan 2.2 Animate or SCAIL-2. No controlled benchmark compares Animate 2 with SCAIL-2 for dance, so the proof of concept should run both. Community notes report visible quality loss in Wan 2.2 Animate after about three extensions ([wanx-troopers](https://wanx-troopers.github.io/wan-animates.html)). No measured timing or peak VRAM on a 24 GB card was found for either Animate model. Newer Wan flagships (2.5 and later) are reported as API-only, from secondary sources.

[Kijai's WanVideoWrapper](https://github.com/kijai/ComfyUI-WanVideoWrapper) is now a sandbox for the older models. Its own README says to prefer native nodes, and Animate 2 and SCAIL-2 are native-only.

**God Mode V3** is a study reference only. The [reposted JSON](https://wanx-troopers.github.io/workflows/wan/hmm-asd-Wan_Animate_God_Mode_V3.json) has 105 nodes and about 8 custom node packs, labels itself a HearmemanAI "Hideout Exclusive", is sold inside a [$99 product](https://whop.com/hearmemanai/wan-animate-god-mode/), and carries no licence statement.

**The two backends compared**

|  | ComfyUI | WanGP |
| --- | --- | --- |
| Version read | [v0.46.0](https://github.com/Comfy-Org/ComfyUI), 18 Nov 2026 | [v20.00](https://github.com/deepbeepmeep/Wan2GP), 12 Nov 2026 |
| Code licence | GPL-3.0 | Custom [WanGP Community License 2.0](https://github.com/deepbeepmeep/Wan2GP/blob/main/LICENSE.txt) |
| Maintainers | Company-backed, weekly releases | One maintainer, 1,398 open issues |
| Job interface | HTTP plus WebSocket: [submit, progress, history, fetch](https://docs.comfy.org/development/comfyui-server/comms_routes) | Headless CLI, in-process Python API, and a [built-in MCP server](https://github.com/deepbeepmeep/Wan2GP/blob/main/docs/API.md) with job IDs and idempotent retries |
| Job unit | A node-graph JSON we patch per job | One flat settings dictionary per job |
| Motion models | Animate 2 and SCAIL-2 with core nodes | Animate, Animate 2, SCAIL-2, with preprocessing built in |
| Hardware | NVIDIA, AMD, Intel, Apple Silicon | NVIDIA and AMD on Windows or Linux; no Mac path |
| Authentication | None built in; binds to localhost by default | Optional password; separate OAuth for network MCP |
| Adapter effort (my estimate) | 5–8 days minimal, 10–15 hardened | 3–5 days minimal, 7–10 hardened |

The MCP server is part of WanGP itself, not a third-party wrapper, so the "MCP endpoint" claim is accurate.

**Why ComfyUI first**

- **Licence headroom.** Calling ComfyUI as a separate network service keeps our code at arm's length from the GPL (my reading, not legal advice). WanGP's licence allows internal studio use and selling outputs, but forbids offering it to third parties as a paid, ad-supported or hosted service, and requires integrations to disclose WanGP use.
- **Smallest supply-chain surface.** Animate 2 needs no custom node packs.
- **Fastest model support.** Animate 2 and SCAIL-2 were native on their release days.
- **Runs everywhere.** The same adapter works against the Mac, a home GPU box, or a rented pod.

WanGP wins if the studio stays strictly internal and the GPU has 16 GB or less: its memory management and built-in preprocessing then save more time than ComfyUI's ecosystem gives. Keep the adapter interface neutral (submit, status, cancel, fetch) so both fit behind it.

**Risks to design around**

- **Exposure.** A 2026 cryptomining campaign hit more than 1,000 exposed ComfyUI instances ([CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-workload-exposure-cryptomining-20260408/)). Keep it on localhost or Tailscale, never a public port.
- **Custom nodes.** There have been malicious node incidents. Pin versions and install only what a workflow needs.
- **Upgrades.** ComfyUI gives no API stability promise; pin a release tag and keep regression clips.
- **Wrapper licences.** The RunPod worker, ComfyDeploy and ViewComfy are AGPL. [comfyui-api](https://github.com/SaladTechnologies/comfyui-api) and [SwarmUI](https://github.com/mcmonkeyprojects/SwarmUI) are MIT.

**Model licences for commercial video**

| Status | Models |
| --- | --- |
| Clear (Apache or MIT) | Wan 2.1 / 2.2, Wan Animate and Animate 2, SCAIL-2, Qwen Image and Edit, Z-Image, FLUX.1 schnell, FLUX.2 klein 4B |
| Blocked in the EU, UK and South Korea | HunyuanVideo, including its outputs |
| Non-commercial model use | FLUX dev models, InsightFace face models |
| Paid above a revenue threshold | [LTX-2](https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2), at $10M revenue or more |
| AGPL code | YOLOv10 and Ultralytics detectors |

## 9. Persistent AI character strategy

The durable identity asset is the approved reference image set plus a face embedding for quality checks; a LoRA is a derived artefact tied to one base-model family and must be retrained when the model changes. No single technique holds identity, so the library has to layer three: references, a per-model LoRA, and first-frame conditioning for video.

Model churn makes this the central design constraint. Google shut down the Veo 3.1 Preview in the Gemini API on 22 October 2026 and points to Gemini Omni Flash instead ([Google AI Studio docs](https://aistudio.google.com/docs/video)). Whether Flow still serves Veo 3.1 Lite was not checked.

**How each technique holds up**

| Technique | Where identity lives | Reliability | Commercial fit |
| --- | --- | --- | --- |
| Prompt only | Nowhere | Best model scored 4.86 of 5; none fully consistent ([img.ly](https://img.ly/ai-benchmarks/findings/consistency/)) | Fine, but not enough |
| Multi-reference editing (Nano Banana, FLUX.2, Qwen Image Edit) | In each request | Mean face similarity 0.50–0.68; falls with small faces and chained edits ([arXiv 2609.04151](https://arxiv.org/abs/2609.04151), vendor research) | Good; portable across vendors |
| Zero-shot face adapters (IP-Adapter FaceID, InfiniteYou, PuLID) | Adapter plus InsightFace | Mostly FLUX.1 and SDXL era | Poor: non-commercial weights |
| Trained character LoRA | Weights, one base model | Strong when tuned; default settings scored 0.38–0.53 in the same vendor benchmark | Good on Apache-licensed bases |
| Hosted identities (Higgsfield Soul ID, Kling Elements) | Vendor account | Vendor claims only | Not exportable |

Accepting 14 reference images is not a trained character. Nano Banana 2 takes up to 4 character images and 10 object images per request, and Nano Banana Pro takes 5 characters, 6 objects and 3 style references ([Google AI Studio docs](https://aistudio.google.com/docs/image-generation)). These are per-request references, with nothing persisted. Of the hosted features, only Higgsfield Soul ID is a trained identity, built from 20–80 photos ([Higgsfield](https://higgsfield.ai/blog/tools-for-consistent-ai-characters)). [Kling Elements](https://kling.ai/quickstart/klingai-video-3-omni-model-user-guide) are saved reference sets of up to 4 images.

**Build order for a new character**

1. Generate one canonical face and check it does not resemble a real person.
2. Expand it into a character sheet with an editing model, each image made from the canonical face directly, never edit-on-edit. An Apache-licensed [multi-angle LoRA for Qwen Image Edit 2511](https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA) offers 96 camera poses.
3. Gate every sheet image with a face-similarity check, then freeze the approved set.
4. Train one LoRA per base model in use, with varied outfits in the dataset so the LoRA does not bind one outfit.
5. Compose stills from character, outfit and location references.
6. Animate approved stills with first-frame image-to-video, then transfer motion from a driving video.

LoRA training on the Mac is unproven (see A2): [ai-toolkit](https://github.com/ostris/ai-toolkit) expects an NVIDIA GPU. Cloud runs cost roughly $1–5 each on snippet-level pricing. One documented Wan 2.2 character LoRA took 1.3–2.2 hours on an RTX 5090 from 28 synthetic images ([ai-muninn](https://ai-muninn.com/en/blog/train-character-lora-wan22-rtx5090)). The [Wan 2.2 Animate model card](https://huggingface.co/Wan-AI/Wan2.2-Animate-14B) advises against using Wan 2.2 LoRAs with it, so for motion transfer the reference image carries the identity.

**Your failures mapped to controls**

| Failure | Control |
| --- | --- |
| Face changes between scenes | Same approved first frame, character LoRA, per-clip face-similarity gate |
| Clothing changes | Outfit stored as its own reference set; outfit check on sampled frames |
| Extra limbs, bad hands | Hand and pose landmark checks, then reject and re-roll |
| Wrong dance movements | Pose-driven transfer; compare output keypoints with the driving clip |
| Expression drift | Shorter clips; a driving video that carries the expression |
| Face too small in frame | Keep the face large; small faces lost the most identity in measurement |

**Programmatic checks, cheapest first**

- **Face identity:** cosine similarity of each output face against the mean embedding of the approved set. Use [AuraFace](https://huggingface.co/fal/AuraFace-v1) (Apache 2.0); the default InsightFace models are [non-commercial](https://github.com/deepinsight/insightface).
- **Anatomy:** [MediaPipe hand landmarks](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker) (21 points per hand) and pose landmarks. Treat low confidence as a reject signal.
- **Outfit:** embedding similarity of the person crop against the outfit reference. No validated thresholds were found.
- **Motion:** limb-normalised keypoint similarity between the driving and output frames.
- **Vision-model judge:** second opinion only. Papers show general vision models trailing specialised ones on same-person and anatomy checks ([arXiv 2510.14866](https://arxiv.org/html/2510.14866v1)).

Thresholds must be calibrated per character on about 50 good and 50 bad hand-labelled outputs. The literature only suggests reviewing below about 0.5 and passing above 0.6–0.7.

**Character Identity Library layout**

Updated: PixlStash, found after this section was written, is an open-source character manager for stills and LoRA datasets (see A2). It can hold the approved references, identity embeddings and LoRA records below; the rest stays a thin layer of our own in SQLite and JSON sidecars.

- `character.json`: description, stated adult age, version, resemblance-check result.
- `refs/approved/`: content-hashed canonical face, angle sheet, expressions, hands, each with its generation sidecar.
- `identity/`: anchor embedding per embedding model, with calibrated pass, review and reject thresholds.
- `loras/<base model>/`: file hash, exact base model, trainer config, dataset manifest, trigger word, cost.
- `remote_identities/`: vendor element IDs and the local references that built them.
- `outfits/`, `locations/`, `motion_library/`: reference sets, each with licence and provenance.
- `generations` table: one append-only row per output, linking character version, every input hash, backend, model version, cost, check scores and review decision.

Keep the database as the record. Metadata embedded in PNG files is stripped by re-encoding and [can leak API keys](https://trufflesecurity.com/blog/api-keys-leaking-in-png-metadata-of-ai-images).

**Disclosure is effectively mandatory.** YouTube requires disclosure of realistic AI content and may label it automatically ([YouTube Help](https://support.google.com/youtube/answer/14328491)). EU AI Act Article 50 has applied since 2 August 2026, per law-firm summaries ([Faegre Drinker](https://www.faegredrinker.com/en/insights/publications/2026/7/eu-ai-act-commission-confirms-transparency-code-of-practice-as-adequate-and-publishes-final-version-of-its-guidelines-on-transparency-obligations)). Platform rules on suggestive content for AI personas were not researched.

## 10. Security and licensing risks

Do not install the released Open Generative AI desktop build, and do not expose its web build to a network. The licensing picture for our own stack is clean as long as a short list of non-commercial models stays out. Findings are from reading code and public advisories; nothing was run or tested.

**Security findings in Open Generative AI**

| Area | Finding |
| --- | --- |
| API key storage | Plaintext in browser storage, also copied to a script-readable cookie valid for one year. No keychain. |
| Authentication | None. The web and Docker build exposes eight open pass-through routes to MuAPI. The Docker image runs as root. |
| File uploads | Sent to MuAPI and on to its providers. The upload relay accepts any S3 bucket hostname as a target. |
| Known CVEs | Unrestricted upload ([CVE-2026-90603](https://osv.dev/vulnerability/CVE-2026-90603)), fixed 4 Aug 2026. Stored XSS in history rendering ([CVE-2026-90602](https://osv.dev/vulnerability/CVE-2026-90602)), reported 3 Aug and merged only on 16 Nov 2026. |
| Open report | [Issue #393](https://github.com/Anil-matcha/Open-Generative-AI/issues/393), 7 Nov 2026, claims two desktop weaknesses chainable to code execution. Unanswered; not verified. |
| Desktop app | Context isolation is on, but the page can set an arbitrary Python path and have it launched, or read any local file and upload it. Any script injection plausibly becomes local code execution (my reading of the code). |
| Released v2.0.0 binary | Still ships with web security disabled, the XSS, and Electron 33 |
| Runtime download | Fetches an engine binary with no checksum check, strips the macOS quarantine flag with `xattr -cr`, and runs it |
| Security process | No security policy; a pull request adding one was closed unmerged |
| Telemetry | No analytics SDK found. MuAPI receives every prompt, upload and output. |

The quarantine stripping and the ad-hoc signed build conflict directly with your rule against bypassing Gatekeeper.

**Licences**

| Component | Licence | Commercial note |
| --- | --- | --- |
| Open Generative AI | MIT | The licence file was added on 12 Jun 2026; the v2.0.0 tag has none |
| Vibe-Workflow, Open-AI-Design-Agent | MIT | Canvas and UI only; execution is MuAPI's closed service |
| Open-Poe-AI | "MIT" in its README only | No licence file |
| stable-diffusion.cpp | MIT | Clear |
| ComfyUI | GPL-3.0 | Clear when called as a separate service (my reading, not legal advice) |
| WanGP | [Custom community licence](https://github.com/deepbeepmeep/Wan2GP/blob/main/LICENSE.txt) | Internal and studio use and selling outputs are free; hosting it for others needs a commercial licence |
| Wan family, SCAIL-2, Qwen Image, Z-Image, FLUX.2 klein 4B | Apache 2.0 or MIT | Clear |
| FLUX dev models, FLUX.2 klein 9B | Non-commercial | Keep out, or buy a licence |
| HunyuanVideo | Tencent community licence | Does not apply in the EU, UK or South Korea; keep out |
| InsightFace models, IP-Adapter FaceID, InfiniteYou | Non-commercial | Keep out; use AuraFace for identity checks |
| YOLOv10, Ultralytics | AGPL | Avoid in our own service code |

**MuAPI terms.** Per its [terms](https://muapi.ai/terms), you own the outputs, under Indian law. Nudity, sexually explicit content and deepfakes are prohibited, which contradicts the repository's "no content filters" marketing. Outputs are stored for 30 days and uploads pass to providers such as Replicate and fal. The terms were read through a summarising tool, so re-read them before relying on a clause.

**Risks in the stack we would build**

- **ComfyUI has no authentication.** Bind it to localhost and reach it by SSH tunnel or Tailscale.
- **Custom nodes are a supply-chain risk.** Prefer workflows that need only core nodes, and pin everything else.
- **API keys** belong in the macOS keychain or an environment file outside the repository, never in output metadata.
- **Reposted workflows** such as God Mode V3 carry no reuse licence. Study them; do not ship them.
- **Motion references** must be clips you own or have licensed, recorded in the motion library.
- **Realistic synthetic people** must be disclosed on YouTube, TikTok and Meta, and the canonical face must not resemble a real person.

## 11. Cloud versus local cost comparison

On cost alone, renting a GPU by the hour beats buying one: at today's hardware prices an owned RTX 3090 never pays back against a rented 3090 at about $0.22 per hour. Owning only wins against premium APIs at volume, or for reasons other than price.

Prices are USD list prices read on 19 November 2026. The per-clip GPU times behind the rented and local columns are assumptions (6–15 minutes per 10 s dance clip, 3–15 minutes per 8 s video, 45 s per image), because no reliable Wan Animate benchmark on a 3090 was found. One hour on a rented GPU would replace them with measurements.

**Cost per unit**

| Unit | Premium API | Cheap hosted open model | Rented RTX 3090 | Local electricity |
| --- | --- | --- | --- | --- |
| One image | $0.12–0.15 ([Nano Banana Pro](https://fal.ai/models/fal-ai/nano-banana-pro/edit)) | $0.03–0.045 (Qwen, Nano Banana 2.1, Seedream 5 Pro) | about $0.003 | about $0.0015 |
| One 8 s video | $0.67–2.42 (Kling 3.0, [Seedance 2.0](https://fal.ai/models/bytedance/seedance-2.0/reference-to-video)) | $0.20–0.56 (Wan 2.6 flash, [Gemini Omni Flash](https://aistudio.google.com/docs/pricing)) | $0.01–0.06 | $0.006–0.03 |
| One 10 s dance clip | $1.26–1.68 ([Kling Motion Control](https://fal.ai/models/fal-ai/kling-video/v3/pro/motion-control)) | $0.30–0.80 ([Wan 2.2 Animate](https://fal.ai/models/fal-ai/wan/v2.2-14b/animate/move)) | $0.02–0.06 | $0.01–0.03 |

A mixed month of 60 dance clips, 60 videos and 300 images costs about $181 on premium APIs, $74 on the cheapest APIs, $14 on a rented 3090, and $4 in local electricity.

**Break-even for buying hardware**

Units per month needed to pay back the purchase in 12 or 24 months. The $1,300 column is the original budget; $2,800 is the midpoint of today's real upgrade cost.

| Cloud option replaced | $1,300, 12 / 24 months | $2,800, 12 / 24 months |
| --- | --- | --- |
| Kling Motion Control pro, $1.68 per clip | 66 / 33 clips | 141 / 71 clips |
| Kling Motion Control standard, $1.26 | 88 / 44 clips | 190 / 95 clips |
| Hosted Wan Animate 720p, $0.80 | 141 / 70 clips | 303 / 152 clips |
| Nano Banana Pro images, $0.134 | 821 / 410 images | 1,768 / 884 images |
| Higgsfield Ultra, $129 per month, dropped outright | 10.4 months | 22.4 months |
| Rented RTX 3090, $0.22 per hour | Never in 12; about 18 hours a day for 24 | Never |

**Rented GPUs**

| Provider | RTX 3090 | RTX 4090 | RTX 5090 |
| --- | --- | --- | --- |
| [RunPod](https://www.runpod.io/pricing) Community, per hour | $0.22 | $0.34 | $0.69 |
| [Vast.ai](https://vast.ai/pricing) median, per hour | about $0.215 | about $0.485 | about $0.44 |

RunPod's Secure tier is about double. Serverless 24 GB is $0.75 per hour billed per second, cold starts included. A 100 GB model volume is about $7 a month, and ready ComfyUI and Wan templates exist.

**The backends you asked about**

| Backend | Price signal | Automation API | Note |
| --- | --- | --- | --- |
| Google Veo 3.1 / Flow | 10, 20 or 100 Flow credits per 8 s clip; AI Pro is $19.99 for 1,000 credits | No official Flow API found | Veo 3.1 preview models were [shut down in the Gemini API](https://aistudio.google.com/docs/video) on 22 Oct 2026 |
| Gemini Omni Flash | about $0.07 per second at 720p, $0.56 per 8 s | Yes | Google's replacement; 9:16, audio, up to 6 references, SynthID on every output |
| Kling | $0.14 per unit; Motion Control 0.9 or 1.2 units per second, up to 30 s | Yes, as a $700 prepaid pack valid 180 days ([Flexprice](https://flexprice.io/pricing-index/kling-ai)) | fal resells at $0.168 per second with no minimum |
| Seedance 2.0 / 2.5 | $0.11–0.30 per second at 720p by reseller | Yes | Official docs refuse reference images with real human faces: a risk for photoreal fictional characters |
| Hosted Wan 2.2 Animate | $0.08 per second at 720p on fal and [WaveSpeed](https://wavespeed.ai/models/wavespeed-ai/wan-2.2/animate) | Yes | fal will remove the model on 4 Jan 2027 |
| MuAPI | Kling 3.0 Standard $0.14 per 5 s; Nano Banana Pro $0.12; Wan 2.2 Animate $0.35 per generation ([pricing](https://muapi.ai/pricing)) | Yes | Aggregator run by Vadoo Internet Services (India) |
| Higgsfield | Starter $15 / 200 credits, Plus $49 / 1,000, Ultra $129 / 3,000 ([Higgsfield](https://higgsfield.ai/blog/higgsfield-pricing-explained)) | Separate dollar-balance API | No Motion Control or Soul ID price published |

**On MuAPI specifically.** Its prices are low: Kling 3.0 Standard is about a third of Kling's own list price. Its [terms](https://muapi.ai/terms) prohibit nudity, sexually explicit content and deepfakes, credits are non-refundable, liability is capped at $100, and there is no service-level commitment. No independent reviews were found, and its competitor-price comparisons are wrong for fal. White-label plans are $49, $149 and $499 a month, which you do not need.

**What this means**

1. Do not buy hardware yet. Rent a 3090 or 4090 for the proof of concept and measure real minutes per clip.
2. At 60–150 dance clips a month, a rented pod costs single-digit dollars a month in compute.
3. Buying is justified by availability, privacy, no content filters and no upload step, not by price.
4. Stills belong on the Mac, where they are free.

Several official pricing pages did not render and are covered by dated secondary sources: Higgsfield, Kling developer pricing, BytePlus and Vast.ai's live grid.

## 12. Recommended architecture

Recommended: Option C, a minimal standalone studio, built as a thin layer over existing open-source engines. Open Generative AI contributes almost nothing reusable to it.

| Option | What you get | What it costs | Verdict |
| --- | --- | --- | --- |
| A. Fork Open Generative AI | 16 studio screens, all wired to MuAPI | Rewrite the data layer, add a job system, storage and characters, then track an upstream that ships 46 commits a month for MuAPI's needs | No |
| B. Extract modules | About 2,500 lines of MIT local-engine code. Its sd.cpp runner targets the runtime that is unreliable on the Mac; its WanGP client sends eight settings. The workflow builder executes on MuAPI's servers. | Little to extract | Only as reading material |
| C. Minimal standalone studio | Exactly the eight functions you listed, on backends you control | About three weeks for a first version (my estimate) | Yes |

```text
+----------------------+   +---------------------------+   +---------------------------+
| Mac M4 Pro           |   | GPU box or rented pod     |   | Cloud APIs                |
| Draw Things or mflux |   | ComfyUI, pinned release   |   | fal, Kling, Gemini        |
| Z-Image, FLUX.2      |   | image-to-video, Animate 2 |   | paid baseline and overflow|
| klein 4B             |   | SCAIL-2, LoRA training    |   | priced per clip           |
| stills, ref. edits   |   | WanGP as low-VRAM fallback|   | nothing to host           |
+----------^-----------+   +-------------^-------------+   +-------------^-------------+
           |                             |  jobs down, media back        |
           v                             v                               v
+---------------------------------------------------------------------------------------+
| AI Generation Studio core: ours to build                                              |
|                                                                                       |
|  Character library   |  Job service         |  Quality checks   |  History and cost   |
|  approved references,|  submit, poll,       |  face similarity, |  one row per output:|
|  LoRAs per base      |  cancel, fetch; one  |  hands and pose,  |  inputs, model,     |
|  model, outfits,     |  adapter per backend |  motion match     |  seed, time, cost,  |
|  motions             |                      |                   |  scores             |
+-------------------+-------------------------------------------------------------------+
                    |
                    v
+--------------------------------------+      +----------------------------------------+
| Export folder                        |      | FilmCraft: existing, unchanged         |
| media file plus a JSON sidecar:      +----->| edit, captions, music and final export |
| character, inputs, model, seed, cost |      | no change to the current pipeline      |
+--------------------------------------+      +----------------------------------------+
```

*Recommended architecture: three backends, one core, FilmCraft unchanged. Only the middle layer is ours to build; the rest is reused.*

The studio core only routes jobs and keeps records; every model runs in an engine someone else maintains, and FilmCraft stays the editor.

**Reuse, do not rebuild**

| Need | Reuse | Licence |
| --- | --- | --- |
| Stills on the Mac | [Draw Things](https://github.com/drawthingsai/draw-things-community) command line and HTTP API, or [mflux](https://github.com/mflux-community/mflux) | GPL-3.0 engine (Draw Things); mflux licence not checked |
| Video and motion engine | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) called over its HTTP API | GPL-3.0, at arm's length |
| Workflows | Official [Comfy templates](https://github.com/Comfy-Org/workflow_templates) for Wan 2.2 image-to-video, Wan Animate 2 and SCAIL-2 | With ComfyUI |
| Low-VRAM fallback | [WanGP](https://github.com/deepbeepmeep/Wan2GP) over its MCP server | Custom; internal use only |
| Models | Wan 2.2, Wan Animate 2, SCAIL-2, Z-Image, FLUX.2 klein 4B, Qwen Image Edit | Apache 2.0 or MIT |
| LoRA training | [ai-toolkit](https://github.com/ostris/ai-toolkit) on a rented GPU | MIT |
| Face identity check | [AuraFace](https://huggingface.co/fal/AuraFace-v1) | Apache 2.0 |
| Hand and pose checks | [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker) | Apache 2.0 |
| Cloud overflow and baselines | fal, Kling and Gemini APIs behind the same adapter interface | Per-use |
| Editing and export | FilmCraft, FFmpeg, Kokoro, Whisper, as today | Unchanged |

**Build ourselves (my estimates)**

| Piece | Effort |
| --- | --- |
| Job service with a ComfyUI adapter | 5–8 days |
| Character Identity Library: PixlStash on trial plus our own thin layer (see A2) | 3–5 days |
| Quality checks: face, hands, pose, motion | 3–4 days |
| One cloud adapter (fal) | 1–2 days |
| Cost tracking and export to FilmCraft | 1–2 days |
| Mac stills adapter (Draw Things) | 1–2 days |

Start without a custom interface: a command-line tool and job files, with the ComfyUI and Draw Things screens for manual work. Add a web interface only once the job files have settled.

It lives in its own repository, outside both Creator OS and the Faceless YouTube project, and hands over only finished files.

## 13. Minimum viable proof-of-concept plan

The five tests can be run in about four working days for under $20 of rented GPU and API spend, without buying hardware and without Open Generative AI. Nothing below has been run; each step that needs your approval is marked.

| Test | Backend and model | Hardware | Pass criterion |
| --- | --- | --- | --- |
| 1. Local image generation | Draw Things with Z-Image Turbo and FLUX.2 klein 4B; three stills of one character built from one canonical face by multi-reference edit | Mac M4 Pro | Three stills a reviewer accepts as the same person; face similarity to the canonical face recorded; under 2.5 minutes per still |
| 2. Reference-based video | ComfyUI with Wan 2.2 image-to-video 14B and a speed LoRA; one approved still as first frame; 5 s vertical | Rented RTX 3090 or 4090 | Identity holds for the full clip on sampled frames; time and memory recorded |
| 3. Dance motion transfer | ComfyUI with Wan Animate 2 and SCAIL-2, same character still, same licensed 10 s dance clip; one Kling Motion Control clip as the paid baseline | Rented GPU, plus one API call | The output follows the driving choreography on keypoint comparison; hands and limbs pass the landmark check; the better of the two open models is chosen |
| 4. Local and remote switching | One small job script with a backend address setting; the same job sent to ComfyUI on the Mac and on the rented pod | Both | The same job file runs on both with only the address changed |
| 5. Export | Output file plus a JSON sidecar written to a staging folder, checked with ffprobe, then imported into a scratch FilmCraft project | Mac | 1080×1920, 30 fps, plays in FilmCraft; sidecar lists character, inputs, backend, model version, seed, time and cost |

**Recorded for every test:** backend and model version, hardware, wall time, peak VRAM and RAM, API or GPU cost, a fidelity note with the similarity scores, and every error or limitation hit.

**Order of work**

1. **Day 1, Mac.** Test 1. This also replaces the extrapolated Mac timings with measurements.
2. **Day 2, rented pod.** Bring up a pinned ComfyUI release with the official templates, reachable only over an SSH tunnel. Run test 2.
3. **Day 3, same pod.** Test 3, including the paid baseline clip.
4. **Day 4, Mac.** Tests 4 and 5, then a one-page results table.

**Approvals needed before starting**

- [ ] Install Draw Things on the Mac (signed App Store app; no security controls changed).
- [ ] Download Mac image models, about 15–25 GB.
- [ ] Rent a GPU pod for about 6–10 hours, roughly $2–5, plus about $7 for a month of model storage.
- [ ] Download video models onto the pod, about 60–80 GB (on the pod, not the Mac).
- [ ] Spend about $2–5 on hosted baseline clips through fal.
- [ ] Supply one dance clip you own or have licensed, and one approved character image.

**Kept out of scope**

- No change to the existing production code or FilmCraft projects; the export test uses a staging folder and a scratch project.
- No LoRA training. It is the first follow-up if reference-only identity scores too low in tests 1–3.
- No install of Open Generative AI. Its macOS build downloads an engine binary with no checksum verification and strips the quarantine flag from it, which your restrictions rule out.

**Decision the results feed**

- Minutes per clip on the rented card set the real break-even for buying a GPU.
- Whichever of Animate 2 and SCAIL-2 wins becomes the default motion engine.
- If neither open model matches the Kling baseline, motion transfer goes to the API and only stills and image-to-video stay self-hosted.

## 14. GO / CONDITIONAL GO / NO-GO

NO-GO on Open Generative AI as a foundation; CONDITIONAL GO on building our own minimal studio, with the condition being the proof of concept in section 13.

| Decision | Recommendation | Why |
| --- | --- | --- |
| Fork or adopt Open Generative AI | NO-GO | A MuAPI client with no provider layer, job system or characters, and open security problems |
| Extract its modules | NO-GO | Nothing worth extracting beyond reading its WanGP client |
| Use MuAPI as one cloud backend | Optional | Cheap and has a real API, but one aggregator with no service commitment; not needed for the plan |
| Build a minimal standalone studio (Option C) | CONDITIONAL GO | Engines, models and licences are all in place; about three weeks of our own code |
| Local stills on the Mac | GO | Free per image; needs only a timing test |
| Video or motion on the RX 6600 | NO-GO | Unsupported card, 8 GB |
| Buy an RTX 3090 now | NO-GO for now | $2,400–3,250 all-in; a rented card at $0.22 per hour is cheaper at any realistic volume |
| Tesla M10 | NO-GO | Four separate old 8 GB GPUs |

**Conditions that turn the conditional GO into a GO**

1. Test 3 shows an open model (Wan Animate 2 or SCAIL-2) following a licensed dance clip with acceptable hands, limbs and identity.
2. Tests 1 and 2 hold the character's face above a calibrated similarity threshold across three stills and one clip.
3. Measured cost per accepted clip, including re-rolls, stays well under the hosted price of about $0.80–1.68.

If condition 1 fails, the fallback is still a GO in reduced form: self-hosted stills and image-to-video, with motion transfer bought per clip from Kling or a hosted Wan endpoint through the same adapter.

**Revisit the hardware decision** once the proof of concept gives real minutes per clip, and again if a 24 GB RTX 50 Super ships or used 3090 prices fall back toward $1,000.

## Addendum A1. Image consistency versus video identity preservation

A perfect still does not protect the character in motion: image-to-video receives the identity in one frame and must then keep it, and the usual failure is drift toward an "average" face. The addendum research (19 November 2026) is read-only like the main report; nothing was installed, downloaded or rented.

**Two different problems**

|  | Image consistency | Video identity preservation |
| --- | --- | --- |
| Question | Does a new still show the same person? | Does the person stay the same across every frame? |
| Identity carrier | References or a LoRA, at full resolution | Usually one first frame, then the model's prior |
| What goes wrong | Face or outfit changes between stills | Face, age and hair drift during the clip, most on head turns and small faces |
| Fixed by | Multi-reference editing, a character LoRA | More identity signal per frame: bigger face, references, motion transfer, best-of-N selection |

**Why the face changes and looks older**

- **Research names the mechanism.** The [IPRO paper](https://arxiv.org/html/2510.14255) (CVPR 2026) says identity is present in the first frame and the failure is keeping it, citing small faces, large motion, error accumulation and drift toward an average face.
- **Small faces lose the most.** On IPRO's small-face set, Wan 2.2 14B scores 0.578 face similarity and Wan 2.2 5B scores 0.379 (author-reported).
- **Your format is the worst case.** In a 720×1280 full-body shot the head covers roughly 6 × 9 latent tokens on a 14B-class model (my arithmetic). Skin texture and other age cues sit below that scale, so the model fills them in from its prior.
- **Veo 3.1 Lite has only the first frame.** Third-party documentation says the Lite tier has no reference-image mode and no extension ([Eachlabs](https://www.eachlabs.ai/blog/veo-3-1-lite-things-to-know)), so nothing else carries the character.
- **Others see drift on Google's models too.** A July 2026 Google forum thread reports faces replaced "by a random person" on Lite, standard Veo and Omni Flash ([thread](https://discuss.ai.google.dev/t/major-identity-drift-and-character-consistency-failure-in-video-to-video-generation/173742)).

No report was found that specifically documents Veo making subjects look older, so the ageing you see is consistent with the mechanism above but is not independently confirmed.

**Safety filtering is not the cause.** Google documents blocking young-looking or celebrity faces, not altering them ([Vertex AI guidelines](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/responsible-ai-and-usage-guidelines)). AI-generated adult avatars have been falsely blocked as minors ([forum thread](https://discuss.ai.google.dev/t/veo-3-1-blocking-images-of-our-own-ai-avatar-generated-using-nano-banana-pro/114368)). No evidence of deliberate ageing was found.

**What holds each attribute in motion**

| Attribute | What helps |
| --- | --- |
| Face | A larger face in frame, 720p over 480p, reference images beside the first frame, picking the best of several generations by face similarity |
| Apparent age | The same measures, plus a stated age in the prompt. Watch skin texture: smoothing reads younger, added detail reads older (see A3) |
| Hairstyle | Visible from several angles in the references, so head turns are not invented |
| Outfit | The outfit in the first frame and in a reference; motion transfer, which keeps the character image as the carrier |

No controlled comparison exists of reference mode against first-frame mode on Flow or Omni, which is why it belongs in the test in A5.

**How to measure it**

- **Face:** per-frame similarity to the reference with [AuraFace](https://huggingface.co/fal/AuraFace-v1) (Apache 2.0).
- **Age:** [MiVOLO v2](https://huggingface.co/iitolstykh/mivolo_v2) is the most accurate estimator found, at about 4 years mean error, but its weights are CC BY-NC. Apache-licensed alternatives only give coarse age bands.
- **A 5–10 year shift** is detectable only as a paired, frame-averaged difference between reference and clip, against a measured noise floor (my inference; no study validates age estimators on generated or small video faces).
- **Hair and outfit:** embedding similarity on masked person crops, as the AnyID and IdentityFlow evaluations do.

## Addendum A2. PixlStash and character LoRA training

PixlStash is a real open-source character manager for stills and LoRA datasets, so the main report's finding that none exists no longer holds. Adopt it on trial as the curation layer, and keep a thin layer of our own for video, hosted outputs and governance. It was read at commit [c118366](https://github.com/Pikselkroken/pixlstash/tree/c118366f3452a079977b30337dafedd5eab2095a) (19 Nov 2026) and not installed or run, so every claim is what the code says, not observed behaviour.

**What it is**

| Item | Finding |
| --- | --- |
| Form | Local image and video library: desktop app with an Apple Silicon build, also a headless server, Docker image and pip package. Not a ComfyUI extension; a separate MIT node pack links the two. |
| Stack | Python and FastAPI with SQLite; Vue frontend |
| Version | v2.0.1, 16 Nov 2026; 157 releases since March 2026, and only the newest line gets fixes |
| Health | 139 stars, 26 open issues. One maintainer wrote about 96% of 8,409 commits. Large test suite: 249 backend test files, with CI. |
| Licence | Backend GPL-3.0, frontend and scripts MIT. A contributor agreement reserves the owner's right to sell proprietary plugins. |
| Privacy defaults | Binds to localhost; telemetry and update checks are opt-in; exports strip generation metadata. The first run downloads models. |

**What the code does for characters**

- Characters are first-class records, each with a frozen reference cluster of face embeddings.
- Likeness is scored against up to 10 reference faces, through an API and a ComfyUI "Face Likeness Gate" node.
- Each training run stores its ai-toolkit config, the trainer's commit, and a dataset snapshot with a hash and caption per file. LoRAs attach to characters by file hash.
- ComfyUI and A1111 provenance is captured per picture: prompt, models, LoRAs, seed and workflow hashes.
- It also has an append-only operation log, snapshots, a command line and an MCP server.

**What it lacks**

- Structured character fields such as age, version and approval; any age estimation.
- Per-frame video checks: video faces are sampled at only 3–4 frames per clip.
- Provenance for hosted-API outputs, and records of vendor-side identities such as Kling Elements.
- Training presets for Wan 2.2, Qwen, Z-Image Base or FLUX.2 klein 4B.
- Training on the Mac: its built-in trainer needs an NVIDIA ai-toolkit install, though externally trained runs can be imported.

**Two things to set before first use**

1. Switch the face model to AuraFace in the config before the first import. The default is InsightFace, which is non-commercial.
2. Keep one library on one face model. An open bug ([issue #763](https://github.com/Pikselkroken/pixlstash/issues/763)) means likeness search does not filter by which model made an embedding.

**How it fits the Character Identity Library**

| Need from section 9 | PixlStash | Our own thin layer |
| --- | --- | --- |
| Approved references, character sheets | Yes |  |
| Face-likeness scoring of stills | Yes |  |
| LoRA dataset and training-run records | Yes |  |
| Still-image generation provenance | Yes, for ComfyUI and A1111 | Hosted-API outputs |
| Character governance: age, version, approval |  | Yes |
| Per-frame video identity and age curves |  | Yes |
| Video and hosted generation log, cost, publication status |  | Yes |
| Vendor-side identities |  | Yes |

Link the two by content hash, not by database row. Exit cost is low: files stay on disk and the databases are plain SQLite. The single-maintainer pace is the main risk, so pin version 2.0.1. Comparable tools found in a quick scan (TagGUI, qapyq, Diffusion Toolkit, Immich, Hydrus) are taggers or general media managers; none combines characters, likeness and training records.

**Character LoRA training**

| Base model | Licence | Commercial use |
| --- | --- | --- |
| Z-Image Turbo and Base | Apache 2.0 | Yes |
| FLUX.2 klein 4B | Apache 2.0 | Yes |
| Qwen-Image, 2512, Edit 2511 | Apache 2.0 | Yes |
| Wan 2.2, all checkpoints | Apache 2.0 | Yes |
| SDXL | OpenRAIL++ | Yes |
| FLUX.2 klein 9B, FLUX.2 dev | FLUX Non-Commercial | No |
| Qwen-Image-2.1 | Qwen Research Licence | No |
| Krea 2 | Community licence | Only below $1M company revenue |
| LTX-2 family | Community licence | Paid at $10M revenue or more |

- **Trainer:** [ai-toolkit](https://github.com/ostris/ai-toolkit) covers every candidate. [musubi-tuner](https://github.com/kohya-ss/musubi-tuner) covers Wan 2.2 14B, Z-Image, FLUX.2, Qwen and Krea 2.
- **Recipe:** published defaults converge on rank 32, learning rate 1e-4, 2,000–3,000 steps and 20–40 varied images with a unique trigger word. Qwen uses rank 16 and 5e-5.
- **One measured 24 GB run:** Z-Image Base on an RTX 3090, 33 images, 3,000 steps, about 21 GB VRAM, 3.5 hours; the 1,750-step checkpoint was already enough ([note.com](https://note.com/mon38/n/n39aa090e5e71?hl=en)).
- **Outfit is a captioning decision.** In that run an uncaptioned blazer was learned as part of the character. Whatever is constant and uncaptioned gets absorbed. To keep outfits free, vary them and name them in every caption; the same applies to hairstyle.
- **Cost:** roughly $1–2 per run on a rented RTX 3090 or 4090. fal charges $2.26 per 1,000 steps for Z-Image Turbo.
- **Apparent age:** no tested guidance exists. Using only age-consistent, unretouched images and stating the age in captions is reasoning, not evidence.

**Does a LoRA help in video?** Unproven. The documented path is an image-only Wan 2.2 LoRA ([ai-toolkit example](https://github.com/ostris/ai-toolkit/blob/main/config/examples/train_lora_wan22_14b_24gb.yaml)). Practitioners agree the low-noise model carries the face and the high-noise model carries structure and motion, and that a high-noise LoRA can override an image-to-video start frame. No source measures whether a Wan character LoRA reduces face or age drift across a clip. That is the most valuable experiment to run ourselves, as the second phase after A5.

**On the Mac.** Draw Things and mflux can now train LoRAs for Z-Image and FLUX.2 klein, but no timing exists for an M4 Pro with 24 GB, and no Mac tool trains Wan.

## Addendum A3. Image identity editing

Qwen Image Edit 2511 is the only route that is commercially clean end to end, and it holds likeness best when run without its speed LoRA; PuLID should be dropped. No source measured face similarity, apparent age, hair or outfit retention for any of these routes, so every quality rating below rests on user reports and author claims.

| Route | What it is | Identity reports | Licence for a monetised channel | Fits 24 GB | Test candidate |
| --- | --- | --- | --- | --- | --- |
| [Qwen Image Edit 2511](https://huggingface.co/Qwen/Qwen-Image-Edit-2511) | 20B open edit model | Rated above klein 9B for likeness in the most detailed user report, only when non-distilled | Apache 2.0, including its speed LoRA and quantised builds | Yes on NVIDIA at fp8; about 26 GB RAM plus VRAM combined | Yes |
| [FLUX.2 klein 9B](https://fal.ai/models/fal-ai/flux-2/klein/9b/edit) | 9B edit model, up to 4 references | A statistical tie with Qwen 2511 on the open editing arena | Weights are non-commercial; needs a paid BFL licence, or use a hosted endpoint | Yes; the fp8 file is 9.4 GB | Yes, hosted for production |
| [Krea 2 Identity Edit](https://huggingface.co/conradlocke/krea2-identity-edit) | A community LoRA on Krea 2, not a Krea product; needs a custom node pack | Users rate v1.2 above klein 9B, and it tends to keep the reference clothing | v1.2: allowed under $1M annual revenue. V2: non-commercial only | Yes, but sensitive to quantisation | Yes, v1.2 only |
| PuLID | Face-only identity adapter | Not working on FLUX.2 | Depends on non-commercial InsightFace and FLUX.1 dev | Yes | No |

**Qwen Image Edit 2511: how to run it for likeness.** One detailed practitioner report ([Reddit](https://www.reddit.com/r/StableDiffusion/comments/1tqm8ic/)) gives the settings that matter:

- Run 20–30 steps without the 4-step Lightning LoRA, which makes skin look like plastic. The stock ComfyUI template runs Lightning by default.
- Use the fp8 weights, not a GGUF quantisation.
- Feed references at full size. The stock ComfyUI node shrinks them to one megapixel with a blurring filter.
- Reported speed is 38–52 s per one-megapixel edit on an RTX 5090.

Its successor, Qwen-Image-2.1 (September 2026), is under the Qwen Research License, which is non-commercial. That corrects section 5, which listed it as Apache.

**FLUX.2 klein 9B: the licence in detail.** The FLUX Non-Commercial License allows commercial use of outputs but excludes revenue-generating activity from the grant, and BFL's [licensing page](https://bfl.ai/licensing) says media and content companies need the commercial licence. No price is published. Evaluation in a non-production setting is allowed. Hosted klein 9B costs $0.011 per megapixel on fal, listed there as cleared for commercial use; BFL's own API terms were not read. FLUX.2 klein 4B remains Apache 2.0.

**Krea 2 Identity Edit: weak points.** It is sensitive to quantisation and to inputs above about one megapixel, pose changes are sometimes ignored, and one user of v1 reported faces coming out as "old grannies" ([Reddit](https://www.reddit.com/r/StableDiffusion/comments/1uq1hz0/)). V2's commercial use needs a written licence from the author, case by case.

**PuLID: why to drop it.** The official [PuLID for FLUX](https://github.com/ToTheBeginning/PuLID/blob/main/docs/pulid_for_flux.md) has been frozen since October 2024, works only on FLUX.1, and handles the face only, not hair, outfit or body. The new ComfyUI-PuLID-Flux2 launched on FLUX.1 weights, and two independent reports say its later "native" weights have untrained layers that the code does not load, with no visible effect ([issue #22](https://github.com/iFayens/ComfyUI-PuLID-Flux2/issues/22)).

**Why stills change age, and what users report helps**

- **Skin texture drives perceived age in both directions.** Distilled, low-step sampling smooths skin and reads younger; extra steps, detail passes and upscalers add texture and read older ([Reddit](https://www.reddit.com/r/StableDiffusion/comments/1v2sfs8/), one small thread).
- **Small faces and chained edits lose identity.** Similarity fell from about 0.71 to 0.56 with small faces, and to 0.53 after four chained edits, for one hosted model ([arXiv 2609.04151](https://arxiv.org/html/2609.04151v2), vendor research).
- **Editors change hair unasked.** One large study counted about 25 unrequested edits per 100 instructions, mostly hair ([arXiv 2608.28802](https://arxiv.org/html/2608.28802)).

Mitigations, each from a user report or the studies above:

1. Edit from the canonical image in one step; keep any chain to three or four edits.
2. Keep the face large and generate at native resolution.
3. In the prompt, state what must not change, name the outfit, and name the hair as unchanged. Do not describe facial features; that can fight the reference.
4. Use a character LoRA and a reference image together, which users found better than either alone on klein 9B.
5. Finish with a masked face pass at low strength, not a full upscale.

**The three Reddit threads** were read in full through an archive, since Reddit itself was blocked.

- ["Why are all the newly released image edit models junk?"](https://www.reddit.com/r/StableDiffusion/comments/1xpwnro/) is a dispute, not a consensus. The poster prefers Qwen 2511, klein 9B and Krea 2 Identity Edit v1.2; top replies defend Qwen 2.1's identity but dislike its copy-paste look.
- ["Making consistent character creation easier"](https://www.reddit.com/r/StableDiffusion/comments/1xxv2au/) is the PixlStash announcement, recommending a character sheet, face-similarity clustering and a LoRA.
- [The PuLID for FLUX.2 release](https://www.reddit.com/r/comfyui/comments/1rtyafb/) is covered above.

Neither of the first two raises age shift.

**Hosted yardsticks.** Nano Banana 2.1 is $0.034–0.050 per image and Nano Banana Pro $0.134 ([Google pricing](https://aistudio.google.com/docs/pricing)). On the open editing arena, klein 9B (1013) and Qwen 2511 (996) now sit below several newer models, including MiniMax H3-Image at 1135, whose licence was not read.

## Addendum A4. Video identity preservation projects

None of the three projects fixes the Veo ageing problem, and none earns a place among the three methods to test. One is a competition recipe with no licence, one is non-commercial research, and one solves a different problem.

|  | [IdentityFlow](https://github.com/debajyotidasgupta/IdentityFlow) | [AnyID](https://github.com/JoHnneyWang/AnyID) | [ID-V2V](https://github.com/Eyeline-Labs/ID-V2V) |
| --- | --- | --- | --- |
| What it is | One person's CVPR 2026 challenge entry: stock Wan 2.2 image-to-video, a speed LoRA, a prompt rewriter and a 3-seed rerank | Reference-to-video identity model taking up to 5 images or 1 video; a LoRA on Wan 2.2 5B | Video-to-video restyling that keeps the identity already in the source video; a fine-tune of Wan 2.1 14B |
| Paper | None | [arXiv 2603.25188](https://arxiv.org/abs/2603.25188), CVPR 2026 | [arXiv 2607.22830](https://arxiv.org/abs/2607.22830), SIGGRAPH Asia 2026 |
| Released | Code only | Code and "preview" weights, 1.31 GB | Code and weights, 2 × 77.78 GB; 20 GB int8 versions exist |
| Licence | No licence file | CC BY-NC-SA 4.0, code and weights | Apache 2.0, code and weights |
| Last commit, stars | 6 Apr 2026, 0 | 30 Jul 2026, 8 | 15 Sep 2026, 295 |
| Hardware, author-stated | H100; about 28 GB VRAM quantised; about 16 min per sample | "Designed to run on NVIDIA A100" | "Tested on 8× A100-80GB" |
| ComfyUI | No | No | Native since 27 Sep 2026 ([PR #15139](https://github.com/Comfy-Org/ComfyUI/pull/15139)) |
| Handles age | No | Not mentioned | Preserves whatever the source shows |
| Commercial use | No: unlicensed | No: non-commercial | Yes |
| Verdict | Borrow the recipe only | Research toy | Usable, but the wrong tool for this problem |

- **IdentityFlow** measures "identity" as CLIP similarity on objects and scenes, not faces. Its reusable ideas are 720p over 480p, short motion-only prompts and best-of-N reranking, and they fold into the open image-to-video method in A5.
- **AnyID** carries hair and outfit from the primary reference at portrait level. Its demo assets and benchmark are real celebrities.
- **ID-V2V** would faithfully preserve an already-aged face. Its real use for you is a later stage: restyle one good take into many looks. One independent report ran the stock code on an RTX 4090 at about 15.5 minutes per denoising step.

The ID-V2V repository could not be cloned (the server returned an empty reply twice), so it was audited through the GitHub and Hugging Face APIs.

**Other research adapters** (Stand-In, Lynx, Phantom, MAGREF, HuMo, BindWeave) have Apache-licensed code but rebuild the face from an embedding, and their preprocessors need a licence check. They are second-round candidates.

## Addendum A5. Test environment and the three methods to compare

Compare three methods against the current Veo 3.1 Lite baseline, on one character image, in about three working days for roughly $30–50. This is a test design, not a prediction: no evidence yet says which method wins, and the per-clip times behind the cost are extrapolated.

**The three methods**

| Method | What it tests | Why it is in | Licence | Runs on |
| --- | --- | --- | --- | --- |
| 1. Hosted multi-reference: [Kling 3.0 Omni](https://kling.ai/quickstart/klingai-video-3-omni-model-user-guide) with a character Element plus the first frame | Whether several views of the character beat a single first frame | Attacks the single-view cause directly; no install; a few dollars | Hosted, per clip | Vendor API |
| 2. Open first-frame image-to-video: [Wan 2.2 I2V 14B](https://github.com/Wan-Video/Wan2.2) at 720p, motion-only prompts, best of four by face similarity and age difference | Whether the problem is Veo Lite's tier and prior | Apache 2.0 end to end, no hidden prompt rewriting; the base a character LoRA would later attach to | Apache 2.0 | Rented 48 GB GPU |
| 3. Open motion transfer: Wan Animate 2 with the still as identity carrier and a driving dance clip | Whether driving the motion keeps the character better than prompting it | Matches your actual content; native in ComfyUI | Apache 2.0 | Rented 48 GB GPU |

An extra arm at almost no cost: Gemini Omni Flash with reference images in Flow, since you already use Flow. One forum report singles it out for deviating from references, so it is not one of the three.

**Left out, and why**

- **AnyID:** non-commercial; a research-only fourth arm at most.
- **ID-V2V:** cannot correct a drifted face; keep for a later restyling stage.
- **IdentityFlow:** no licence; its recipe is inside method 2.
- **Seedance 2.x:** rejects photoreal faces as first frame or reference.
- **SCAIL-2:** close alternative to Wan Animate 2; add it if Animate 2 fails.
- **Character LoRA on Wan 2.2:** probably the strongest long-term fix, but it needs a dataset and training. Second phase, once method 2 shows the base is worth it.
- **Face-swap repair passes:** non-commercial, built for identity transplant, and blind to hair and outfit.

**Environment, isolated from production**

- **Where:** a separate folder and Python environment outside the Faceless YouTube project. No FilmCraft project and no Creator OS involvement; the only shared item is a copy of the one test character.
- **Hosted layer, no install:** Flow with Veo 3.1 Lite for the baseline, and the Kling arm.
- **Rented pod, optional:** one 48 GB GPU, a pinned ComfyUI release with the official Wan templates, core nodes only. Destroyed after the run.
- **Mac:** measurement scripts only. Frame sampling, face similarity, age estimate, hair and outfit similarity, written to a spreadsheet and contact sheets. No video is generated locally.

**Protocol**

1. Make the character pack once: one approved 9:16 full-body still, a face close-up from the same image, and two or three extra views for the reference arm. Record its age estimate and the estimator's noise floor.
2. Run free diagnostics on the Veo baseline first: a tighter crop with a larger face, the prompt with and without "22-year-old", and the Fast or Quality tier instead of Lite. These separate face size, prompt and tier effects before any money is spent.
3. Generate three shots per method: a close-up head turn, a full-body walk with a half turn, and a full-body dance.
4. Hold settings fixed: 9:16, 720p, 5–6 s, one motion-only prompt per shot, four generations per shot per method. That is 48 clips.
5. Score every clip, then have two people compare pairs blind.

**Decision rule, set before looking at results.** A method beats the baseline if all four hold:

- its median age difference from the reference is inside the measured noise floor;
- its worst-decile face similarity is clearly above baseline on the two full-body shots;
- hair and outfit similarity do not drop;
- reviewers prefer it in at least 70% of pairs.

**Approvals needed before starting**

- [ ] A Python environment on the Mac and about 1–2 GB of measurement models.
- [ ] Whether to use the non-commercial MiVOLO age estimator for this one-off comparison, or only Apache-licensed ones.
- [ ] Hosted spend of about $5–15, and a Kling account if you do not have one.
- [ ] GPU rental of about 8–12 hours, capped at $30, with 110–150 GB of model downloads onto the pod.
- [ ] One dance clip you own or have licensed.

**Where the stills come from.** All three methods start from the same still, so the image stage in A3 is tested first and separately: Qwen Image Edit 2511 without its speed LoRA, hosted FLUX.2 klein 9B, and Krea 2 Identity Edit v1.2, against Nano Banana as the yardstick, scored with the same face and age measures.

Not confirmed: Kling's Element pricing and its rules for a photoreal fictional adult. Any hosted service can still block an AI-generated adult under a "real person" or "minor" filter, which may cost attempts.

## Sources and evidence notes

Every claim above is linked where it is made; this section says how the evidence was gathered and where it is weak. All pages were read on 19 November 2026.

**Code inspected (read-only; nothing installed, built or run)**

| Repository | Commit |
| --- | --- |
| [Open-Generative-AI](https://github.com/Anil-matcha/Open-Generative-AI/tree/46cf201cea7cc25b7b08ce40ce6ceb302f028d5a) | `46cf201`, 18 Nov 2026 |
| [Vibe-Workflow](https://github.com/SamurAIGPT/Vibe-Workflow/tree/4fed75125da0c9bb9d94ad18f0b7746ed6531a9f) | `4fed751`, the pinned submodule commit |
| [Open-Poe-AI](https://github.com/Anil-matcha/Open-Poe-AI) | `3e21ebc` |
| [Open-AI-Design-Agent](https://github.com/Anil-matcha/Open-AI-Design-Agent) | `e179fe1` |

**Full research notes** are in the project folder under `research_notes/Open Generative AI studio feasibility/`, one file per topic, with every source and gap listed:

- `oga_app_architecture_muapi.md`
- `oga_quality_workflow_security_licensing.md`
- `mac_m4_pro_local_inference.md`
- `pc_gpu_rx6600_rtx3090.md`
- `comfyui_wangp_wan_animate.md`
- `cloud_backends_costs.md`
- `character_identity_strategy.md`

The addendum's notes are under `research_notes/Video character identity preservation/`: `video_identity_preservation.md`, `image_identity_editing.md` and `pixlstash_and_lora_training.md`. PixlStash was read at commit `c118366`; IdentityFlow and AnyID were cloned and read, and ID-V2V was audited through the GitHub and Hugging Face APIs.

**Where the evidence is weak**

- **No test was run.** Every speed, memory and quality figure comes from other people's reports or from extrapolation. The proof of concept exists to replace them.
- **No benchmark for our exact machines.** Nothing measured on an M4 Pro with 24 GB, on an RX 6600 in 2026, or for Wan Animate on a 3090.
- **Web pages were read through a summarising tool,** so single-source numbers are indicative. Re-read the MuAPI and WanGP licence texts before relying on a clause.
- **Prices move fast.** GPU and API prices are November 2026 list or asking prices, mostly in USD; several official pricing pages did not render and were covered by dated secondary sources.
- **European used-GPU prices were not found.**
- **Effort estimates are mine,** not sourced.
- **Licence readings are not legal advice.**
- **Not researched:** platform rules on suggestive content for AI personas, and any procedure for checking a synthetic face against real people.
- **Vendor research:** the identity-similarity benchmark cited in section 9 was written by a company whose product wins it.
