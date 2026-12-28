# Character identity in video: addendum

Nov 19, 2026. Addendum to "Open Generative AI studio feasibility"; section numbers A1–A5 match that report.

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
