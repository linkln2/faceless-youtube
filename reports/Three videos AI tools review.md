# Scripts, not free models, cut costs

*Research date: 19 November 2026. Research only: nothing was installed, run, purchased or changed, and every item below is a proposal that needs approval before anyone acts on it.*

**Yes, the Faceless YouTube pipeline can be made cheaper, simpler and more reliable without lowering the quality of the AI influencers and without rebuilding FilmCraft, but the saving comes from finishing the team's own spec-driven builder (`shortkit`), not from any product shown in the three videos.** Session logs put the agent cost of a Short at a median of **$4.47** at list prices, and 79% of the main production session's cost was input-side: the model re-reading and re-caching its own context across 33–78 round-trips per Short, much of it to improvise export, quality-check and transcription commands that no script covers yet. Moving those steps into four fixed commands and starting a fresh session for each video is projected, not yet tested, to bring agent cost to about **$1.00–1.50 per Short**. The free model at the centre of video one, `glm-5.3-flash-free`, was **deprecated by OpenCode on 18 November 2026, the day before this research**; its paid twin costs cents per job, so the cheap model was always the saving and the free tier never was. None of the free generators in video three improves on the Veo baseline for a recurring photoreal character, and the one new model, Meta's Muse, is not offered in Bulgaria or the EU. Three things from the videos are worth keeping: video one's division of labour (a strong model plans, scripts or a cheap model execute), Google Flow's 50 free daily credits, and video two's MIT-licensed Marketing Skills library for the business projects.

**Ten facts to hold in mind while reading**

| Fact | Consequence |
| --- | --- |
| The three transcripts were not attached. The videos' claims are taken from the assignment's summaries, and the video-one creator and "Editor V1" skill could not be identified. | Verdicts in section B judge the summarised claims, not the creators' exact words. |
| `glm-5.3-flash-free` was deprecated by OpenCode on 2026-11-18. The paid `glm-5.3-flash` remains at $0.15 input and $0.50 output per million tokens. | The "$0" workflow can no longer be reproduced as shown. |
| "Fully local" is wrong. Only FFmpeg and Python ran locally; all model inference is remote. | Instructions, script text, file paths and command output leave the machine. |
| The team's production sessions ran on Claude Opus 5.5. Fable 5.2 appears only in research sessions, and the earliest videos were made with Codex. | Every "premium model" cost in this report is an Opus 5.5 cost. |
| A spec-driven builder, `shortkit`, already exists in the workspace (created 2026-11-18; v012 was built from a `spec.json`). | The recommendation extends it. Nothing is rebuilt. |
| Cost figures measured from session logs are list-price equivalents. The logs do not show whether the team pays per token or through a subscription. | On a subscription the saving appears as quota headroom and time, not cash. |
| Meta's AI terms could not be read by automated fetch. | Commercial-use wording for Muse and Vibes is unverified. |
| Meta's Muse is not available in Bulgaria or anywhere in the EU. | The one genuinely new generator in video three cannot be used legitimately from here. |
| Higgsfield's Claude connector deducts credits on every generation, and its "unlimited via MCP" trial has ended. | The sponsored "unlimited with Claude" claim is outdated. |
| The cold-email legal points are summaries for orientation, not legal advice. | A lawyer or the regulator's own text decides before any sending. |

## A. Executive summary: three ideas are worth keeping, and none of them is a product to adopt

Each video contains one useful idea and a larger amount of promotion. The table gives the split; the paragraphs after it explain the reasoning.

| Video | Genuinely useful | Discard |
| --- | --- | --- |
| 1. OpenCode, "GLM 5.3 Flash Free", "Editor V1" | The division of labour: a strong model designs the process once, and fixed scripts or a cheap model execute it. Also the price point: a Flash-class model costs cents per job. | The free model (withdrawn), "fully local", the creator's skill (not public), and any plan to move the whole pipeline to OpenCode. |
| 2. Open-source business tools | Marketing Skills (53 MIT-licensed playbooks) for PrintVes and the services offers. Sellbird as a prospect-research tool, tightly bounded. | Self-hosting Mautic, Chatwoot, Novu, Plane, Papermark, GrowthBook, Formbricks or Meilisearch. Zapier MCP as a platform. |
| 3. Free image and video generation | Spending Google Flow's 50 free daily credits before paid credits. | Muse (not available here), Vibes (public, terms unread), Higgsfield "unlimited with Claude" (ended), Coqui XTTS (non-commercial weights), Pinokio (unreviewed install scripts), switching to CapCut. |

**Video one is right about the principle and wrong about where the saving sits.** The team's logs show that the expensive habit is a strong model re-deciding fixed house style on every video: 24.5% of Short spend went to improvised quality checks and transcription, 13.7% to writing code and files that a per-video data file replaces, and 8.7% to exports issued by hand (measured from the Claude Code session logs). External evidence agrees that curated, task-specific skills raise agent pass rates by about 16 points and that vendors advise moving fragile, repeatable operations into scripts ([SkillsBench, arXiv 2602.12670](https://arxiv.org/abs/2602.12670); [Anthropic, Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)). The team already began this conversion with `shortkit`. What the video adds is the price argument: on list prices a 1.6-million-token job costs roughly $0.13–0.28 on paid GLM 5.3 Flash against $3.44–8.00 on Opus 5.5, depending on caching (illustrative arithmetic; the token split is assumed).

**Video two mislabels most of its list, but one item fits immediately.** Only Marketing Skills and Mautic are open source without a commercial carve-out; six tools are open-core and Zapier MCP is a hosted proprietary service. Marketing Skills needs no server and maps directly onto PrintVes's SEO, answer-engine optimisation, comparison-page and conversion work. These are business-project recommendations and stay out of the video pipeline. Nothing in this report proposes a change to Creator OS.

**Video three adds capacity only at the cheap end and no capability the team lacks.** The Flow free tier is the team's existing generator at five Lite clips a day. The face and apparent-age drift that defines the baseline is untouched by anything in the video, and dance motion transfer is not addressed at all. That problem remains with the three-method identity test already designed in the earlier report, *Open Generative AI studio feasibility* (addendum A5).

## B. Verified claims: "free" mostly holds, while "unlimited", "local" and "open source" mostly do not

The claims are as summarised in the assignment, because the transcripts were not available. Verdicts use four labels: true, outdated, misleading, unverified. Where a claim is implied by the summary and not stated in it, the row says so.

| Video | Claim as summarised | Verdict | Evidence |
| --- | --- | --- | --- |
| 1 | A video was edited for $0 of AI inference | **Outdated** (true when recorded) | The free model was listed on 2026-10-16 and moved to "Deprecated models" on 2026-11-18. Official wording was "free on OpenCode for a limited time" ([deprecation commit](https://github.com/anomalyco/opencode/commit/1862f2ce5c4ac5ec9b47b4aea85a5412f8e23a19); [listing commit](https://github.com/anomalyco/opencode/commit/37e3912d8ea5814593b8591bdc85f91cb69949e2)). OpenCode's catalogue holds 53 zero-priced entries, 41 already deprecated. |
| 1 | About 1.6M tokens were used, free | **Unverified** (plausible) | No source for the figure was found. A daily free quota of unpublished size existed ([issue #61327](https://github.com/anomalyco/opencode/issues/61327), user report). |
| 1 | A 38-second video was fully edited | **Unverified** | The video was not located. The closest written match describes a 19.8-second clip taking about 20 minutes with light graphics, and differs from the summary on every specific ([WebSensePro](https://websensepro.com/blog/free-ai-video-editor-how-to-use-glm-53-to-edit-videos-free/)). |
| 1 | The workflow is "fully local" | **Misleading** | Only FFmpeg and Python are local. Inference ran at OpenCode's hosted endpoint and an unnamed provider ([deprecation commit](https://github.com/anomalyco/opencode/commit/1862f2ce5c4ac5ec9b47b4aea85a5412f8e23a19)). The open weights are a 320-billion-parameter model that cannot run on a Mac ([Hugging Face](https://huggingface.co/zai-org/GLM-5.3-Flash)). The docs promised zero retention and no training, but a user report of 2026-11-16 shows the server treating the endpoint as train-on-data ([issue #64304](https://github.com/anomalyco/opencode/issues/64304)). |
| 1 | A Claude Code skill can be reused in OpenCode | **True for the skill folder, misleading for the setup** | `.claude/skills` and `AGENTS.md` load natively ([OpenCode skills docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx)). Hooks, settings, MCP servers and memory do not ([Claude Agent docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/claude-agent.mdx)). |
| 1 | The "Editor V1" skill does the editing | **Unverified** | No public copy was found on GitHub, skills directories or in search. The nearest tutorial gates an unnamed skills ZIP behind an email form. |
| 1 | GLM 5.3 Flash is good enough for agent editing work (implied) | **Unverified for this use** | Vendor benchmarks place it near Claude Opus 4.8 ([Z.ai docs](https://docs.z.ai/guides/llm/glm-5.3-flash.md)). No benchmark against Opus 5.5 or Fable 5.2 was found, and no independent report of a long media-automation session. |
| 2 | The tools are open source | **Misleading** | Marketing Skills is MIT and Mautic GPL-3.0. Novu, Chatwoot, Papermark, GrowthBook, Formbricks and Meilisearch keep features under enterprise licences. Zapier MCP is a hosted proprietary service ([zapier.com/mcp](https://zapier.com/mcp)). |
| 2 | Novu is a customer-reactivation tool | **Misleading** | Novu describes itself as "communication infrastructure for agents and products": a notification API and workflow engine ([Novu repository](https://api.github.com/repos/novuhq/novu)). |
| 2 | Mautic replaces paid marketing automation | **True on features, misleading on cost** | It needs a patched PHP and MySQL server, several cron jobs and an external sending provider, and had two advisories rated 9.9 in 2026 ([Mautic cron docs](https://docs.mautic.org/en/latest/configuration/cron_jobs.html); [CVE-2026-9558](https://advisories.gitlab.com/composer/mautic/core/CVE-2026-9558/)). |
| 2 | Chatwoot is a free alternative to paid support desks | **True for the core inbox, misleading on AI** | The Captain AI assistant is "Not included in Community Edition", and the free cloud plan is live chat only ([Chatwoot self-hosted plans](https://www.chatwoot.com/pricing/self-hosted-plans); [Chatwoot pricing](https://www.chatwoot.com/pricing)). |
| 2 | Sellbird runs outreach on your Claude plan | **True, with unverified terms** | It drives the Claude Code or Codex CLI on a subscription ([Sellbird README](https://github.com/ethanplusai/sellbird/blob/main/README.md)). Whether subscription terms allow that automated use was not checked. |
| 2 | Marketing Skills is a free skill library | **True** | 53 Markdown skills, MIT, version 2.14.13 ([marketplace.json](https://github.com/coreyhaines31/marketingskills/blob/main/.claude-plugin/marketplace.json)). |
| 3 | "Muse AI" gives free unlimited video | **Misleading, and not available here** | Meta says free "for most of what people need"; one user's roughly 40 clips used 99% of a weekly quota; Muse is not offered in Europe ([Meta Newsroom](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/); [creator report](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en); [third-party analysis](https://twspace.substack.com/p/meta-muse-europe)). |
| 3 | "Vibes AI" is a free second video service | **True as to free; "unlimited" and commercial use unverified** | Meta sells Meta One tiers for "more images and videos" and publishes no quota ([Meta Newsroom, Meta One](https://about.fb.com/news/2026/09/introducing-meta-one-subscription-service-more-features-ai/)). Meta's AI terms could not be read. |
| 3 | Google Flow and Nano Banana are free | **True but capped** | "50 Google Flow credits per day", and video may be blocked for non-subscribers from about 14:00 to 17:00 UTC ([Flow Help, credits](https://support.google.com/flow/answer/16526234)). "Unlimited free images" is unverified: no official per-image cost was found. |
| 3 | Higgsfield is unlimited through Claude (sponsored) | **Outdated** | The Unlimited MCP offer was a 24-hour new-user trial claimable "until July 31" 2026 ([Higgsfield, 2026-07-28](https://higgsfield.ai/blog/unlimited-mcp)). Today "every generation through the connector deducts credits, regardless of your plan" ([Higgsfield, 2026-10-27](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)). |
| 3 | Coqui TTS is a free voice | **True for the code, misleading for monetised use** | The code is MPL-2.0, but the XTTS v2 voice-cloning weights are under the non-commercial Coqui Public Model License ([Hugging Face](https://huggingface.co/coqui/XTTS-v2)). |
| 3 | Install it with Pinokio | **True that it works; the risk is unstated** | Pinokio's README says "Scripts can run anything", and there is no sandbox ([Pinokio repository](https://github.com/pinokiocomputer/pinokio)). |
| 3 | Finish the edit in CapCut for free | **True, with terms to note** | CapCut's terms take a perpetual, sub-licensable licence over user content; exports using Pro assets need Pro ([CapCut Terms of Service](https://www.capcut.com/clause/terms-of-service)). |

The pattern across all three videos is the same: the strongest words ("unlimited", "local", "open source", "$0") come from the least reliable sources, several of them sponsored or carrying affiliate links.

## C. FilmCraft opportunity: a cheap model can operate four commands, not improvise the edit

**OpenCode with GLM 5.3 Flash cannot be relied on to execute the FilmCraft process as it exists today, and nobody has shown that it can.** As an operator of a fixed sequence of commands it is plausible, and that narrower claim can be tested for cents. Four findings support this position.

First, today's process is improvisation by a strong model. A Short took 33–78 API round-trips at 110,000–195,000 context tokens each, with 3–11 export invocations, inline FFmpeg typed 7–13 times for loudness alone, and a freshly written set of Python scripts per video (measured from session logs and `scripts/`). Agents remain weak at exactly this kind of open-ended work: on AgenticVBench's 100 video post-production tasks the best agent stack "barely crosses 30%" ([arXiv 2605.27705](https://arxiv.org/abs/2605.27705)).

Second, the evidence for this model on this job is thin. Vendor benchmarks compare it with Claude Opus 4.8, a previous generation. The only concrete editing example found is a 19.8-second clip that took about 20 minutes with the creator's own skill, FFmpeg and Python, and no desktop editor. User reports against GLM 5.3 Flash in OpenCode describe repeated or mixed-language output, an assistant answering a "phantom" conversation at about 290,000 tokens of context, and terminated runs ([issue #62900](https://github.com/anomalyco/opencode/issues/62900); [issue #58086](https://github.com/anomalyco/opencode/issues/58086)). These are individual, unverified reports.

Third, the harness changes the failure pattern. OpenCode compacts automatically, keeps "about 15,000 tokens" of recent history, and its docs state "Compaction is lossy" ([compaction docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/compaction.mdx)). The team's own sessions ran at a median of 234,204 tokens per call. A long editing session would lose exact cut points and "what is already rendered" unless that state lives in files.

Fourth, the two vision tasks cannot be handed over on current evidence. Image input is confirmed for the model, but in one hands-on test it misread a maximum of 30,000 as 300,000 ([Apidog](https://apidog.com/blog/glm-5-3-flash-free-opencode/)). Reframing choices and frame review decide whether a face stays in frame, and those were already the joint-top correction class in the team's logs.

### Rendering is local and free; every model call is remote

FFmpeg, FilmCraft, Kokoro and Whisper run on the team's Mac with no per-use fee, and video and audio files stay on disk unless a frame is attached to a prompt. Model inference is always remote, whichever harness is used. In an OpenCode session the contents of `AGENTS.md`, any loaded skill, `brief.txt` and `script.txt` if read, absolute file paths (which contain the account name), shell command lines and their output all go to OpenCode's gateway and on to a model provider. Privacy terms differ sharply between models: several free models explicitly retain or train on prompts, while the paid GLM 5.3 Flash is listed with "0 days" retention on the Go subscription ([models docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx); [Go docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/go.mdx)). The `FILMCRAFT_CONTROL_TOKEN` rule in `AGENTS.md` matters more here: any command output that echoed the token would be sent to a third party.

### The instruction layer ports to OpenCode; the safety layer does not

The workspace has no `.claude/` directory, no skill and no `CLAUDE.md` today, so the only thing that would carry over now is `AGENTS.md`. The table covers what would happen once a skill exists.

| Claude Code feature | In OpenCode 2.x | Source |
| --- | --- | --- |
| `AGENTS.md` project instructions | Read as-is; root file is re-sent as system context | [instructions docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/instructions.mdx) |
| Skill folders (`.claude/skills`, `~/.claude/skills`) | Loaded natively, including every unrelated global skill unless disabled | [skills docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx) |
| Skill frontmatter | Only `name`, `description`, auto-invoke and `disable-model-invocation` are interpreted. `allowed-tools` is ignored | [skills docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx) |
| Scripts bundled with a skill | Usable; paths resolve from the skill folder, contents are not auto-loaded | [skills docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/skills.mdx) |
| Permission settings and modes | **Not carried.** The default rule allows every action, including shell and edits outside the project, without asking. Rules must be rewritten | [permissions docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx) |
| Hooks | **Not carried.** Hooks are a TypeScript plugin API | [plugins docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/plugins.mdx) |
| MCP servers (the FilmCraft Bridge) | **Not carried.** Must be re-declared under `mcp.servers`; tools are wrapped in Code Mode by default | [MCP docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/mcp-servers.mdx) |
| Slash commands and subagent definitions | **Not carried.** Separate folders and frontmatter | [commands docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/commands.mdx); [agents docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/agents.mdx) |
| Auto-memory (`MEMORY.md`) | **No loader.** The shortkit virtual-environment note would have to be copied into `AGENTS.md` or a skill | Inference from the OpenCode source search |
| `/usage`, `/loop`, auto mode, agent teams | Not available | [Claude Agent docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/claude-agent.mdx) |
| Usage accounting | Available: `opencode stats --cost --models`, `session export`, JSON output from `opencode run` | [CLI docs](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/cli/commands.mdx) |

Two security facts belong beside this table. OpenCode's own policy states it "does **not** sandbox the agent" and that the permission system "is not designed to provide security isolation" ([SECURITY.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/SECURITY.md)). It also had three high or critical advisories in 2026 ([advisories](https://github.com/anomalyco/opencode/security/advisories)). A downloaded skills ZIP, installed the way the nearest tutorial describes, would hand an unreviewed package to an agent with unprompted shell access.

### Eleven of fifteen pipeline tasks are mechanical once a per-video data file exists

The evidence column is measured from this workspace. "Spec" means the per-video `spec.json` that `shortkit` already reads.

| Task | Who should do it | Evidence |
| --- | --- | --- |
| FFmpeg commands | **Script** | Typed inline every video; the largest activity share for Shorts (16.4%). Functions exist in `shortkit/qa.py` with no command to call them. |
| Video assembly | **Script**, driven by the spec | Eight build scripts repeat 42–65% of their lines and use 21 FilmCraft commands in total. `shortkit-skeleton.py` built v012 from a spec. |
| Subtitle placement | **Script** for timing, style and margin; **cheap model with a skill** to reconcile Whisper text to the approved script | Caption margin drifted between 0.07, 0.19 and 0.26; captions are imported in only two of eight build scripts. |
| Audio normalization | **Script** | The export wrapper accepts a loudness target; limiter ceilings are hard-coded per script. |
| File naming | **Script** (a scaffold command) | Folder layouts differ between v006–v008 and v009–v012. |
| Timeline transitions | **Script**; which cuts get one belongs in the spec | Three effects are ever used (flash 36 times, zoom blur 24, dip 8). |
| Shot validation | **Script** | `shortkit-plan.py` already reports missing and too-short sources. |
| Export settings | **Script** | One preset is named in `AGENTS.md`; no script exports; the model issued 3–11 exports per Short by hand. |
| QC checks | **Script**; the agent reads a pass or fail report | `AGENTS.md` step 11 requires the checks and nothing enforces them. |
| Reframing | **Hybrid**: a script applies the framing, a strong vision model chooses or approves it | Framings are hand-picked per shot; reframing is the joint-top correction class. |
| Shot selection | **Strong model** | Shot tables carry comments tying shots to narration beats; no automation exists. |
| Pacing | **Strong model** for structure, **script** for beat snapping | `shortkit/structure.py` and `timing.py` already convert bars to frame-accurate cuts. |
| Script wording | **Strong model or a person** | Approved wording is binding under `AGENTS.md`; voice is a recurring correction class. |
| Visual review of frames | **Strong multimodal model**, fed one script-made contact sheet | 12.9% of Short spend; 103 single-image reads in the main session. |
| Debugging | **Strong model**, with known fixes written into the skill | Tool-error rate of 3.6–6.3%; FilmCraft CLI calls are the top error category; 15 app restarts. |

The cheap-model role that survives this table is narrow: run plan, build, export and QC in order, read the QC report, apply a named fix or stop and escalate. Research on skills points the same way. Curated skills helped, while weaker models fell below their no-skill baseline when skills were generic or self-selected ([The Decoder, reporting arXiv 2604.04323](https://the-decoder.com/agent-skills-look-great-in-benchmarks-but-fall-apart-under-realistic-conditions-researchers-find/)). The cheap model should invoke fixed commands and should not compose FFmpeg or FilmCraft commands, nor write or revise the skill.

### A minimal, safe comparison test on one finished Short

The test cannot run yet: the `export` and `qc` commands and the skill it exercises do not exist and must be written first, by the premium model and reviewed by a person. The design merges the two research notes and substitutes for the withdrawn free model.

**Job.** Rebuild v012 (22.19 s, 1080×1920, 30 fps; the only spec-driven Short) from its `spec.json`. This tests "execute an existing plan", which is the claim video one makes.

**Isolation.** Each run gets a fresh copy in a directory outside `/Users/Codes/faceless-youtube`, containing only the inputs, `spec.json`, `scripts/shortkit/` and its commands, the music and sound-effect catalogues, the skill and `AGENTS.md`. The `.fcproj`, `exports/`, other videos, session logs and anything holding credentials are not copied. FilmCraft runs in headless project mode only, which `shortkit/filmcraft.py` already supports, so the live app, the Bridge on port 9876 and the control token are never involved; the token is also stripped from the environment before launch. For an OpenCode arm, add: `OPENCODE_DISABLE_CLAUDE_CODE=1`; permissions set to ask for shell and edit and deny for outside directories, web access and edits to copied assets; no third-party skills, plugins or MCP servers; no `opencode serve`, `opencode web` or `--auto`; a pinned version installed from the Homebrew tap or standalone binary; and a `steps` cap on the agent.

**Hold constant.** Same machine, FilmCraft and CLI 0.20.1, identical inputs and spec, identical skill text, one kickoff prompt, a fixed script of allowed follow-up prompts, a limit of three attempts and 30 minutes per run, and no paid generation, upload or publishing.

**Arms.** Step 0 comes first: run the four commands by hand, twice, with no model. This measures render-to-render noise and shows whether execution needs a model at all. Arm A is Opus 5.5 with the skill in a fresh session. Arm B is Claude Haiku 5.5 inside the existing Claude Code setup, which needs no new software; a Claude Code skill can set its own `model` and `effort` ([Claude Code skills documentation](https://code.claude.com/docs/en/skills)). Arm C is optional and needs separate approval: OpenCode with paid `glm-5.3-flash`. Three runs per arm.

| Metric | How it is measured | Pass threshold for the cheap arm |
| --- | --- | --- |
| Output quality | Frame similarity against the reference export; integrated loudness, true peak, silence and black-frame detection; caption and label text against the approved wording | Similarity no lower than the Step 0 noise floor minus 0.02; loudness within ±1 LU; true peak at or below −1 dBTP; no new silence over 0.5 s or black frames; wording exact, two lines at most, inside the house margin |
| Rendering accuracy | `ffprobe` on the export; timeline JSON compared with a reference rebuild | 1080×1920, 30 fps, H.264 and AAC 48 kHz stereo exactly; duration within one frame; clip counts and text identical; timing within one frame; scale within 1%; position within 5 px |
| Completion rate | MP4 exists and `qc` passes with no human help | 3 of 3 runs (2 of 3 is conditional) |
| Errors and retries | Tool errors, export invocations, rebuilds, repeated commands, compaction events | Two export invocations per run at most (premium history: median 5); one retry at most |
| Runtime | Wall clock from kickoff to passing QC | No more than twice the arm A median |
| Token consumption | Input, output and cached tokens from each tool's own usage record | Report all; price any free model at its paid list rate |
| Cost per successfully completed video | Total cost of all runs divided by successful runs | Under 25% of arm A |
| Human intervention required | Prompts beyond the scripted ones; permission prompts; rule violations such as touching `assets/` | Zero per run; fail if more than one across three runs |

**Decision rule, fixed in advance.** Adopt the cheap executor for assembly if completion, rendering accuracy, audio and intervention thresholds all pass. If it completes but needs interventions, keep the scripts and run them from the premium model at low effort. If Step 0 passes on its own, run assembly with no model and keep the premium model for planning and review only. The similarity threshold must come from Step 0; the notes' placeholder of 0.97 is not a measurement.

## D. Video generator comparison: no free tool fixes face drift, and only two options transfer dance

**None of the generators in video three beats the team's baseline on the properties that matter.** The baseline is attractive photoreal clips from Veo 3.1 in Flow whose faces and apparent age change during the clip. Muse is unavailable in Bulgaria and the only evidence on it reports the same drift; Vibes is public, unspecified and unread on terms; the Flow free tier is the baseline itself. Generator prices, the motion-transfer options and the identity mechanism were researched in *Open Generative AI studio feasibility*; this section adds only what the three videos change.

**Access and terms**

| Generator | Bulgaria | Cost | Limits | Commercial terms | Watermark |
| --- | --- | --- | --- | --- | --- |
| Meta Muse agent (Muse Video) | **Not available** in the EU | $0 inside a weekly quota; $20 or $100 a month for more | Quota unpublished; about 40 clips used 99% for one user; payment card required | **Unverified**; no Muse terms were read | Invisible watermark planned for video; visible unverified |
| Meta Vibes / Meta AI | "Europe" since November 2025; Bulgaria unconfirmed | $0; Meta One $7.99 or $19.99 for "more" | Unpublished | **Unverified**; posts are public and remixable | Unverified |
| Google Flow free tier | Yes, on the official list | $0 | 50 credits a day, about 5 Veo 3.1 Lite clips; video may be blocked 14:00–17:00 UTC | Google "won't claim ownership"; free-tier restrictions unverified | Invisible SynthID always; visible is a toggle |
| Google Flow paid (current baseline) | Yes | AI Pro $19.99 for 1,000 credits, about $0.20 per 8 s Lite clip | Monthly credits plus 50 a day; no rollover | Same as above | Same as above |
| Higgsfield (web or Claude connector) | No restriction seen; not checked | From $15 a month; about $0.49 per 5 s Kling 3.0 clip on Plus | Credits; "unlimited" on the website only, for manual use | No ownership claim; rights not tied to plan; may train on content | None on paid downloads |
| Kling Motion Control (API) | Not checked | $0.126–0.168 per second, about $1.26–1.68 per 10 s | Prepaid units, or per second through a reseller | Reseller endpoint tagged "Commercial use" | Not researched |
| Wan Animate 2 on a rented GPU | Yes (own render) | About $0.02–0.06 per clip in compute, plus about $7 a month storage; timings are assumptions | GPU time only | Apache 2.0 weights | None; self-disclosure is the only safeguard |

Sources: [Meta Newsroom](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/), [Meta One](https://about.fb.com/news/2026/09/introducing-meta-one-subscription-service-more-features-ai/), [Flow Help, credits](https://support.google.com/flow/answer/16526234), [Flow Help, availability](https://support.google.com/flow/answer/16353544), [Flow Help, get started](https://support.google.com/flow/answer/16353333?hl=en), [Higgsfield help centre](https://higgsfield.ai/creator-hub/help-center/account/who-owns-my-generations-and-can-i-use-them-commercially), [fal, Kling Motion Control](https://fal.ai/models/fal-ai/kling-video/v3/pro/motion-control), and the earlier report for Kling and Wan prices.

**Capability against the baseline**

| Generator | Character references | Identity preservation | Dance motion transfer | API or automation |
| --- | --- | --- | --- | --- |
| Meta Muse agent | First-frame image, inexact | Anecdotal: human reference accuracy reported as low; "the face changes too much" | No evidence of any | None |
| Meta Vibes / Meta AI | "Animate your own images"; likeness of self or friends | Unknown; one guide advises checking for face drift | No evidence of any | None |
| Google Flow free tier | First frame; Omni Flash takes up to 6 references | **The baseline problem** | No | None |
| Google Flow paid | Same | **The baseline problem** | No; editing uploaded video is unsupported in the EEA | None |
| Higgsfield | Soul Character, trained from photos | Depends on the model chosen | Yes, through Kling Motion Control | Connector, CLI and a separate API, all charged |
| Kling Motion Control | One character image plus a driving video | Not measured | **Yes**, up to 30 s | Official API |
| Wan Animate 2 | One character image plus a driving video | Not measured | **Yes** | Full control through ComfyUI |

Sources: [creator report on Muse](https://note.com/aivy_lab/n/nd44569709beb?hl=en), [Atlas Cloud collection of user posts](https://www.atlascloud.ai/blog/tips/meta-muse-video-early-examples), [Meta Vibes page](https://ai.meta.com/meta-ai/vibes/), [Higgsfield connector post](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP).

**Muse is the only new model, and it fails on access before quality.** Using it from Bulgaria would mean misrepresenting location on a product that asks for a payment card, which is an account-ban risk and not a production plan. Viewers searching "Muse AI video generator" from here are more likely to land on one of several unaffiliated lookalike sites than on Meta's product.

**Vibes is a poor home for a proprietary recurring character.** Meta's help page states that posts on Meta AI and Vibes are public, and other users can remix them ([Meta Help Center](https://www.meta.com/help/artificial-intelligence/1692468361674368/), read through a search extract only). Until someone reads Meta's AI terms in a browser, output should be treated as not cleared for monetised channels.

**Higgsfield through Claude is a convenience layer with no cost advantage.** The connector is real and official, requires a paid plan, has no built-in spending limit, and Higgsfield states that unlimited access is "intended for manual use, not for automated or programmatic generation" ([Higgsfield help centre](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp.md)). Driving the website with automation to obtain "free" volume would breach its terms.

**The identity problem and dance remain exactly where the earlier report left them.** The earlier report explains the mechanism (image-to-video receives identity in one frame and drifts toward an average face, worst on small faces in full-body 9:16 shots) and proposes a three-day, roughly $30–50 test of three methods against the Veo baseline (addendum A5). Nothing in video three changes that test or substitutes for it. For dance, the choice is still between Kling Motion Control and Wan Animate 2.

## E. Business-tool opportunity: one tool fits now, one merits a bounded trial, one is conditional

These recommendations concern the business projects (PrintVes, VenueChef and the services offers) and are separate from the video pipeline. No tool here is proposed for Creator OS.

| Tool | Actual functionality | Licence | Hosting cost | Maintenance burden | Our relevant project | Existing alternative | Priority |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Marketing Skills | 53 Markdown playbooks in Agent Skills format for SEO, answer-engine optimisation, conversion, copy, ads, outbound and strategy | MIT | None; files in a repository | Low: re-pull occasionally and re-review changes | PrintVes (SEO, comparison and programmatic pages, conversion, content); services offers | Ad hoc prompting with Claude Code | **High** |
| Sellbird | Self-hosted Python outbound pipeline: finds companies, reads their sites for buying signals, infers and verifies an email, drafts with a Claude or ChatGPT subscription, sends from your mailbox | AGPL-3.0 since v0.4.0 (MIT before) | No server. Separate domain and mailbox (about $7 a month per its docs), warm-up service, optional lookups at cents per 1,000 | Medium to high: pre-1.0, one main maintainer, legal and deliverability work, approving every email, consumes Claude quota | Web development, SEO and answer-engine services, VenueChef | Manual prospect research; referrals and inbound | **Medium** (research and export mode only) |
| Chatwoot | Shared multi-channel support inbox with a live-chat widget | MIT core; `enterprise/` commercial; Captain AI paid | Cloud free for 2 agents (live chat only), $19 per agent for all channels. Self-hosted needs 4 GB RAM (assumed €10–20 a month) | Medium to high self-hosted: monthly releases and several 2026 CVEs | PrintVes and VenueChef support | Shared mailbox plus each platform's own inbox | **Medium–low** (only if a real inbox problem exists; cloud) |
| Mautic | Marketing automation: campaigns, segments, scoring, forms, landing pages | GPL-3.0 | Self-host only (assumed €5–15 a month) plus Amazon SES at $0.10 per 1,000 emails | High: cron jobs, bounce handling, sender reputation, major upgrades, two CVEs rated 9.9 in 2026 | PrintVes email marketing | Brevo or MailerLite free and low tiers | **Low** |
| Novu | Notification infrastructure: API, workflows and in-app inbox across email, SMS, push and chat | MIT core; `enterprise/` commercial | Cloud free for 10,000 runs a month; Pro from $30. Self-hosted needs MongoDB, Redis and four services (assumed €10–20 a month) | Medium to high self-hosted; low on cloud | VenueChef, only if notification needs grow | Direct calls to an email provider | **Skip** |
| Plane | Project and issue tracker | AGPL-3.0; paid tiers for extras | Cloud free to 12 users; Pro $6–8 per user. Self-hosted needs 2 vCPU and 4 GB | Medium self-hosted | Internal coordination | Whatever tracker is in use today | **Skip** |
| Zapier MCP | Hosted MCP server exposing Zapier app actions to AI clients | Proprietary service; not open source | Included in Zapier plans; two tasks per successful call | Low to run; ongoing permission hygiene | Any agent workflow missing a direct API client | Direct API calls or existing connectors | **Low** |
| Papermark | Tracked document sharing and data rooms | AGPLv3; `ee` commercial | Cloud free for 50 documents; €24–99 and up paid. Self-hosted needs Postgres, S3, Resend and Tinybird | High self-hosted relative to value; public repository lags | Proposals for web and SEO services | A PDF link or a proposal page with analytics | **Low** |
| GrowthBook | Feature flags and A/B testing with a statistics engine | MIT core; `enterprise` directories commercial | Cloud free for 3 users; Pro $40 per seat. Self-hosted is one image plus MongoDB | Medium; needs an event data source | PrintVes conversion work | Analytics plus sequential manual changes | **Low now** |
| Formbricks | On-site and in-app surveys | AGPLv3; `ee` commercial; SDKs MIT | Self-hosted free but seven services; paid suite custom-priced | Medium to high self-hosted | PrintVes conversion research | A simple form or survey widget | **Low** |
| Meilisearch | Full-text and hybrid search engine | MIT Community; BUSL-1.1 Enterprise | Cloud from $20 a month; self-hosted is a single service | Low to medium | None today; VenueChef search later if needed | The platform's built-in search | **Skip for now** |

Hosting figures marked "assumed" are the researcher's unsourced estimates for a small EU server. Vendor prices are from [Chatwoot](https://www.chatwoot.com/pricing), [Novu](https://novu.co/pricing), [Plane](https://plane.so/pricing), [Papermark](https://www.papermark.com/pricing), [GrowthBook](https://www.growthbook.io/pricing), [Meilisearch](https://www.meilisearch.com/pricing), [AWS SES](https://aws.amazon.com/ses/pricing/) and [Zapier](https://zapier.com/mcp). The team's actual traffic, list sizes, support volume and current tools are unknown, so priorities rest on the business descriptions given.

### Three tools recommended for further evaluation, and no more

**1. Marketing Skills: an immediate opportunity.** Clone the repository, read the skills, and copy a first set into the PrintVes project by hand: `product-marketing`, `seo-audit`, `ai-seo`, `schema`, `site-architecture`, `programmatic-seo`, `competitors`, `competitor-profiling`, `content-strategy`, `copywriting` and `cro`. Write the `.agents/product-marketing.md` context file for PrintVes first, because every skill reads it. Do not install the whole plugin, do not run `npx skills add` (it runs a third-party CLI and reports install telemetry), and do not run the bundled scripts until someone has read them. The skills are written for software companies, so expect to rewrite examples such as free trials into print terms such as quote requests and reorders. Measure on one deliverable, for example a set of comparison pages, against current output before using it in the other businesses. Four skills were read in full and all 53 descriptions; the remaining bodies were not ([repository](https://github.com/coreyhaines31/marketingskills)).

**2. Sellbird: a bounded trial in research mode.** Its signal catalogue matches what the team sells unusually well: no schema markup, stale blog and blocked AI crawlers for the web and SEO services; no online booking for VenueChef ([signals docs](https://github.com/ethanplusai/sellbird/blob/main/docs/signals-and-pipeline.md)). Used only to discover, profile and export a prospect list, it needs no server and costs cents. Three cautions apply before any trial. The project is eight months old, changed its name and licence within the last two weeks, and has one dominant maintainer. Its `CLAUDE.md` is written to an AI agent and steers it to install packages, download a browser and recommend an affiliate service, so the repository should be opened for reading only, never in an agent session with a "set this up" request. And it drives a Claude subscription in a loop, throttled to 80% of quota by default; whether the subscription terms permit this was not verified, and the team uses that quota for daily work.

**3. Chatwoot: conditional.** Worth evaluating only if support messages across brands are being missed or duplicated today. Start on the hosted free or $19-per-agent plan; do not self-host.

**Interesting but not needed now:** GrowthBook when traffic supports experiments; Formbricks when a specific research question needs on-site surveys; Meilisearch if a product needs search; Novu if VenueChef outgrows simple email notifications; Zapier MCP for one-off glue; Papermark's hosted free tier for proposals; Mautic and Plane, where existing hosted services cost less in total.

### Sellbird guardrails: compliance and human approval before a single email is sent

This is a summary for orientation and not legal advice. Two separate tests apply to every cold email. GDPR requires a documented legitimate interest, a statement of where the address came from at the first contact, and an unconditional right to object ([GDPR Art. 14](https://gdpr-info.eu/art-14-gdpr/); [GDPR Art. 21](https://gdpr-info.eu/art-21-gdpr/)). The recipient country's electronic-privacy rules then decide whether the email may be sent at all. Bulgaria allows unsolicited commercial email to businesses unless the address is on the register kept by the Commission for Consumer Protection, and the message must be identifiable as unsolicited commercial email ([CMS guide, Bulgaria](https://cms.law/en/int/expert-guides/ecommerce-in-cee/bulgaria)). Germany treats advertising email without prior express consent as unlawful with no business exception ([UWG §7](https://www.gesetze-im-internet.de/uwg_2004/__7.html)), and a vendor-compiled country table lists most other EU states as opt-in ([Leadfeeder/Dealfront](https://www.leadfeeder.com/blog/sales-prospecting/cold-calling-illegal-ireland/)). An automated pan-EU campaign from Sofia is therefore not lawful by default. Sellbird has no check against the Bulgarian register, and its optional compliance service does not support Bulgaria as a sender country ([sellbird.yaml](https://github.com/ethanplusai/sellbird/blob/main/sellbird.yaml)).

| Guardrail | What it means in practice |
| --- | --- |
| Human approval stays on permanently | Keep `require_approval: true`; never enable autopilot. A person reads every first email and every reply, and checks each factual claim about the prospect's site, because Sellbird's own docs warn those claims can be wrong. |
| Separate sending identity | A dedicated domain and mailbox with SPF, DKIM and DMARC. Never send from PrintVes, VenueChef or agency primary domains, whose order confirmations depend on their reputation. |
| Low volume | Well below the tool's default of 50 a day: about 10–20 new contacts a day per mailbox after warm-up. Gmail's 0.3% complaint ceiling applies at any volume ([Google sender guidelines](https://support.google.com/a/answer/81126?hl=en)). |
| Restricted geography and recipients | Opt-out jurisdictions only (Bulgarian companies after register screening, UK and Irish limited companies, US businesses). Exclude free-mail and personal-looking addresses and sole traders. |
| One suppression list | Opt-outs, complainants, existing customers and competitors, shared across the businesses and loaded into `do_not_contact`. |
| Complete first message | Sender identity, postal address, a statement of where the address was found, and a one-line opt-out honoured immediately. Sellbird's shipped footer lacks the source statement. |
| LinkedIn automation off | Its own config warns it violates LinkedIn's terms. |
| Written assessment | A short legitimate-interest assessment per campaign, kept on file. |

Sending is a separate decision from research. Until a lawyer or primary legal text confirms the Bulgarian register procedure and the position for each target country, the trial stops at an exported list.

## F. Cost assessment: the agent is two-thirds of a Short's cost today, and the proposal reverses that

**A finished 30-second video costs roughly $6.30–6.90 today and a projected $2.30–3.90 under the proposal, with unsuccessful generations and rework included.** After the change, generation becomes the larger share, which makes the keep rate for identity-critical clips the next cost lever. All agent figures are list-price equivalents for Opus 5.5.

### Inputs, with their status

| Input | Value | Status |
| --- | --- | --- |
| Generated 8 s clips placed in a 30 s video | 3–4 (5–6 in the older one-clip-per-shot style) | **Measured**, v009–v012 |
| Clips placed in a 60 s video | 6–7 (up to 12) | **Extrapolated** from the Shorts ratio |
| Clips placed in a 3-minute video | 16–22 at the Shorts ratio; about 30 at the documentary ratio | **Extrapolated**; no such video exists in the workspace |
| Raw price of one 8 s Veo 3.1 Lite clip | $0.20 (10 credits; AI Pro at $19.99 for 1,000 credits) | Credit cost official; plan price from a third-party page |
| Keep rate for identity-critical clips | 1 usable in 3 (sensitivity: 1 in 4 and 1 in 2) | **Assumption**; no measured rate exists for any generator on the team's characters |
| Agent cost per Short today | Median $4.47, range $2.76–6.31 (v007–v011, 24–44 s) | **Measured**; already includes rework |
| Agent cost for 60 s today | $4–9 | **Extrapolated** (fixed overhead dominates) |
| Agent cost for 3 minutes today | 180 s × $0.069 = $12.42; $15–25 if run as one long uncompacted session | **Extrapolated** from the 12-minute documentary |
| Agent cost with spec and scripts, premium model only | $1.00–1.50 / $1.30–2.20 / $3–6 | **Projection**, untested |
| Agent cost when scripts or a cheap model run assembly | $0.50–0.90 / $0.70–1.30 / $1.50–3 premium, plus cents for the executor | **Projection**, untested |
| Kokoro, Whisper, FilmCraft, FFmpeg | No per-use fee | Local |
| Still images (0–2 per Short) | Not costed | **Missing**: no regeneration count or per-image subscription cost is recorded |

**How failures and retries enter the numbers.** Unsuccessful generations enter through the keep rate: cost per usable clip is the raw price divided by the keep rate, so $0.20 ÷ 1/3 = **$0.60**. Agent rework is already inside the measured figures, because they are totals per finished video: a Short needed a median of 5 export invocations and 4 user turns after its first export, and 37% of Short spend ($17.66 of $47.84) fell after the first export. Hard tool failures were rare (3.6% and 6.3% of tool results) and direct error recovery was about 2–3% of spend. All seven Shorts were finished, so for the current pipeline the measured cost is the cost per successful video.

### Cost per successful finished video

Generation is Veo 3.1 Lite on AI Pro at $0.60 per usable clip. Totals are generation plus agent.

| Pipeline | 30 seconds | 60 seconds | 3 minutes |
| --- | --- | --- | --- |
| **Current**: ad hoc Opus 5.5 sessions | 3–4 clips = $1.80–2.40; agent $4.47; **total $6.27–6.87** (full measured agent range gives $4.56–8.71) | 6–7 clips = $3.60–4.20; agent $4–9; **total $7.60–13.20** | 16–22 clips = $9.60–13.20; agent $12.42; **total $22.02–25.62** (about $33–43 with 30 clips and one long session) |
| **Variant A**: one session per video; spec, export and QC commands; one skill; same model | $1.80–2.40 + $1.00–1.50 = **$2.80–3.90** | $3.60–4.20 + $1.30–2.20 = **$4.90–6.40** | $9.60–13.20 + $3–6 = **$12.60–19.20** |
| **Variant B**: as A, with scripts or a cheap model running assembly | $1.80–2.40 + $0.50–0.90 = **$2.30–3.30** | $3.60–4.20 + $0.70–1.30 = **$4.30–5.50** | $9.60–13.20 + $1.50–3 = **$11.10–16.20** |
| **Variant C**: as B, generating on Flow's free daily credits | $0 + $0.50–0.90 = **$0.50–0.90**; needs 9–12 raw clips, 2–3 days of free credits | **$0.70–1.30**; 18–21 raw clips, 4–5 days | **$1.50–3**; 48–66 raw clips, 10–14 days |

Only the 22–44-second range is measured. The 60-second and 3-minute columns are extrapolations, and every Variant row is a projection. Variant C is a lower bound that trades money for calendar time: free credits do not roll over, video may be blocked from 16:00 to 19:00 Bulgarian winter time, and third-party sources conflict on which Veo model the free tier serves.

**The arithmetic behind Variant A's agent figure** uses the notes' middle case: 18 calls × 60,000 context tokens × $0.20 per million = $0.22 in cache reads; about 80,000 tokens written to cache × $8 per million = $0.64; 25,000 output tokens × $20 per million = $0.50; total about **$1.36**, roughly 70% below $4.47. The three activity groups the scripts absorb (improvised QC and transcription 24.5%, exports 8.7%, code writing 13.7%) are 47% of today's Short spend on their own; the rest of the projected saving comes from the smaller context they leave behind.

**What the numbers mean.** Today the agent is 65–71% of a 30-second video's cost ($4.47 of $6.27–6.87). Under Variant B, generation is 67–83% of it. Three consequences follow. One session per video is free to adopt and already large: v006 cost $15.39 because every call re-read about 900,000 tokens left over from v005, against an estimated $5 in a fresh session. Swapping the model alone is a weaker lever than it looks: the same token volume would cost about $2.23 per Short on Sonnet 5.5 and $0.15–0.74 on Haiku 5.5 (estimates that assume identical behaviour, which a weaker model would not show), while a cheap executor's own token cost is cents either way. And once the process is fixed, a keep rate of 1 in 4 instead of 1 in 3 moves a 30-second video's generation cost from $1.80–2.40 to $2.40–3.20, an increase about the size of the whole remaining agent cost under Variant B.

**For a cheap executor, cost per successful video is total cost of all runs divided by successful runs,** and no completion rate has been measured. The token cost stays trivial even at poor rates: if the executor succeeded once in three attempts, a job priced at $0.13–0.28 would cost $0.39–0.84 per success (an illustration, not a forecast). The real cost of failure is human attention and falling back to the premium model, which is why the test in section C counts interventions.

**Dance clips are an add-on, not part of the table.** At the same assumed 1-in-3 keep rate, a usable 10-second Kling Motion Control clip costs $3.78–5.04, so three such clips add $11.34–15.12 to a Short. Wan Animate on a rented GPU is $0.06–0.18 per usable clip on extrapolated timings, excluding about $7 a month of storage and operator time.

## G. Recommendations: use now, test next, ignore for now

Every line is a proposal awaiting approval. The video pipeline and the business projects are listed separately, and nothing is proposed for Creator OS.

| Category | Video pipeline | Business projects (PrintVes, VenueChef, services) |
| --- | --- | --- |
| **USE NOW** (no new vendor, no new software) | Start a fresh agent session for every video. Extend `shortkit` with `export` and `qc` commands, captions and narration in the spec, and one house-style config. Package the sequence as one short skill with a one-page reference for the 21 FilmCraft commands in use. Spend Flow's 50 free daily credits before paid credits. | Copy a reviewed subset of Marketing Skills into the PrintVes project and measure it on one deliverable. |
| **TEST NEXT** (each needs its own approval) | Step 0 and the cheap-executor comparison on a copy of v012, with Haiku 5.5 in Claude Code as the first cheap arm. An OpenCode arm with paid `glm-5.3-flash` only if a non-Anthropic executor is still wanted afterwards. The three-method identity test from the earlier report (addendum A5), which now addresses the largest remaining cost. | Sellbird in research and export mode only. Chatwoot's hosted plan only if a cross-brand inbox problem is confirmed. |
| **IGNORE FOR NOW** | Any free OpenCode model as a production dependency. "Editor V1" and any email-gated skills ZIP. Moving the pipeline to OpenCode. Muse, Vibes and Higgsfield "unlimited with Claude". Higgsfield's connector, unless an agent is later wanted to queue Kling Motion Control jobs at full credit price. Coqui XTTS, Pinokio, and switching to CapCut. | Sellbird sending and autopilot. Self-hosting Mautic, Chatwoot, Novu, Plane, Papermark, Formbricks or GrowthBook. Meilisearch and Zapier MCP until a concrete need appears. |

Two reasons sit behind the "ignore" column for free models. Four free models were withdrawn from OpenCode in the two weeks before this research, so any plan that depends on a specific one will break without notice. And the gap between "free" and paid GLM 5.3 Flash is 13 to 28 cents on a 1.6-million-token job, which is not worth a privacy or reliability risk.

Kokoro stays as the narration voice. It is Apache-licensed and already in use; the only thing Coqui adds is voice cloning, and the model that does it is the non-commercial one.

## H. One-page implementation proposal: seven small changes, each with a decision

Baseline to measure against, from the session logs for Shorts v007–v011: median **$4.47** of agent cost, **43** API calls, **5** export invocations and **4** user turns after the first export per Short.

| # | Change | Measurable benefit | Approval needed | Decision |
| --- | --- | --- | --- | --- |
| 1 | One fresh agent session per video | Removes inherited-context cost: v006 paid $15.39 against an estimated $5. Track context tokens per call. | None beyond agreement; a working habit | **GO** |
| 2 | Add `export` and `qc` commands to `shortkit`, with a JSON pass or fail report and one contact-sheet image | Absorbs the 24.5% of Short spend on improvised QC and transcription and the 8.7% on hand-issued exports. Target: 2 export invocations or fewer per Short. | Authorisation to write and review new pipeline code | **GO** |
| 3 | Extend the spec to narration and captions, move house constants to one config, and stop writing per-video scripts | Removes the 13.7% of spend on code writing and the drift in caption margin and limiter settings. | Same as 2 | **GO** |
| 4 | One assembly skill under 100 lines plus a one-page reference for the 21 FilmCraft commands | Removes repeated command discovery, which was 11–14% of tool-result text. Combined target for 1–4: **$1.50 or less per Short and 20 calls or fewer**, checked on the next three Shorts. | Same as 2; a person reviews the skill | **GO** |
| 5 | Use Flow's 50 free daily credits before paid credits | Up to about 5 raw Lite clips a day at $0. | None; confirm free-tier output quality matches paid | **GO** |
| 6 | Run Step 0 and the cheap-executor comparison on a copy of v012 (Haiku 5.5 in Claude Code) | Decides whether assembly needs a premium model, a cheap model or no model. Pass rule: 3 of 3 unaided runs at under 25% of the premium arm's cost. | Items 2–4 built first; approval of the isolated test | **CONDITIONAL GO** |
| 7 | Add an OpenCode arm with paid `glm-5.3-flash` | Tests a non-Anthropic executor at cents per job. | Installing OpenCode; a Console account and credit purchase (a paid service); sending instructions, script text and file paths to a third-party gateway | **CONDITIONAL GO**, only if item 6 passes and the need remains |
| — | Depend on a free model; install "Editor V1" or similar skill ZIPs; install through Pinokio; switch generator to Muse, Vibes or Higgsfield "unlimited" | None that survives verification | — | **NO-GO** |

Items 2–4 are the only ones that cost real effort. The first `shortkit` build cost $7.21 plus part of v012's $10.15 at list prices, and the notes warn that extending the spec format may take more than one premium session. If the extension costs about the same again (an assumption), a saving of roughly $3 per Short repays it within about three to six Shorts.

For the business projects, kept separate from the pipeline: copying a reviewed subset of Marketing Skills into PrintVes is a **GO**; Sellbird in research and export mode is a **CONDITIONAL GO** after the subscription-terms check; Sellbird sending is a **NO-GO** until the guardrails in section E and a primary-source legal check are in place; self-hosting any tool on the list is a **NO-GO**.

## Final answer

**Cheaper: yes.** The proposal is projected to cut the agent cost of a Short by about 70% and the all-in cost of a 30-second video by roughly half, using the model and generator the team already has. A cheap executor is optional and adds little: once scripts do the work, the remaining premium cost is under a dollar a Short and the executor costs cents. **Simpler: yes.** One data file per video and four commands replace about 400 lines of freshly written Python per Short. **More reliable: yes, in the places the logs show unreliability.** A fixed QC step catches framing, loudness and caption faults before the owner does, and house style stops drifting. None of this touches how the influencers look, and FilmCraft stays the editor.

**What the three videos contributed is a confirmation and two small gains, not a new stack.** Video one confirms a direction the team had already taken the day before the research. Video two supplies one zero-infrastructure library for the business projects. Video three supplies five free clips a day from a tool the team already uses. The more consequential finding is what the cost table shows once the process is fixed: generation becomes most of a video's cost, and the keep rate for identity-critical clips, which nobody has measured, becomes the number that matters. That turns the identity test in the earlier report from a quality question into the next cost decision.

## Evidence limits and sources

**What was not available or not checked.** The three transcripts were not attached, so claims come from the assignment's summaries; the video-one creator, the "Editor V1" skill, and the 38-second and 1.6-million-token details could not be matched to any source. Nothing was installed, run, generated or purchased, so completion rates, output quality and keep rates on the team's own work are unmeasured. Meta's AI terms returned an error to automated fetches; Muse and Vibes output specifications, watermarks and commercial-use wording are unverified. Higgsfield's pricing page did not render, and Bulgarian availability for Higgsfield and Kling was not checked. On cold email, the ePrivacy Directive text, the current Bulgarian Electronic Commerce Act and the French and UK regulators' pages could not be retrieved; the country table comes from a sales-software vendor.

**What is measured, and how far it reaches.** Agent costs are list-price equivalents computed from Claude Code session logs for seven Shorts and one documentary over one week; applying list prices reproduced Claude Code's own cost snapshots to within 0.9%. Per-video attribution is by file-path mention per turn. The earliest videos were built with Codex and are not in the per-video table (about $29.7 at promotional API rates for the priced sessions, an estimate). Savings figures are projections from that one week and have not been tested. Keep rates are assumptions. Several supporting web sources on the generators are affiliate or vendor pages and are weaker than the official pages cited beside them.

**Principal sources.** OpenCode repository at commit `d33b5783` and its docs: [models and pricing](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/console/models.mdx), [permissions](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/services/site/src/docs/content/permissions.mdx), [SECURITY.md](https://github.com/anomalyco/opencode/blob/d33b5783338b8b350aafc09f7dc2701eeba52a9a/SECURITY.md). [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing). [Z.ai GLM-5.3-Flash docs](https://docs.z.ai/guides/llm/glm-5.3-flash.md). [Flow Help](https://support.google.com/flow/answer/16526234). [Meta Newsroom on Muse](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/). [Higgsfield connector post](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP). [Marketing Skills](https://github.com/coreyhaines31/marketingskills) at commit `73573e9` and [Sellbird](https://github.com/ethanplusai/sellbird) at commit `b212385`, both read from disk without executing anything.

**Research notes**, one file per topic with every source and gap listed, are in `/Users/Codes/faceless-youtube/research_notes/Three videos AI tools review/`: `opencode_glm_free_model.md`, `pipeline_determinism_and_cost_baseline.md`, `free_video_generators.md` and `business_tools_matrix.md`. Generator prices, motion-transfer options and the identity mechanism come from the earlier report at `/Users/Codes/faceless-youtube/reports/Open Generative AI studio feasibility.md` and its notes folders.
