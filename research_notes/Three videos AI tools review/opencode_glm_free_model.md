# OpenCode + "GLM 5.3 Flash Free" as a cheaper executor for the Claude Code video pipeline

Research date: 2026-11-19. Method: read-only clone of `anomalyco/opencode` at commit `d33b5783` (2026-11-19 16:11 +0800), official docs pages, GitHub API (public metadata, advisories, issues), Z.ai docs, Hugging Face, Anthropic pricing page, and web search. Nothing was installed or run; no accounts were created.

Evidence labels used below: **[verified]** = official docs, repo code, licence file, pricing page or GitHub API read directly; **[vendor]** = vendor self-reported/marketing; **[secondary]** = third-party article; **[user report]** = unverified GitHub issue or community report.

Headline: **the exact model the video used, `opencode/glm-5.3-flash-free`, was withdrawn on 2026-11-18, one day before this research.** It was listed for 33 days (2026-10-16 to 2026-11-18). The paid `glm-5.3-flash` remains at $0.15 / $0.50 per 1M tokens, and other free models are still listed.

---

## 1. Is "GLM 5.3 Flash Free" listed in OpenCode's hosted model service, and does the model exist?

### Takeaway
The model existed and was real, but it is no longer offered: OpenCode's docs moved "GLM-5.3-Flash Free" to the deprecated list dated November 18, 2026. GLM-5.3-Flash itself is a real Z.ai/Zhipu model (released 2026-08-26, open weights on Hugging Face, 1M context, tool calling, image and video input) and is still sold through OpenCode at $0.15 / $0.50 per 1M tokens.

### Cited Findings
- [verified] Model ID was `glm-5.3-flash-free` (selected as `opencode/glm-5.3-flash-free`), served from `https://opencode.ai/inference/openai/v1/chat/completions` with the `@ai-sdk/openai-compatible` package. The row was removed from the endpoint and pricing tables and the line "GLM-5.3-Flash Free | November 18, 2026" added to "Deprecated models" — [commit 1862f2ce "docs: deprecate GLM-5.3-Flash Free (#64600)", 2026-11-18 07:08 UTC](https://github.com/anomalyco/opencode/commit/1862f2ce5c4ac5ec9b47b4aea85a5412f8e23a19)
- [verified] It was added to the docs on 2026-10-16 14:34 +0800 — [commit 37e3912d "docs(console): add GLM-5.3-Flash Free (#55975)"](https://github.com/anomalyco/opencode/commit/37e3912d8ea5814593b8591bdc85f91cb69949e2)
- [verified] Current free list on the docs page (2026-11-19) does not include any GLM model. Free models listed: DeepSeek V4.1 Flash Free, MiMo-V2.6-Flash Free, Nemotron 3.5 Lightning Free, Nemotron 3.5 Super VL Free, Big Pickle, Tidepool Alpha Free, Iceman Free, Inkling 2 Small Free, Beam Free, Flint 40B Free, LongCat 2.5 Free, Hy4 flash Free, Jev 1.13 Free — [console/models.mdx at d33b5783](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx); live page: [opencode.ai/docs/console/models](https://opencode.ai/docs/console/models)
- [verified] The bundled model catalogue marks `opencode/glm-5.3-flash-free` as `"status": "deprecated"`, with limits `context 200000, output 32000`, price 0, input modalities text / JPEG / PNG / MP4 / MKV / QuickTime, tools supported, reasoning efforts low/high/max — [packages/core/src/models-dev/snapshot.txt](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/models-dev/snapshot.txt)
- [verified] Paid `opencode/glm-5.3-flash` in the same catalogue: release date 2026-08-26, context 1,000,000, output 131,072, $0.15 input / $0.03 cache read / $0.50 output per 1M tokens, tools supported. The upstream `zai` entry lists the same limits and prices and adds `application/pdf` input — [snapshot.txt](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/models-dev/snapshot.txt)
- [vendor] Z.ai docs for GLM-5.3-Flash: model codes `glm-5.3-flash`, `glm-5.3-flashx`, `glm-5.3-flashx-legal`; 1M context; 128K max output; "native multimodal input supporting images, videos, and files"; "Provides powerful tool-calling capabilities"; describes itself as "the first open-source frontier model to combine sparse and linear attention" — [docs.z.ai/guides/llm/glm-5.3-flash](https://docs.z.ai/guides/llm/glm-5.3-flash.md)
- [verified, read through a page summariser] Hugging Face `zai-org/GLM-5.3-Flash` exists: header "License: mit"; 321B parameters in Safetensors metadata; intro text "320B total parameters and just 18B active parameters"; task type Image-Text-to-Text; supported runtimes SGLang, vLLM, Transformers, KTransformers, Unsloth — [huggingface.co/zai-org/GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash); org listing shows GLM-5.3-Flash and GLM-5.3-Flash-BF16 updated Oct 15 — [huggingface.co/zai-org](https://huggingface.co/zai-org)
- [verified] OpenCode's own test fixtures exercise image input on this model (`zai-chat/glm-5-3-flash-reads-image-bytes`) — [packages/ai/test/fixtures/recordings/zai-chat](https://github.com/anomalyco/opencode/tree/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/ai/test/fixtures/recordings/zai-chat)
- [verified] The model was previewed in OpenCode under a stealth name: commit "fix(stats): map ox alpha to glm 5.3 flash (#45542)" on 2026-08-27 — [commit 1120d070](https://github.com/anomalyco/opencode/commit/1120d0704e)
- [secondary] A hands-on test on 2026-10-16 found the free endpoint accepted images but rejected PDFs ("content part type \"file\" is not supported"); video input was not tested — [Apidog, "GLM-5.3-Flash Is Free in OpenCode"](https://apidog.com/blog/glm-5-3-flash-free-opencode/)

### Inferences
- The free variant was a reduced configuration of the same model: 200K context / 32K output versus 1M / 131K on the paid route.
- The docs never named the provider behind the free endpoint ("Its provider follows a zero-retention policy"). Because free endpoints are routed by OpenCode Console, it cannot be assumed the inference ran on Z.ai's own infrastructure.
- Open weights are not a practical local option for this team: a 320B-parameter model (secondary sources give ~306 GiB for the FP8 checkpoint) cannot run on a Mac.
- The model can "look at" frames: image input is confirmed; video input is declared by vendor and catalogue but was not confirmed on the free endpoint.

### Gaps
- Provider identity behind the free endpoint was never published.
- Exact time the free endpoint stopped answering is unknown; only the docs commit timestamp (2026-11-18 07:08 UTC) is verifiable. A client with a stale catalogue may still show the model.
- The Hugging Face licence and parameter count were read through an automated page summary, not by opening the licence file.

---

## 2. Actual limits of the free model

### Takeaway
No numeric rate limit was ever published for GLM-5.3-Flash Free. The only hard figures are 200K context and 32K output; a daily free-usage quota existed server-side (users saw "You've used today's free messages"), and availability was unreliable in its first days. No account, API key or payment method was required.

### Cited Findings
- [verified] Catalogue limits for the free variant: context 200,000, output 32,000 — [snapshot.txt](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/models-dev/snapshot.txt)
- [verified] The docs publish a request cap for only one free model: "LongCat 2.5 Free is free on OpenCode for a limited time, with a limit of 100 requests per day." No cap is stated for any other free model — [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [verified] The client has a dedicated free-quota error: `"Free usage limit reached. Connect a provider or subscribe to OpenCode Go to keep going, or switch models."`, raised when the server body contains `FreeUsageLimitError` — [packages/core/src/session/to-session-error.ts](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/session/to-session-error.ts)
- [verified] No sign-in needed: when no key or connection exists and free models are not disabled, the provider is enabled with `apiKey: "public"` — [packages/core/src/plugin/provider/opencode.ts L484-L490](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/plugin/provider/opencode.ts#L484-L490)
- [verified] "Free-tier chat models require OpenCode; use paid models or Go from other clients." Other harnesses receive HTTP 403 — [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [user report] 2026-11-03: after exhausting the daily allowance a user saw "You've used today's free messages. They reset at Nov 4, 2026, 6:03 AM." and reported the reset time rolling forward; closed as duplicate of a master issue "for free tier problems" (#59387) — [issue #61327](https://github.com/anomalyco/opencode/issues/61327)
- [user report] 2026-10-18: `opencode/glm-5.3-flash-free` "listed as active/free but requests fail with `Upstream request failed: Endpoint is unavailable.`"; an earlier session failed with "Insufficient account funds" on a $0 model — [issue #56796](https://github.com/anomalyco/opencode/issues/56796)
- [user report] Open feature request (2026-10-03) says the free limit only shows "Free limit reached" or "Rate limit exceeded. Please try again later." without a reset time — [issue #52894](https://github.com/anomalyco/opencode/issues/52894)
- [secondary] Measured on 2026-10-16 with OpenCode 1.19.2, clean config, no sign-in: a one-line question took 7 to 196 seconds over 11 runs; a write-and-run task 13 to 109 seconds over 5 runs; DeepSeek V4.1 Flash Free on the same prompts took 4 to 15 s and 16 to 36 s. No 429s or daily caps were hit in that short test — [Apidog](https://apidog.com/blog/glm-5-3-flash-free-opencode/)

### Inferences
- A per-day free message quota, with an undisclosed size, applied. A ~1.6M-token session evidently fitted inside it on the creator's day, but there is no published guarantee that a second or third job the same day would.
- With a 200K window and OpenCode's default 15% compaction buffer, automatic compaction would start at about 170K tokens, so a 1.6M-token job implies several compactions or many short steps (see Q8).

### Gaps
- Size of the daily free quota (messages or tokens), per-minute limits, concurrency and queueing rules: not published anywhere found.
- The master free-tier issue #59387 was not read.

---

## 3. Genuinely free, or a promotional period? History of earlier free models

### Takeaway
Promotional. The official wording was "free on OpenCode for a limited time", and the offer lasted 33 days. OpenCode's catalogue shows a steady churn of free models: 53 zero-priced entries, of which 41 are already marked deprecated.

### Cited Findings
- [verified] Exact wording while listed (removed line in the deprecation commit): "GLM-5.3-Flash Free is free on OpenCode for a limited time. Its provider follows a zero-retention policy and does not use your data for model training." — [commit 1862f2ce](https://github.com/anomalyco/opencode/commit/1862f2ce5c4ac5ec9b47b4aea85a5412f8e23a19)
- [verified] Wording for other free models shows the purpose: "Big Pickle is a stealth model that's free on OpenCode for a limited time. The team is using this time to collect feedback and improve the model."; "MiMo-V2.6-Flash Free is available on OpenCode for a limited time. The team is using this time to collect feedback." — [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [verified] Deprecated-models table (dates are withdrawal dates): GLM-5.3-Flash Free 2026-11-18; MiniMax M3.1 Flash Free 2026-11-17; Crouton Alpha Free 2026-11-09; Pulse Alpha Free 2026-11-06 — [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [verified, with a caveat] Catalogue `release_date` values for those short-lived entries: `pulse-alpha-free` 2026-11-02 (withdrawn 11-06, about 4 days), `crouton-alpha-free` 2026-11-03 (withdrawn 11-09, about 6 days), `minimax-m3.1-flash-free` 2026-10-19 (withdrawn 11-17, about 29 days). Caveat: `release_date` can be the model's release rather than the day the free listing began (for `glm-5.3-flash-free` it reads 2026-08-26, while the free listing began 2026-10-16), so these durations are approximate — [snapshot.txt](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/models-dev/snapshot.txt)
- [verified] Earlier free GLM tiers, all now deprecated: `glm-4.7-free` (catalogue date 2025-12-22; commit "zen: m2.1 and glm4.7 free models" 2026-01-29), `glm-5-free` (catalogue date 2026-02-12; commit "zen: glm 5 free" 2026-02-17). Other withdrawn free entries include `kimi-k2.5-free`, `minimax-m2.1-free`, `minimax-m2.5-free`, `minimax-m3-free`, `qwen3.6-plus-free`, `deepseek-v4-flash-free`, `nemotron-3-super-free`, `grok-code` — [snapshot.txt](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/models-dev/snapshot.txt); [repo history](https://github.com/anomalyco/opencode/commits/dev/services/site/src/docs/content/console/models.mdx)
- [verified] Longest-lived free entry is `big-pickle` (catalogue date 2025-10-17, still active) — [snapshot.txt](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/models-dev/snapshot.txt)
- [verified] The paid subscription route for the same model: OpenCode Go at $10/month (Go Plus $40, Go Teams $20/member), with a 5-hour limit of 20% and a weekly limit of 50% of the monthly allowance; "If you reach the usage limit, you can continue using the free models." — [console/go.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/go.mdx)
- [secondary] Apidog noted on 2026-10-16 that earlier free GLM models had been deprecated and that the "Ox Alpha" free run lasted six days — [Apidog](https://apidog.com/blog/glm-5-3-flash-free-opencode/)

### Inferences
- Free models in OpenCode are launch promotions and feedback/stealth trials, typically lasting days to a few weeks. A production process cannot be planned around any one of them.
- The stable low-cost options are pay-as-you-go `glm-5.3-flash` or an OpenCode Go plan; both need an account and a payment method.

### Gaps
- No official announcement explaining why the free GLM tier ended was found.
- Precise start/end dates for each historical free model were not reconstructed from git history; only the catalogue dates and the docs table were used.

---

## 4. Privacy: training, retention, and where inference runs

### Takeaway
Local means only FFmpeg/Python; every prompt, instruction file, file path, script text and tool output goes to OpenCode's gateway and on to a model provider. For the withdrawn GLM free tier the docs claimed zero retention and no training, but a user report from 2026-11-16 shows the server treating it as a train-on-data endpoint. Terms vary sharply between the remaining free models, and several explicitly retain and train.

### Cited Findings
- [verified] General statement: "All our models are hosted in the US and EU. Our providers follow a zero-retention policy and do not use your data for model training, with the following exceptions:" — [console/models.mdx, Privacy](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [verified] Exceptions quoted: "Big Pickle: During its free period, collected data may be used to improve the model."; "Iceman Free: During its free period, collected data is retained and used to improve the model."; "Inkling 2 Small Free: During its free period, collected data is retained and may be used to monitor the model's real-world performance and for model training."; "Flint 40B Free: ... collected data may be used to improve the model. Data is retained for 30 days."; "Nemotron 3.5 ... Free (NVIDIA free endpoints): Trial use only — do not submit personal or confidential data."; "LongCat 2.5 Free: Hosted in China. Prompts and other inputs are not used for training or retained." — [console/models.mdx, Privacy](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [verified] Paid-route exceptions: "OpenAI APIs: Requests are retained for 30 days"; "Anthropic APIs: Requests are retained for 30 days"; "Google APIs: Requests are retained for up to 55 days for abuse monitoring"; "xAI APIs: Requests are retained for 30 days" — [console/models.mdx, Privacy](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [verified] On the Go subscription, paid `GLM-5.3-Flash` and `GLM-5.3` are listed with data retention "0 days"; "By default, paid endpoints that train on request data are blocked, and allowed regions are Europe & United States." — [console/go.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/go.mdx)
- [verified] Still-free models with the same zero-retention wording GLM had: "DeepSeek V4.1 Flash Free ... Its provider follows a zero-retention policy and does not use your data for model training."; "Hy4 flash Free ... zero-retention policy" — [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [user report, open] 2026-11-16, OpenCode 2.3.0 on macOS: `opencode/glm-5.3-flash-free`, `deepseek-v4.1-flash-free`, `minimax-m3.1-flash-free` and `hy4-flash-free` all returned HTTP 400 "Free models may train on request data. Turn on \"Allow free endpoints that train..." when the workspace's training permission was off, contradicting the documented zero-retention terms — [issue #64304](https://github.com/anomalyco/opencode/issues/64304)
- [verified] OpenCode's own security policy puts provider handling out of scope: "LLM provider data handling — Data sent to your configured LLM provider is governed by their policies" — [SECURITY.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/SECURITY.md)
- [verified] Requests to the Console carry a User-Agent identifying the OpenCode build ("Every request here goes to the Console, which reads the User-Agent to tell which OpenCode a member runs") — [opencode.ts](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/plugin/provider/opencode.ts)
- [secondary] SmartScope notes the zero-retention statement "is a provider terms declaration, not a third-party audit" — [SmartScope](https://smartscope.blog/en/blog/opencode-glm-5-3-flash-free-limited-time-2026/)

### Inferences
- What leaves the machine in an agent session: the full contents of `AGENTS.md`, any loaded skill bodies, `brief.txt`/`script.txt` if read, absolute file paths (which contain the user's account name), shell command lines and their output (ffprobe metadata, FFmpeg logs, Python tracebacks), and any frames attached as images. Video and audio files themselves stay local unless attached.
- Unpublished scripts and creative briefs are the sensitive part. Under a "zero retention, no training" endpoint the exposure is transit and processing only; under Big Pickle, Iceman, Inkling, Flint or Nemotron free tiers the content may be kept and used for training.
- The `FILMCRAFT_CONTROL_TOKEN` rule in the project's AGENTS.md matters more with a third-party model: any command output that echoes it would be sent to the provider.
- The contradiction in issue #64304 means the documented privacy terms for free endpoints should be treated as unverified for sensitive material.

### Gaps
- No contract or DPA text for free endpoints was found; only the docs sentences.
- Physical location of the GLM free endpoint was never stated beyond the general "US and EU" sentence.
- OpenCode's site privacy policy (`services/site/src/lib/legal/privacy-policy.ts`) was located but not read in full.

---

## 5. Skills compatibility with a Claude Code setup

### Takeaway
OpenCode 2.x loads Claude Code skill folders and `AGENTS.md` natively, so the instruction layer ports with little work. Everything in Claude Code's settings layer does not: hooks, permission settings, `.mcp.json`, slash commands, subagent definitions and memory are not read, and `allowed-tools` in skill frontmatter is ignored. Default permissions are also far looser than Claude Code's.

### Cited Findings
- [verified] Skill discovery locations: Global `~/.config/opencode/skills`; "Global compatibility: `~/.claude/skills`, `~/.agents/skills`"; Project `.opencode/skills`; "Project compatibility: `.claude/skills`, `.agents/skills`". Project sources are searched from the current directory up to the project root — [docs/skills](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx); code: [packages/core/src/config/plugin/compatibility.ts](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/config/plugin/compatibility.ts) (scans `<root>/skills` under `.claude` and `.agents` only) and [packages/core/src/config/discovery.ts](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/config/discovery.ts)
- [verified] Frontmatter actually interpreted: `name`, `description`, `metadata.opencode/autoinvoke`, `disable-model-invocation`. "V2 accepts portability fields such as `license` and `compatibility` but does not interpret them." "skills without [a description] are not advertised." — [docs/skills](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx)
- [verified] `allowed-tools` is not handled: the string does not occur in `packages/core/src` except as an option passed to Claude Code in the Claude Agent bridge — [claude-agent/claude/query-options.ts](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/plugin/provider/claude-agent/claude/query-options.ts)
- [verified] Bundled files: "Paths written inside the skill are relative to the directory containing `SKILL.md`"; on load OpenCode "Provides the skill's base directory and a sample of up to ten supporting file paths"; "Supporting file contents are not loaded automatically." The skill ID is the directory name, not the frontmatter `name`; explicit load is `@skill-id` — [docs/skills](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx)
- [verified] Precedence: `.claude/skills` is the lowest-priority source after built-ins; `.opencode/skills` and config `skills` entries override the same ID — [docs/skills](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx)
- [verified] Instructions: `AGENTS.md` is loaded from the global config dir and from the workspace upward. "In any directory without an `AGENTS.md`, OpenCode reads `CLAUDE.md` instead. Without a global `~/.config/opencode/AGENTS.md`, it reads `~/.claude/CLAUDE.md`. A directory's `AGENTS.md` always wins over its `CLAUDE.md`". Switches: `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1` skips every `CLAUDE.md`; `OPENCODE_DISABLE_CLAUDE_CODE=1` also skips `.claude` skills — [docs/instructions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/instructions.mdx)
- [verified] What is explicitly not carried over, as stated for the Claude Agent bridge: "Your Claude Code settings, `CLAUDE.md` files, hooks, MCP servers, skills, and memory are not loaded." and "Claude Code features such as `/usage`, `/loop`, auto mode, and agent teams are not available." — [docs/claude-agent](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/claude-agent.mdx)
- [verified] Slash commands live in `~/.config/opencode/commands/` and `.opencode/commands/` (Markdown with optional frontmatter, `$ARGUMENTS`-style placeholders, and `` !`cmd` `` shell interpolation) — [docs/commands](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/commands.mdx)
- [verified] Agents/subagents live in `~/.config/opencode/agents/<name>.md` and `.opencode/agents/<name>.md` or the `agents` config key, with `mode: primary | subagent | all`, `model: provider/model#variant`, `permissions`, `steps`. Built-ins include `build`, `plan`, `general`, `explore`. "Subagents always run in the background" and default nesting depth is one — [docs/agents](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/agents.mdx), [docs/tools](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/tools.mdx)
- [verified] Plan mode equivalent: the `plan` agent "denies edits except files under `~/.opencode/plan`"; shell remains permission-controlled, not blocked — [docs/permissions, Defaults](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx)
- [verified] Background shell: the shell tool accepts `background: true` "for a dev server or another long-running process" — [docs/tools](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/tools.mdx)
- [verified] Hooks are a plugin API, not a settings file: `ctx.tool.hook("execute.before" | "execute.after")`, `ctx.shell.hook("create.before")`, `ctx.permission.hook("evaluate")`, `ctx.session.hook("prompt" | "context" | "compaction")`, written in TypeScript/JavaScript and auto-loaded from `.opencode/plugins/` or `~/.config/opencode/plugins/` — [docs/build/plugins/migrate-v1](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/build/plugins/migrate-v1.mdx), [docs/plugins](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/plugins.mdx)
- [verified] MCP config format: `mcp.servers.<name>` in `opencode.json(c)`; local/stdio = `{"type":"local","command":["exe","arg",...],"environment":{...},"cwd":"."}`; remote = `{"type":"remote","url":"https://..."}` with OAuth by default; `{env:NAME}` substitution (shell `$NAME` is not expanded); `disabled` rather than `enabled`. CLI: `opencode mcp add <name> -- <command>` or `--url`. MCP tools default to `codemode: true` (exposed through Code Mode rather than directly) and can be set to `false` — [docs/mcp-servers](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/mcp-servers.mdx)
- [verified] Permission model: ordered rules `{action, resource, effect}` with effects `allow | deny | ask`; last match wins; actions include `read`, `edit`, `shell`, `subagent`, `skill`, `webfetch`, `websearch`, `external_directory`, `<server>_<tool>` for MCP. There are no named modes equivalent to Claude Code's permission modes; `opencode run --auto` auto-approves anything not explicitly denied — [docs/permissions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx), [docs/cli/commands](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/cli/commands.mdx)
- [verified] A Claude subscription or Claude Code login can be used inside OpenCode via the "Claude Agent" provider (requires Claude Code 2.1.248+; "Claude Code calls the model, and OpenCode does everything else") — [docs/claude-agent](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/claude-agent.mdx)

### Inferences
- For this team's setup: `/Users/Codes/faceless-youtube/AGENTS.md` would be read as-is. Skills under `~/.claude/skills` would also be picked up automatically, including every unrelated global skill, unless `OPENCODE_DISABLE_CLAUDE_CODE=1` is set or `skill` permissions deny them.
- What would need rewriting to move over: (a) the FilmCraft MCP bridge entry, from Claude Code's MCP configuration into `mcp.servers` with the `command` array form; (b) any hooks, as a TypeScript plugin; (c) permission allowlists, as `permissions` rules; (d) slash commands into `.opencode/commands/`; (e) subagent definitions into `.opencode/agents/` with new frontmatter; (f) any skill text that names Claude Code tools (`Bash`, `Read`, `Agent`, `TodoWrite`) or relies on `allowed-tools`, since OpenCode's tools are `shell`, `read`, `edit`, `write`, `patch`, `subagent`, `skill`.
- Claude Code's auto-memory (`MEMORY.md` under `~/.claude/projects/...`) has no equivalent loader; the shortkit venv note stored there would have to be copied into `AGENTS.md` or a skill.
- The Claude Agent provider makes a cleaner experiment possible: hold the harness constant (OpenCode) and vary only the model.

### Gaps
- That `.claude/commands`, `.claude/agents` and `.claude/settings.json` are not read is inferred from a search of `packages/core/src` for `.claude` references (only skills and `CLAUDE.md` handling were found) plus the Claude Agent page; the docs do not state it as a general rule.
- Claude Code's own config formats were not re-read for this note; the comparison relies on the team's existing knowledge of its setup.
- Whether Code Mode wrapping changes the behaviour of the FilmCraft MCP tools with a small model is untested.

---

## 6. The creator's "Editor V1" skill and public alternatives

### Takeaway
No public copy of a skill called "Editor V1" was found, and the video could not be identified with confidence. The closest match is a WebSensePro tutorial dated 2026-11-10, whose details differ from the summary supplied. Credible open-source skills covering the same techniques exist and can be studied instead.

### Cited Findings
- [secondary] Closest match: WebSensePro, "[FREE] AI Video Editor - How To Use GLM 5.3 To Edit Videos FREE", dated 10 Nov 2026. It uses OpenCode with "GLM 5.3 Flash Free" at Max effort, FFmpeg and Python; the skill is an unnamed "Video Editing Skills ZIP" obtained by submitting an email address; the demo clip is 19.8 seconds and took about 20 minutes; no token count is given; it warns that free availability and limits may change — [websensepro.com](https://websensepro.com/blog/free-ai-video-editor-how-to-use-glm-53-to-edit-videos-free/)
- [secondary] That article's workflow: drag the ZIP into OpenCode and ask it to install the skills and dependencies; choose one of five styles (Chalk Talk, Creator Motion Graphics, Data Story, Pop Info, Software Walkthrough); answer setup questions; output `final.mp4` — [websensepro.com](https://websensepro.com/blog/free-ai-video-editor-how-to-use-glm-53-to-edit-videos-free/)
- [secondary] A paid Skool community named "AI Video Editor" exists ($17/month, 347 members per the search listing); no link between it and "Editor V1" was established — [skool.com/aice/about](https://skool.com/aice/about)
- [verified, GitHub API 2026-11-19] Public alternatives, stars and licence:
  - `browser-use/video-use` — 31,290 stars, MIT, "Edit videos with coding agents" — [github.com/browser-use/video-use](https://github.com/browser-use/video-use)
  - `kajisho5/ffmpeg-skill` — 8,113 stars, MIT, "Local video editor for coding agents: 42 FFmpeg tools with a machine-readable contract and an MCP server, for Claude Code, Cursor and Codex" — [github.com/kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill)
  - `digitalsamba/claude-code-video-toolkit` — 2,658 stars, MIT, script, voiceover, music, clips and render on open-source models — [github.com/digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit)
  - `OpenMontageInc/OpenMontage` — 81,653 stars, AGPL-3.0, "12 production pipelines, 100+ tools" — [github.com/OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage)
  - `heygen-com/hyperframes` — 86,753 stars, Apache-2.0 — [github.com/heygen-com/hyperframes](https://github.com/heygen-com/hyperframes)
  - `remotion-dev/skills` — 7,528 stars, no licence detected by GitHub — [github.com/remotion-dev/skills](https://github.com/remotion-dev/skills)
  - `affaan-m/ECC` (formerly everything-claude-code; contains a `video-editing` skill) — 306,890 stars, MIT — [github.com/affaan-m/ECC](https://github.com/affaan-m/ECC)
  - `zhuyansen/awesome-claude-video-skills` — 2,361 stars, index of "180 repos by type, each security-graded" — [github.com/zhuyansen/awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)
  - `motusakapeppo/video-editor-skill` — 1 star, MIT, written for OpenCode: measures footage, asks the operator three questions, then edits with ffmpeg + OpenCV + faster-whisper — [github.com/motusakapeppo/video-editor-skill](https://github.com/motusakapeppo/video-editor-skill)

### Inferences
- If the WebSensePro video is the one in question, the description supplied (38 seconds, 1.6M tokens, "Editor V1", paid/affiliate community) differs from the written article on every specific, so either it is a different video or the article is a simplified companion. Treat the identification as unconfirmed.
- For studying technique, `browser-use/video-use` and `kajisho5/ffmpeg-skill` are the most relevant to a FFmpeg + Whisper pipeline and carry permissive licences. AGPL-3.0 (OpenMontage) and unlicensed (remotion-dev/skills) repos are readable but should not be copied into the team's own skills.
- HyperFrames and Remotion skills are of limited use here: the project's AGENTS.md permits HyperFrames only for the v005 exception and keeps FilmCraft/CapCut as the editors.

### Gaps
- The YouTube video itself, its title, channel and transcript were not located.
- "Editor V1" was not found on GitHub, skills directories or in search results; its contents are unknown.
- None of the listed repositories' code was audited; stars are popularity, not safety.

---

## 7. Evidence on GLM 5.3 Flash quality for agentic work, and prices

### Takeaway
Vendor benchmarks place GLM-5.3-Flash close to last-generation Claude Opus 4.8 on terminal and coding-agent tests, and independent indexing puts it a few points below full GLM-5.3. No benchmark found compares it with Claude Fable 5.2, and no credible evidence exists for long video-editing sessions beyond one 20-second demo. On list price it is about 53 times cheaper than Fable 5.2 on input tokens and 80 times cheaper on output tokens.

### Cited Findings
- [vendor] Z.ai docs: DeepSWE v1.1 63.4 (GLM-5.2: 46.2); AutomationBench 48.8 (GLM-5.2: 26.2); "Z.ai Code Bench v1.0 (max effort, run on Claude Code 2.1.207)" 29.0 versus 29.5 for Claude Opus 4.8; Artificial Analysis Intelligence Index v4.1.1 score 57 — [docs.z.ai/guides/llm/glm-5.3-flash](https://docs.z.ai/guides/llm/glm-5.3-flash.md)
- [vendor] Hugging Face card: Terminal-Bench 2.1 84.3; Agents-last-exam CLI pass rate 26.3; DeepSWE 63.4; described as "approaching Claude Opus 4.8 on coding and agentic benchmarks" — [huggingface.co/zai-org/GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash)
- [secondary, sources unattributed in the article] Terminal-Bench 2.1: GLM-5.3-Flash 84.3, Claude Opus 4.8 85.0, GPT-5.6 Terra 87.4, Gemini 3.7 Flash 85.8, DeepSeek-V4-Flash-0731 82.7, GLM-5.2 81.0. DeepSWE v1.1: Flash 63.4, GPT-5.6 Terra 69.6, Gemini 3.7 Flash 65.3, Qwen3.8-Flash-Next 58.7, Claude Opus 4.8 58.0. Toolathlon 78.4. Artificial Analysis index: Flash 57, GLM-5.3 60 — [DataCamp, GLM-5.3-Flash](https://www.datacamp.com/blog/glm-5-3-flash)
- [secondary] Speed about 49 tokens/s for Flash versus about 86 for GLM-5.3; Artificial Analysis speed rating 2/4; community reports of attention "drift" beyond roughly 700K tokens; tool-calling and structured-output support "varies by provider" — [DataCamp](https://www.datacamp.com/blog/glm-5-3-flash)
- [vendor] Z.ai's docs include a section "Video Understanding and Editing: From Long-Form Footage to Publish-Ready Videos" (speaker attribution, subtitles, audio-video sync checks, sample output MP4 + SRT + editing notes) — [docs.z.ai](https://docs.z.ai/guides/llm/glm-5.3-flash.md)
- [secondary] Only concrete video-editing example found: a 19.8-second clip processed in about 20 minutes with light graphics — [websensepro.com](https://websensepro.com/blog/free-ai-video-editor-how-to-use-glm-53-to-edit-videos-free/)
- [verified] Prices per 1M tokens on OpenCode's pay-as-you-go list (input / output / cached read): GLM 5.3 Flash $0.15 / $0.50 / $0.03; GLM 5.3 $1.40 / $4.40 / $0.26; DeepSeek V4.1 Flash $0.30 / $1.20 / $0.006; DeepSeek V4 Pro $1.74 / $3.48 / $0.145; Qwen3.8 Flash $0.15 / $0.47 / $0.016; MiniMax M3 $0.30 / $1.20 / $0.06; Kimi K2.7 Code $0.95 / $4.00 / $0.19; Kimi K3 $3.00 / $15.00 / $0.30; Gemini 3.8 Flash $0.75 / $3.75 / $0.075 (marked 50% off); Gemini 3.5 Flash Lite $0.30 / $2.50 / $0.03; GPT 6 Luna $0.10 / $0.50 / $0.01 (prompts up to 272K); GPT 5.4 Mini $0.75 / $4.50 / $0.075; GPT 5.4 Nano $0.20 / $1.25 / $0.02. "A processing fee of 4.6% + $0.31 is added to each credit purchase" — [console/models.mdx, Pricing](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- [verified] Anthropic API prices per 1M tokens (input / 5-minute cache write / cache read / output): Claude Fable 5.2 $8 / $10 / $0.20 / $40; Claude Opus 5.5 $4 / $5 / $0.20 / $20; Claude Sonnet 5.5 $2 / $2.50 / $0.10 / $10; Claude Haiku 5.5 $0.10 / $0.125 / $0.01 / $0.50 for prompts up to 100,000 tokens and $0.50 / $0.625 / $0.05 / $2.50 above; Claude Haiku 4.5 $1 / $1.25 / $0.10 / $5 — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- [secondary] Z.ai direct list price matches ($0.15 / $0.03 cached / $0.50), with a launch promo at half price noted in August 2026 — [DataCamp](https://www.datacamp.com/blog/glm-5-3-flash)

### Inferences
- Cost of a 1.6M-token job. The split is unknown, so two illustrative cases, both assuming 1.5M input and 0.1M output tokens:
  - No caching: GLM 5.3 Flash about $0.28; Qwen3.8 Flash $0.27; GPT 6 Luna $0.20; Claude Haiku 5.5 $0.20 (or $1.00 if prompts exceed 100K); DeepSeek V4.1 Flash $0.57; Gemini 3.5 Flash Lite $0.70; GLM 5.3 $2.54; Claude Sonnet 5.5 $4.00; Claude Opus 5.5 $8.00; Claude Fable 5.2 $16.00.
  - 80% of input served from cache (1.2M cache reads, 0.3M fresh input, cache-write premium ignored): GLM 5.3 Flash about $0.13; Claude Haiku 5.5 $0.09; GPT 6 Luna $0.09; Qwen3.8 Flash $0.11; DeepSeek V4.1 Flash $0.22; Claude Sonnet 5.5 $1.72; Claude Opus 5.5 $3.44; Claude Fable 5.2 about $6.6 (about $7.2 with the write premium).
- So the saving at stake per job is roughly $7 to $16 against Fable 5.2, and the difference between "free" and paid GLM Flash is about 13 to 28 cents. The free tier was never the material saving; the cheap model is.
- Claude Haiku 5.5 and GPT 6 Luna are in the same price band as GLM 5.3 Flash, which means a cheap-executor trial does not require leaving the current vendor or harness.
- 49 tokens/s plus free-tier latency variance explains a 20-minute run for a 20-second clip; runtime, not token cost, is the likelier bottleneck.
- A token-count comparison only makes sense if the cheaper model finishes with comparable retries; a small model that needs twice the steps erodes little of a 50x-plus price gap but can double wall-clock time and human attention.

### Gaps
- No benchmark including Claude Fable 5.2, Opus 5.5 or Sonnet 5.5 against GLM-5.3-Flash was found.
- No SWE-bench Verified or SWE-bench Pro figure for GLM-5.3-Flash was found; vendor reports DeepSWE instead.
- No independent, reproducible report of a multi-hour media-automation or video-editing session on this model was found.
- The DataCamp article does not attribute most comparison scores; they appear to originate from Z.ai's chart.

---

## 8. Known failure modes in long agent sessions

### Takeaway
User reports against GLM-5.3-Flash in OpenCode describe corrupted or repetitive output, answers to a "phantom" conversation at high context, terminated runs and backend errors; none are confirmed root-caused. OpenCode compacts automatically and lossily, which is where a long editing session is most likely to lose exact timestamps and plan state.

### Cited Findings
- [user report, open] 2026-11-09, OpenCode 2.2.6, `glm-5.3-flash` via a third-party host: "degenerate responses: incoherent German/English mixes in which the same sentence repeats dozens of times ... delivered with `finish: stop`" on very large session context — [issue #62900](https://github.com/anomalyco/opencode/issues/62900)
- [user report, open] 2026-10-22, `opencode-go/glm-5.3-flash`, a ~3.2-hour session: "the assistant abruptly began responding to a conversation that did not match the session's actual history" at about 290K context; reporter suspects a stale prompt-cache prefix — [issue #58086](https://github.com/anomalyco/opencode/issues/58086)
- [user report] Other titles in the tracker: "glm-5.3-flash-free intermittently outputs corrupted sentences (mixed-language tokens, non-words)" (#58092, 2026-10-22); "GLM-5.3-Flash emits corrupted Polish text with foreign-script glyph insertions" (#62411); "GLM-5.3-Flash responses garbled" (#48375); "GLM 5.3 Flash terminated" (#47128); "Internal Server Error for glm 5.3 flash and deepseekv4.1 flash" (#56723); "manual /compact turn completes with no output" (#61555) — [issue search](https://github.com/anomalyco/opencode/issues?q=glm-5.3-flash)
- [user report] 2026-07-11: Zen and Go backends failed on DeepSeek V4 / MiMo tool calling with "Upstream request failed", and OpenCode "retries repeatedly" — [issue #36354](https://github.com/anomalyco/opencode/issues/36354)
- [verified] Compaction: "Automatic compaction is on by default"; it summarises the conversation and keeps "about 15,000 tokens" of recent history; "Compaction is lossy." Default `buffer` is "15%, at least 16k" of the window; `auto` also means it will "recover once when a provider rejects a request as too long"; background compaction pre-writes the summary 60K tokens before the threshold; the summary model can be overridden with `agents.compaction.model` — [docs/compaction](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/compaction.mdx)
- [verified] Step cap: an agent's `steps` sets a maximum number of model steps; "On the final step, OpenCode removes tools and asks the model to summarize in text." — [docs/agents](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/agents.mdx)
- [verified] "`doom_loop` and `lsp` are not current V2 Core permission actions." — [docs/permissions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx)
- [verified] Nested `AGENTS.md` instructions can drop out: "If compaction or a revert removes that entry, a later read can load the file again." Root and global instruction files are re-sent as system context — [docs/instructions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/instructions.mdx)
- [secondary] Image reading on the free endpoint produced plausible but wrong values in one test (a maximum of 300,000 instead of 30,000; an optional field marked required) — [Apidog](https://apidog.com/blog/glm-5-3-flash-free-opencode/)

### Inferences
- On the 200K free tier, compaction would trigger near 170K tokens. In a 1.6M-token job that is likely several compactions, each replacing exact cut points, filtergraph strings and "what is already rendered" with a summary plus the last ~15K tokens. Durable state should live in files (an edit decision list, a progress log), not in the conversation.
- The V2 permission docs suggest the V1 "doom loop" guard is no longer a configurable action; a `steps` cap on the agent is the documented brake against runaway loops.
- The misread-number example from image input is directly relevant to reading timecodes or on-screen text from frames: numeric values a small model extracts visually should be checked against ffprobe output.
- Project rules such as "never overwrite source files in `assets/`" survive compaction because root `AGENTS.md` is system context, but a small model following them under long context is not guaranteed; permission `deny` rules on `edit` for `assets/*` enforce it mechanically.

### Gaps
- No source specific to FFmpeg filtergraph errors and recovery with GLM Flash-class models was found.
- No measured data on timestamp or arithmetic error rates for this model was found.
- The Cursor forum thread on GLM 5.3 parallel tool calls losing arguments surfaced only in a search summary and was not read.
- All issue reports above are individual and unverified; some involve third-party hosts rather than OpenCode's own endpoints.

---

## 9. Usage logs and cost tracking

### Takeaway
OpenCode has enough built-in accounting for a comparison test: per-session JSON export, newline-delimited JSON from non-interactive runs, and a `stats` command with token, cost, model and tool success/failure breakdowns. Free models record tokens at zero cost.

### Cited Findings
- [verified] `opencode stats` "Shows shareable usage statistics" with flags `--days 7`, `--models`, `--cost` ("Show cost and token details"), `--json`, `--project .` — [docs/cli/commands](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/cli/commands.mdx)
- [verified] The stats handler also has `--tools` and `--full`, and computes a tool success rate from `succeeded` and `failed` tool totals plus total tokens via `TokenUsage.total` — [packages/cli/src/commands/handlers/stats.ts](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/cli/src/commands/handlers/stats.ts)
- [verified] `opencode session export <id>` exports session data as JSON; `--sanitize` redacts "sensitive transcript and file data"; `opencode session list --format json`; `opencode session import` — [docs/cli/commands](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/cli/commands.mdx)
- [verified] `opencode run --format json "..."` emits newline-delimited JSON for scripts; `--model provider/model#variant` pins the model per run — [docs/cli/commands](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/cli/commands.mdx)
- [verified] A UI regression fixture shows a free-model session carrying usage with `cost: 0` ("Free usage", model "free", `usage: true`, "2k") — [packages/app/e2e/regression/review.spec.ts](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/app/e2e/regression/review.spec.ts)
- [verified] Paid responses report cost server-side; Go responses report allowance consumed in `opencode.allowance` — [console/go.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/go.mdx)
- [user report] Per-turn `cache.read` values are available in local session storage (used as evidence in a bug report) — [issue #58086](https://github.com/anomalyco/opencode/issues/58086)

### Inferences
- A team can measure tokens (input, output, cached), cost, tool-call failures and, from timestamps in the export, runtime. "Retries" are not a named metric; they would be derived from failed tool calls and repeated commands in the export.
- For a free model the cost column reads $0, so the comparison should price the recorded tokens at the paid rate to get a like-for-like figure.
- The creator's "1.6 million tokens" figure is consistent with what the stats or session view would display, including repeated context resent on every step.

### Gaps
- The exact JSON schema of `session export` and whether it includes per-step durations was not inspected.
- "Shareable" in the stats description was not traced to see whether any data is uploaded; no upload code was looked for.

---

## 10. Security and supply chain

### Takeaway
OpenCode is MIT-licensed, very active and widely used, but it has no sandbox, its default policy allows shell commands and file edits without asking, and it has had three high/critical advisories in 2026. A downloaded third-party skill can cause commands to run without confirmation under default settings, and a skills ZIP that also drops a plugin file would run arbitrary code inside OpenCode.

### Cited Findings
- [verified] Licence: MIT, "Copyright (c) 2025 opencode" — [LICENSE](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/LICENSE)
- [verified, GitHub API 2026-11-19] `anomalyco/opencode`: organisation-owned, created 2025-04-30, 227,927 stars, 30,926 forks, 4,106 open issues, pushed the same day; about 22,900 commits on the default branch — [github.com/anomalyco/opencode](https://github.com/anomalyco/opencode)
- [verified] Maintainer identity signals: commit authors use `@anoma.ly` addresses; security escalation address is `security@anoma.ly`; the pricing docs give `help@anoma.ly` as contact — [SECURITY.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/SECURITY.md), [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx), [commit 37e3912d](https://github.com/anomalyco/opencode/commit/37e3912d8ea5814593b8591bdc85f91cb69949e2)
- [secondary] The repository was `sst/opencode` before the organisation was renamed to `anomalyco` in January 2026; the old path redirects — [aiwiki.ai/wiki/opencode/history](https://aiwiki.ai/wiki/opencode/history). The January 2026 advisory text refers to an earlier report "via email to support@sst.dev" — [GHSA-vxw4-wv6m-9hhh](https://github.com/anomalyco/opencode/security/advisories/GHSA-vxw4-wv6m-9hhh)
- [verified] Release cadence: v2.2.3 on 2026-10-30 through v2.3.2 on 2026-11-18 is eight v2 releases in 19 days; the v1 line is still patched (v1.19.6 on 2026-11-17) — [releases](https://github.com/anomalyco/opencode/releases)
- [verified] Install methods: `curl -fsSL https://opencode.ai/v2/install | bash`; `brew install anomalyco/tap/opencode-v2` ("recommended, always up to date"); `brew install opencode` ("official brew formula, updated less"); `npm install -g @opencode/cli` ("uses a postinstall script to select the native `opencode` binary"); standalone zip binaries; desktop cask `opencode-desktop`. The script installs to `$HOME/.opencode/bin` — [README.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/README.md), [docs/index](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/index.mdx)
- [verified] "OpenCode does **not** sandbox the agent. The permission system exists as a UX feature ... it is not designed to provide security isolation. If you need true isolation, run OpenCode inside a Docker container or VM." Out of scope for the vendor: "Sandbox escapes", "MCP server behavior", "Malicious config files" — [SECURITY.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/SECURITY.md)
- [verified] Default policy for every agent: `{ "action": "*", "resource": "*", "effect": "allow" }`, then `ask` for reading `*.env` and `*.env.*`. "Because no default rule asks for `external_directory`, reads and edits outside the Location and worktree proceed without a prompt." "`shell` runs with the host user's filesystem, process, and network authority." — [docs/permissions, Defaults](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx)
- [verified] This is a V2 change: the migration guide says to restore V1 behaviour by adding `{ "action": "external_directory", "resource": "*", "effect": "ask" }` — [docs/migrate-v1](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/migrate-v1.mdx)
- [verified] Hard limits are possible: `policies` "can hard-deny a permission check ... It turns `allow` or `ask` into `deny` and never grants access"; "Allow always" saves durable project-scoped allow rules — [docs/permissions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx)
- [verified] Plugins: "OpenCode also loads direct `.ts` and `.js` files and immediate plugin package directories from every discovered `.opencode/plugins/` directory", and globally from `~/.config/opencode/plugins/` — [docs/plugins](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/plugins.mdx)
- [verified] Skills and instructions can be pulled from URLs: `skills` accepts HTTP catalogs and `instructions` accepts `https://` entries "Fetched when config loads" — [docs/skills](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx), [docs/instructions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/instructions.mdx)
- [verified, GitHub API] Published advisories: GHSA-vxw4-wv6m-9hhh / CVE-2026-22812, high, 2026-01-12, "Unauthenticated HTTP Server Allows Arbitrary Command Execution", patched 1.0.216; GHSA-c83v-7274-4vgp / CVE-2026-22813, critical, 2026-01-12, "Malicious website can execute commands on the local system through XSS in the OpenCode web UI", patched 1.1.10; GHSA-632h-h47v-g4x4, high, no CVE, 2026-09-24, "Cross-site OpenCode server upgrade request can install arbitrary packages for npm-based installations", patched 1.18.22 — [security advisories](https://github.com/anomalyco/opencode/security/advisories)
- [secondary] Datadog's write-up of GHSA-632h: affected 1.14.30 to 1.18.21 when installed via npm, pnpm or Bun and running `opencode serve`/`opencode web` without a password; reported 2026-08-11, fixed 2026-08-24; no CVE was requested by the vendor — [Datadog Security Labs](https://securitylabs.datadoghq.com/articles/opencode-upgrade-remote-code-execution/)
- [verified] Telemetry: a search of `packages/core/src`, `packages/cli/src` and `packages/server/src` for telemetry/analytics/Sentry/PostHog terms found only a removed V1 `openTelemetry` config field — [packages/core/src/config/normalize.ts](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/config/normalize.ts)
- [verified] "We do not accept AI generated security reports ... that will be an automatic ban from the project." — [SECURITY.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/SECURITY.md)

### Inferences
- Can a downloaded skill run commands without confirmation? Yes under defaults. A `SKILL.md` is only text, but once loaded its instructions and bundled scripts are executed through the `shell` tool, which the default policy allows without prompting. The WebSensePro flow of dragging a ZIP in and asking the agent to "install the skills and dependencies" hands an unreviewed package to an agent with unprompted shell access.
- A ZIP that places a `.ts`/`.js` file under `.opencode/plugins/` gets code execution inside the OpenCode process itself on next start, outside the permission system.
- Safest install route for a trial: the Homebrew tap or the standalone binary zip, both of which avoid piping a script to a shell and avoid the npm install path involved in GHSA-632h. Do not run `opencode serve` or `opencode web`; the TUI or `opencode run` is enough. Note that v2 runs a local background service ("OpenCode uses local HTTP connections between the CLI and its background service").
- The pace of releases (several per week) and three RCE-class advisories in ten months indicate a fast-moving tool: pin a version for any test and record it.
- Compared with Claude Code's ask-by-default behaviour, a team moving over must write the `ask` rules itself.

### Gaps
- The telemetry search was a keyword search of three packages, not a network-behaviour audit; the background service, auto-update checks and `models.dev` catalogue fetches were not traced.
- Binary signing/notarisation of the macOS builds and checksum publication were not checked.
- The rename history (SST to Anomaly) rests on one secondary source plus indirect signals; no first-party announcement was read.
- Advisories published after 2026-09-24, if any, would have appeared in the API listing; none did, but unpublished ones cannot be seen.

---

## 11. A safe, minimal single-job comparison

### Takeaway
A fair test is one already-finished Short re-run from a copy, in a throwaway directory, with ask-by-default permissions, Claude skills and third-party skills disabled, and a priced model that is still available. The free GLM tier can no longer be the test subject; paid `glm-5.3-flash` (about 13 to 28 cents per job) or a currently listed zero-retention free model are the substitutes.

### Cited Findings
- [verified] Ask-by-default config is one rule set: `{ "action": "shell", "resource": "*", "effect": "ask" }` plus specific allows; `external_directory` `ask` or `deny` restores prompting outside the project; `edit` can be denied per path — [docs/permissions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx)
- [verified] `OPENCODE_DISABLE_CLAUDE_CODE=1` skips `CLAUDE.md` files and `.claude` skills; `OPENCODE_DISABLE_PROJECT_CONFIG=1` skips project `AGENTS.md` discovery; `{ "action": "skill", "resource": "*", "effect": "deny" }` blocks all skills — [docs/instructions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/instructions.mdx), [docs/permissions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx)
- [verified] `OPENCODE_DISABLE_FREE_MODELS=1` hides free models; with it set and no account, "the `opencode` provider is absent until you connect an OpenCode Console account or set `OPENCODE_API_KEY`" — [docs/models](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/models.mdx)
- [verified] Measurement commands: `opencode run --format json`, `opencode session export <id>`, `opencode stats --cost --models --json --project .` — [docs/cli/commands](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/cli/commands.mdx)
- [verified] An agent's `steps` field caps model steps — [docs/agents](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/agents.mdx)
- [verified] Vendor's own isolation advice: "run OpenCode inside a Docker container or VM" — [SECURITY.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/SECURITY.md)
- [verified] Paid GLM 5.3 Flash requires a Console account with credits (4.6% + $0.31 fee per purchase), or a Go plan from $10/month — [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx), [console/go.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/go.mdx)

### Inferences
Proposed protocol (all steps are suggestions; none were executed):

- **Scope of the job.** Pick one completed Short whose Claude run is already documented. Narrow the test to the FFmpeg/Python/Whisper assembly steps. Leave the FilmCraft MCP bridge out of the first run: it controls the live editor and the production project, and its token must never reach a third-party model.
- **Isolation.**
  - Copy the one video folder to a new directory outside `/Users/Codes/faceless-youtube` (for example under a scratch path). Work only on the copy; originals in `assets/` are never opened by the test.
  - Use a container, VM or a separate macOS user if practical. Otherwise rely on `permissions`: `shell` = ask, `edit` = ask, `external_directory` = deny, `webfetch`/`websearch` = deny, `skill` = deny, plus `edit` deny on the copied `assets/*`.
  - Set `OPENCODE_DISABLE_CLAUDE_CODE=1` so the global `~/.claude/skills` and `~/.claude/CLAUDE.md` are not loaded. Put a trimmed copy of the relevant AGENTS.md rules in the test directory.
  - No third-party skills, no plugins, no MCP servers, no `opencode serve`/`web`. Do not use `--auto`.
  - Pin and record the OpenCode version. Install from the Homebrew tap or the standalone binary, not the curl script.
  - Strip secrets from the environment before launch (in particular `FILMCRAFT_CONTROL_TOKEN`).
- **Model choice.** Options, in order of comparability: (a) paid `opencode/glm-5.3-flash`, the same model the video used, zero-retention per docs, needs an account and a small credit purchase; (b) a still-listed free model with zero-retention wording, such as `deepseek-v4.1-flash-free` or `hy4-flash-free`, needs no account but is a different model and may vanish; (c) Claude Haiku 5.5 inside the existing Claude Code setup as a same-harness cheap baseline, needing no new tool at all. Set a `steps` cap either way.
- **What to record.** Completion (yes/no, and at which workflow step it stopped); output checks via ffprobe (1080x1920, 30 fps, duration, audio present, loudness, no clipping); caption accuracy against the approved script and timing drift against `voiceover.wav`; cut-point accuracy in frames against the Claude run's edit; number of tool calls, failed tool calls, repeated commands and FFmpeg errors; compaction events; wall-clock runtime; input, output and cached tokens; cost at list price even if the model is free; number and type of human interventions and permission prompts; any rule violations (touching `assets/`, wrong language, fabricated media).
- **What needs the owner's approval first.** Installing OpenCode on the machine (new software with unprompted-shell defaults and a background service); creating an OpenCode Console account and buying credits (a paid service, which the project rules require explicit approval for); sending project instructions, script text and file paths to a third-party gateway and model provider; using any free model whose terms allow retention or training; any later step that connects the FilmCraft MCP bridge.

### Gaps
- Whether a current free model can complete the job at all is unknown; this is the point of the test.
- Container use on macOS conflicts with driving a native editor; that is why the first run excludes FilmCraft, and it means the test covers only part of the real workflow.

---

## 12. Bottom line on the video's claims

### Takeaway
The $0 claim was true when recorded and is outdated now; "fully local" is wrong; "reuse a Claude skill as-is" is half true; the 1.6M-token figure is plausible but unverifiable. The real finding is that the cheap model, not the free tier, carries the saving: the same job on paid GLM 5.3 Flash costs cents against several dollars on Claude Fable 5.2.

### Cited Findings
- **"$0 in AI inference" — true at the time, outdated.** The free model was listed from 2026-10-16 — [commit 37e3912d](https://github.com/anomalyco/opencode/commit/37e3912d8ea5814593b8591bdc85f91cb69949e2) — and deprecated on 2026-11-18 — [commit 1862f2ce](https://github.com/anomalyco/opencode/commit/1862f2ce5c4ac5ec9b47b4aea85a5412f8e23a19). Official wording was "free on OpenCode for a limited time". No payment method or account was needed — [opencode.ts L484-L490](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/packages/core/src/plugin/provider/opencode.ts#L484-L490)
- **"1.6M tokens free" — plausible, unverified, and subject to a hidden quota.** A daily free allowance existed ("You've used today's free messages") — [issue #61327](https://github.com/anomalyco/opencode/issues/61327); no quota size was published — [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx). At today's paid rate the same tokens cost roughly $0.13 to $0.28 — prices from [console/models.mdx](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx)
- **"Fully local" — misleading.** Only FFmpeg and Python are local. Inference ran on OpenCode's hosted endpoint `https://opencode.ai/inference/...` and an unnamed provider — [commit 1862f2ce](https://github.com/anomalyco/opencode/commit/1862f2ce5c4ac5ec9b47b4aea85a5412f8e23a19); the documented terms were zero retention, but a user report shows the endpoint flagged as train-on-data — [issue #64304](https://github.com/anomalyco/opencode/issues/64304)
- **"Reuse a Claude Code skill inside OpenCode" — true for the skill folder, not for the setup.** `.claude/skills` and `~/.claude/skills` load natively — [docs/skills](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx); settings, hooks, MCP servers and memory do not — [docs/claude-agent](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/claude-agent.mdx)
- **"A complete video was edited" — one short demo, no independent replication.** The only written account found describes a 19.8-second clip taking about 20 minutes — [websensepro.com](https://websensepro.com/blog/free-ai-video-editor-how-to-use-glm-53-to-edit-videos-free/); vendor benchmarks are strong but self-reported — [docs.z.ai](https://docs.z.ai/guides/llm/glm-5.3-flash.md)
- **The skill is the product being promoted.** No public "Editor V1" was found; the nearest tutorial gates its ZIP behind an email form — [websensepro.com](https://websensepro.com/blog/free-ai-video-editor-how-to-use-glm-53-to-edit-videos-free/)
- **Unmentioned risk.** OpenCode's default policy allows shell and edits without prompting and has no sandbox — [docs/permissions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx), [SECURITY.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/SECURITY.md)

### Inferences
- Whether a cheap model can execute the team's documented process is an open empirical question that the video does not answer: its demo used the creator's own skill, a short clip and light graphics, not a FilmCraft-driven edit with captions aligned to a voiceover.
- The cheapest low-risk way to answer it is not OpenCode at all: run one job with a Haiku-class model inside the existing Claude Code setup. OpenCode plus paid GLM 5.3 Flash is the second experiment if a non-Anthropic model is wanted, and costs cents per job plus an account.
- Any plan that depends on a specific free model will break without notice; four free models were withdrawn in the two weeks before this research.
- The 38-second and 1.6M-token details could not be matched to a source, so no conclusion should rest on them.

### Gaps
- The video and its exact claims were not located; this assessment works from the summary supplied.
- No hands-on test was performed, by design. Completion rate, retries and output quality on this team's workflow remain unmeasured.
