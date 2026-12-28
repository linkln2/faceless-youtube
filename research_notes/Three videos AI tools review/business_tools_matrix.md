# Business and marketing tools from the video: identity check, matrix and recommendation (as of 2026-11-19)

Scope notes that apply to every section:

- All figures were retrieved on 2026-11-19 unless another date is given. GitHub numbers come from the GitHub REST API on that day.
- Sellbird and Marketing Skills were cloned read-only and read from disk (Sellbird commit `b212385`, 2026-11-18; Marketing Skills commit `73573e9`, 2026-11-17). Nothing from either repo was installed or executed. The other nine were assessed from LICENSE files, official docs and pricing pages.
- Legal points are summaries for orientation, not legal advice. Several national rules could not be confirmed from primary sources in this session; those are listed under Gaps.
- Self-hosting cost figures marked "assumption" are my estimates for a small EU VPS and are not sourced. Vendor cloud prices are sourced.
- No funding data was researched; see Gaps.

## 1. Project identity, licence and repo health for all eleven tools

### Takeaway
All ten repository links point at the right projects; two have moved or been renamed (Sellbird was "Harvey" until v0.4.0 and switched from MIT to AGPL-3.0 at that release; Papermark now lives at `papermark/papermark`). Only Marketing Skills (MIT) and Mautic (GPL-3.0) are open source without a commercial carve-out; six of the rest are open-core, and Zapier MCP is a hosted proprietary service, not a repository.

### Cited Findings
- **Sellbird** — 6,597 stars, 1,356 forks, created 2026-03-12, last push 2026-11-18, latest release v0.4.0 (2026-11-06); described as "the open-source outreach platform that runs on your Claude or ChatGPT plan"; licence AGPL-3.0. — [GitHub API](https://api.github.com/repos/ethanplusai/sellbird)
- Sellbird versions up to 0.3.x were released as "Harvey" under MIT; from 0.4.0 the licence is AGPL-3.0-only; copyright holder is "Ethan Rogers and the Sellbird contributors". — [NOTICE](https://github.com/ethanplusai/sellbird/blob/main/NOTICE)
- Sellbird contributor concentration: `ethanplusai` 410 commits, next contributor 61, then 12. — [GitHub API contributors](https://api.github.com/repos/ethanplusai/sellbird/contributors)
- **Marketing Skills** — 61,360 stars, 8,947 forks, created 2026-01-15, last push 2026-11-18, release v2.14.13 (2026-11-18), four releases in the prior eight days; licence MIT. — [GitHub API](https://api.github.com/repos/coreyhaines31/marketingskills)
- Marketing Skills contributors: `coreyhaines31` 1,082 commits, `rudycelekli` 210, `aaronbeashel` 41. — [GitHub API contributors](https://api.github.com/repos/coreyhaines31/marketingskills/contributors)
- **Novu** — 40,371 stars, last push 2026-11-19, release v3.20.0 (2026-11-16); self-description "The open-source communication infrastructure for agents and products". — [GitHub API](https://api.github.com/repos/novuhq/novu)
- Novu has no single LICENSE file; the repo root holds `LICENSE-MIT`, `LICENSE-ENTERPRISE` and `EE-PACKAGES-LICENSE`, plus an `enterprise/` directory with `packages` and `workers`. — [GitHub contents API](https://api.github.com/repos/novuhq/novu/contents/?ref=next)
- Novu's enterprise licence covers `enterprise/packages`, limits use to internal operations, forbids commercial hosting, and states that the software may not be used without prior written approval from Novu. — [LICENSE-ENTERPRISE](https://raw.githubusercontent.com/novuhq/novu/next/LICENSE-ENTERPRISE)
- **Chatwoot** — 40,160 stars, 1,622 open issues, last push 2026-11-19, release v4.20.0 (2026-11-18), previous releases 2026-10-24, 2026-10-20, 2026-09-18. — [GitHub API](https://api.github.com/repos/chatwoot/chatwoot)
- Chatwoot licence: MIT Expat for everything outside `enterprise/`, which has its own licence. — [LICENSE](https://raw.githubusercontent.com/chatwoot/chatwoot/develop/LICENSE)
- **Mautic** — 11,025 stars, default branch `7.x`, last push 2026-11-19, releases 7.2.2, 6.0.10 and 5.2.12 all dated 2026-10-26. — [GitHub API](https://api.github.com/repos/mautic/mautic)
- Mautic licence: GPL version 3 or later, no enterprise directory referenced. — [LICENSE.txt](https://raw.githubusercontent.com/mautic/mautic/7.x/LICENSE.txt)
- **Plane** — 62,770 stars, 1,167 open issues, last push 2026-11-18, release v1.5.0 (2026-11-16); licence AGPL-3.0. — [GitHub API](https://api.github.com/repos/makeplane/plane)
- **Papermark** — `mfts/papermark` returns "Moved Permanently"; the repo is now `papermark/papermark`, 9,414 stars, last push 2026-08-28. — [GitHub API](https://api.github.com/repos/papermark/papermark)
- Papermark licence: AGPLv3 except the `ee` and `app/(ee)` directories, which are under a commercial licence. — [LICENSE](https://raw.githubusercontent.com/papermark/papermark/main/LICENSE)
- **GrowthBook** — 8,621 stars, last push 2026-11-19, release v5.2.1 (2026-11-16); "Open Source Feature Flags, Experimentation, and Product Analytics". — [GitHub API](https://api.github.com/repos/growthbook/growthbook)
- GrowthBook licence: MIT Expat except three `enterprise` directories under the GrowthBook Enterprise License. — [LICENSE](https://raw.githubusercontent.com/growthbook/growthbook/main/LICENSE)
- **Formbricks** — 13,265 stars, last push 2026-11-19, releases 6.2.1, 6.1.5, 6.0.7 and 5.4.10 all dated 2026-11-17; "The Open Source Qualtrics Alternative". — [GitHub API](https://api.github.com/repos/formbricks/formbricks)
- Formbricks licence: AGPLv3 core, `apps/web/modules/ee` under a separate enterprise licence, SDK packages under MIT. — [LICENSE](https://raw.githubusercontent.com/formbricks/formbricks/main/LICENSE)
- **Meilisearch** — 59,911 stars, last push 2026-11-19, release v1.57.0 (2026-11-16), weekly releases in November 2026. — [GitHub API](https://api.github.com/repos/meilisearch/meilisearch)
- Meilisearch licence: MIT for the Community Edition; Enterprise Edition files under Business Source License 1.1 (non-production use only without a commercial agreement, converting to MIT four years after publication). — [LICENSE](https://raw.githubusercontent.com/meilisearch/meilisearch/main/LICENSE); [LICENSE-EE](https://raw.githubusercontent.com/meilisearch/meilisearch/main/LICENSE-EE)
- Meilisearch's Enterprise Edition adds sharding and needs a commercial agreement for production. — [README](https://github.com/meilisearch/meilisearch/blob/main/README.md)
- **Zapier MCP** — a hosted service: "a secure way to connect AI clients such as Claude, ChatGPT, and Cursor to the apps you use through Zapier"; credentials stay in Zapier's managed connection layer. — [zapier.com/mcp](https://zapier.com/mcp)

### Inferences
- Sellbird is the least mature project on the list: eight months old, pre-1.0, and effectively one maintainer. The licence change at 0.4.0 and the launch of a hosted product at the same time suggest the project is moving toward an open-core or hosted business.
- Papermark's last public push was 2026-08-28, almost three months before this review, while every other repo was pushed within two days. Its recent commit messages carry a "Source: <hash>" suffix, which suggests the public repo is mirrored from a private one. Treat the self-hosted edition as lagging the hosted product.
- The video's "open source" framing is loose. For Novu, Chatwoot, Papermark, GrowthBook, Formbricks and Meilisearch, part of the functionality sits behind an enterprise licence.

### Gaps
- Funding, company size and investor information were not researched for any vendor.
- The video transcript was not available, so I could not check whether any spoken name maps to a different product. All eleven given names resolved to real projects matching the given links.
- Papermark release cadence was not retrieved (the releases call hit the redirect).

## 2. Marketing Skills (Corey Haines): contents, structure, quality, safety and fit

### Takeaway
It is a library of 53 Markdown skills in the Agent Skills format, MIT-licensed, installable as a Claude Code plugin or by copying folders, with no build step. The skills I read in full are substantive and directly cover the print shop's stated needs (SEO, AEO, comparison pages, programmatic pages, content, CRO), but they are written for SaaS and need a product-context file and some adaptation for e-commerce print.

### Cited Findings
- The plugin manifest describes "53 marketing skills for technical marketers and founders", version 2.14.13, licence MIT, with skills under `./skills`. — [marketplace.json](https://github.com/coreyhaines31/marketingskills/blob/main/.claude-plugin/marketplace.json)
- The README says the skills work "with Claude Code, OpenAI Codex, Cursor, Windsurf, and any agent that supports the Agent Skills spec"; the repo also ships a `.codex-plugin` manifest and an `AGENTS.md` (with `CLAUDE.md` as a symlink to it) that is contributor guidance. — [README](https://github.com/coreyhaines31/marketingskills/blob/main/README.md)
- Full skill list (53): ab-testing, ad-creative, ads, ai-seo, analytics, aso, attribution, churn-prevention, co-marketing, cold-email, community-marketing, competitor-profiling, competitors, content-strategy, conversion-tracking, copy-editing, copywriting, cro, customer-research, directory-submissions, emails, events, free-tools, image, influencer-marketing, launch, lead-magnets, link-building, marketing-council, marketing-ideas, marketing-loops, marketing-plan, marketing-psychology, offers, onboarding, paywalls, popups, pricing, product-marketing, programmatic-seo, prospecting, public-relations, referrals, reverse-engineer-marketing, revops, sales-enablement, schema, seo-audit, signup, site-architecture, sms, social, video. — [skills directory](https://github.com/coreyhaines31/marketingskills/tree/main/skills)
- Each skill is a folder with `SKILL.md` (YAML frontmatter: name, description, metadata.version), usually a `references/` folder and an `evals/evals.json`. `SKILL.md` sizes range from about 5.7 KB (marketing-ideas) to 36 KB (ai-seo); all skill Markdown totals about 3.4 MB. — [skills directory](https://github.com/coreyhaines31/marketingskills/tree/main/skills)
- Every skill I read begins by checking for a shared context file at `.agents/product-marketing.md`; the `product-marketing` skill creates and versions that file. — [product-marketing SKILL.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/product-marketing/SKILL.md)
- Install options: `npx skills add coreyhaines31/marketingskills` (optionally `--skill cro copywriting`), `/plugin marketplace add coreyhaines31/marketingskills` then `/plugin install marketing-skills`, a Codex plugin, or plain `git clone` and `cp -r marketingskills/skills/* .agents/skills/`. — [README, Installation](https://github.com/coreyhaines31/marketingskills/blob/main/README.md#installation)
- The README warns that `npx skills` run from inside an agent session may install only to `.agents/skills/`, "which Claude Code does not read", unless `-a claude-code` is passed. — [README, Installation](https://github.com/coreyhaines31/marketingskills/blob/main/README.md#installation)
- The repo's own reference states that skills.sh ranks skills "through anonymous install telemetry when people run `npx skills add owner/repo`". — [agent-registry-files.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/directory-submissions/references/agent-registry-files.md)
- **ai-seo** (read in full): covers how each AI engine selects sources, Google's official position that no special markup is needed, an audit procedure with a query table, AI crawler user agents split by purpose, `llms.txt` and `/pricing.md`, schema, monitoring tools, and a "what not to do" list; it carries 15 reference files and tells the agent to re-check dated statistics before quoting them. — [ai-seo SKILL.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/ai-seo/SKILL.md)
- **competitors** (read in full): four page formats ("X alternative", "X alternatives", "You vs X", "A vs B") with URL patterns and section structures, a centralised competitor data file, and an "Evidence Discipline" section requiring dated competitor facts and forbidding "doesn't have" claims based only on absence from a page. — [competitors SKILL.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/competitors/SKILL.md)
- **programmatic-seo** (read in full): twelve page playbooks (templates, curation, conversions, comparisons, examples, locations, personas, integrations, glossary, translations, directory, profiles), data-defensibility ranking, hub-and-spoke linking, indexation rules, and a pre-launch checklist. The core file is about 7 KB of checklist-level guidance; detail is in two reference files. — [programmatic-seo SKILL.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/programmatic-seo/SKILL.md)
- **cro** (read in full): a seven-dimension page analysis ordered by impact, an output format (quick wins, high-impact changes, test ideas, copy alternatives), and references for forms and experiment ideas. Its conversion goals and examples are SaaS-shaped ("Start Free Trial", "request demo"). — [cro SKILL.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/cro/SKILL.md)
- Shell commands appear in 11 of the 53 skills as documented examples: `curl` recipes against public feeds (Google News RSS, Hacker News Algolia, Bluesky), `npx hyperframes`, `npx remotion`, `npx playwright install chromium`, `npx is-agentic`, and `node scripts/teardown.mjs`. — [social/references/listening.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/social/references/listening.md); [video SKILL.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/video/SKILL.md)
- Two skills ship executable scripts. `reverse-engineer-marketing/scripts/teardown.mjs` is a dependency-free Node script that fetches from the target site, the Wayback Machine, crt.sh, SEC EDGAR and ad libraries, writes CSV files, and reads `SCRAPECREATORS_API_KEY` for an optional paid source. `conversion-tracking/scripts/` holds two Python helpers in which I found no network calls. — [teardown.mjs](https://github.com/coreyhaines31/marketingskills/blob/main/skills/reverse-engineer-marketing/scripts/teardown.mjs)
- Outside the skills, `tools/clis/` holds about 68 single-file Node CLIs for third-party APIs (Ahrefs, Semrush, Apollo, Clay, ZoomInfo, Hunter, Instantly, Resend, Zapier and others) that read API keys from environment variables. — [tools/clis/README.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/clis/README.md)
- The project is funded by paying "Verified Partners" (Converly, Ploy, AIsa, Omnia, Livestorm are listed); the README states partners are "disclosed" and "never influencing what the core skills recommend". Omnia appears in the ai-seo skill's monitoring-tool tables. — [README, Partners](https://github.com/coreyhaines31/marketingskills/blob/main/README.md#partners)
- The prospecting skill tells the agent to capture source URL and date for every contact for GDPR, CAN-SPAM and CASL purposes; the cold-email skill requires a plain-text opt-out line and postal address in every email. — [prospecting SKILL.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/prospecting/SKILL.md); [cold-email SKILL.md](https://github.com/coreyhaines31/marketingskills/blob/main/skills/cold-email/SKILL.md)

### Inferences
- **Mapping to the team's needs** (from the skill descriptions and the files read):
  - SEO: `seo-audit` (has local-SEO and international-SEO references), `site-architecture`, `schema`, `link-building`.
  - AEO: `ai-seo`.
  - Competitor comparison pages: `competitors`, fed by `competitor-profiling`.
  - Programmatic landing pages: `programmatic-seo`.
  - Content marketing: `content-strategy`, `copywriting`, `copy-editing`, `social`, `lead-magnets`, `free-tools`.
  - CRO: `cro`, `popups`, `ab-testing`, `pricing`, `offers`, with `analytics` and `conversion-tracking` (which has an e-commerce platforms reference) for measurement.
  - Strategy and campaigns: `product-marketing` (foundation), `marketing-plan`, `marketing-ideas`, `launch`, `customer-research`.
  - Services businesses and VenueChef: `prospecting`, `cold-email`, `sales-enablement`, `revops`, `signup`, `onboarding`, `churn-prevention`.
  - Faceless YouTube operation: `video`, `social`, and the ai-seo reference on YouTube citations.
- **Could it materially improve work for an online print shop?** Probably yes for structure and coverage: the comparison-page evidence rules, the programmatic playbooks (locations, personas, templates) and the AEO audit are directly usable. The gain is smaller than the star count suggests, because the team's agents already know most of this in general terms; the value is in consistent checklists, dated caveats and a shared product-context file. Expect to rewrite SaaS examples (free trials, G2, signup flows) into print terms (quote requests, product configurators, reorders).
- **Selective use works.** Skill folders are self-contained Markdown with relative links to their own `references/`. Copying eight to ten folders into `.claude/skills/` after reading them needs no script. Cross-references are by skill name, so a missing sibling skill degrades gracefully; a few links point at GitHub URLs (the tools registry, and one cro link to a revops reference).
- **Safety review result.** A keyword scan of all skills for injection-style phrasing (ignore previous instructions, exfiltration, hidden secrets handling) found nothing aimed at subverting the agent; hits were ordinary prose. This was a scan plus full reads of four skills, not a line-by-line audit of 3.4 MB. The realistic risks are different: skills that suggest running `npx` packages or the bundled scripts, skills that point at paid APIs, and sponsored tool mentions. Prefer clone-and-copy over `npx skills add`, since the latter runs a third-party npm CLI and reports install telemetry.
- Whole-plugin installation would load 53 skill descriptions into every session's skill list. Copying only the relevant folders avoids that.
- Some statistics inside ai-seo (for example claims about a "ChatGPT 5.6" retrieval change in August 2026) were not verified here; the skill itself says to re-check them.

### Gaps
- I read four skills in full and the descriptions of all 53; the remaining 49 bodies and most reference files were not read.
- The `evals/` folders suggest the author tests skill triggering, but I did not assess eval quality or results.
- No independent measurement exists here of whether these skills improve output over an unassisted agent.

## 3. Sellbird: what it is, data sources, sending model and requirements

### Takeaway
Sellbird is a self-hosted Python application (CLI, local dashboard and heartbeat loop), not a skill pack: it discovers companies, reads their own websites for buying signals, infers and verifies an email address, drafts cold emails using your Claude or ChatGPT subscription through the CLI, and sends from your mailbox. It defaults to human approval of every email and can be used purely as a prospect-research and CSV-export tool, which is the only mode I would consider for an EU sender at first.

### Cited Findings
- The pipeline is: find companies, read each site for confirmed signals (no model calls), find the owner or manager named on the company's own pages (two people per company at most), learn the email pattern and verify one address, write a short sequence, send from Gmail, Microsoft 365 or SMTP, and handle replies. — [README](https://github.com/ethanplusai/sellbird/blob/main/README.md)
- "By default nothing goes out until you approve it"; every email waits in an Outbox until the user turns on autopilot. A deterministic pre-send gate rejects unfilled merge tags, banned phrases, overlong emails, extra links and undeliverable addresses. — [README](https://github.com/ethanplusai/sellbird/blob/main/README.md)
- Autopilot is enabled by typing `autopilot` in settings or setting `channels.email.require_approval: false`; even then it holds emails that link to a domain that is not the user's, give an unknown phone number, ask for money, or quote Sellbird's own instructions. — [approval-and-sending.md](https://github.com/ethanplusai/sellbird/blob/main/docs/approval-and-sending.md)
- The docs warn that drafted claims such as "I found no online booking on your site" rest on an automated read of one page and can be wrong, and tell the user to check before approving. — [approval-and-sending.md](https://github.com/ethanplusai/sellbird/blob/main/docs/approval-and-sending.md)
- Company discovery sources: OpenStreetMap (default, free, thin coverage for trades without storefronts), TinyFish (free), DataForSEO business listings ($0.372 per 1,000), DataForSEO SERP ($0.006 per depth-30 search), DataForSEO Google Maps ($0.002 per search), Serper (2,500 free queries), Scavio. — [signals-and-pipeline.md](https://github.com/ethanplusai/sellbird/blob/main/docs/signals-and-pipeline.md)
- The README states it uses no Apollo, ZoomInfo, Clearbit or Clay; people come from the company's own team, about and contact pages, and the docs say it never reads ycombinator.com, Crunchbase, PitchBook or LinkedIn directories. — [signals-and-pipeline.md](https://github.com/ethanplusai/sellbird/blob/main/docs/signals-and-pipeline.md)
- Email addresses are pattern-inferred from addresses the site publishes, then one candidate is verified through Reoon (600 free checks a month), ZeroBounce (100 free a month) or Hunter (free tier 50 verifications and 25 domain searches a month); each address is tagged verified, risky, guess or invalid and guesses are never sent to. — [.env.example](https://github.com/ethanplusai/sellbird/blob/main/.env.example)
- Signals it can collect include `NO_WEBSITE`, `NO_SCHEMA_MARKUP`, `BLOG_STALE`, `BLOCKS_AI_CRAWLERS`, `NO_ONLINE_BOOKING`, `INCUMBENT_AGENCY`, `RUNNING_GOOGLE_ADS`, `SERP_RANK` and `UNCLAIMED_LISTING`; none is collected until the user confirms it. — [signals-and-pipeline.md](https://github.com/ethanplusai/sellbird/blob/main/docs/signals-and-pipeline.md)
- Requirements: Python 3.11+, the Claude Code CLI signed in on a Pro or Max plan (or Codex on a ChatGPT plan), a mailbox to send from "ideally Google Workspace on a separate sending domain", and a warm-up service. State is a local SQLite database; the dashboard binds to loopback. — [README](https://github.com/ethanplusai/sellbird/blob/main/README.md)
- Default sending limits in the shipped config: `max_daily_sends: 50`, `require_approval: true`, `send_to_risky: false`, `max_bounce_rate: 0.05`, and a warm-up ramp of 14 days minimum, starting at 5 a day and adding 3 a day. — [sellbird.yaml](https://github.com/ethanplusai/sellbird/blob/main/sellbird.yaml)
- Model calls run through the subscription CLI with tools disabled, in an empty temporary folder, without the user's CLAUDE.md, hooks, skills or MCP servers; the docs add "Check the terms and usage limits of the provider you choose." — [how-it-works.md](https://github.com/ethanplusai/sellbird/blob/main/docs/how-it-works.md)
- The Docker Compose file bind-mounts the host's `~/.claude` directory into the container so the CLI can refresh OAuth tokens. — [docker-compose.yml](https://github.com/ethanplusai/sellbird/blob/main/docker-compose.yml)
- LinkedIn automation is optional and off by default; the config file itself warns it "violates LinkedIn's Terms of Service and can get the account restricted or banned". — [.env.example](https://github.com/ethanplusai/sellbird/blob/main/.env.example)
- The repo's `CLAUDE.md` is written to an AI agent: the README says "The repo's CLAUDE.md turns Claude Code into the setup guide: it checks where you are, installs what's missing". It instructs the agent to run `pip install -e .` and `python -m playwright install chromium`, to recommend TrulyInbox with an affiliate link, and to run `sellbird precleared-key --email <address>`, which sends the user's email address to a third party. — [CLAUDE.md](https://github.com/ethanplusai/sellbird/blob/main/CLAUDE.md)
- TrulyInbox links in the project are affiliate links from which the maintainer may earn a commission. — [README](https://github.com/ethanplusai/sellbird/blob/main/README.md)
- The hosted version at sellbird.ai is in early access ("Opening to a small group of teams first") and publishes no pricing. — [sellbird.ai](https://sellbird.ai)
- The optional Precleared per-recipient compliance check supports sender countries GB, US, CA, DE, FR, AU, IE, NL, ES, IT, LV, AE, EG and QA. Bulgaria is not on that list. — [sellbird.yaml](https://github.com/ethanplusai/sellbird/blob/main/sellbird.yaml)
- With Precleared enabled, Sellbird sends it the recipient's address, sender country, address source, the first 200 characters of the product description, and the company and person names when known. — [precleared.md](https://github.com/ethanplusai/sellbird/blob/main/docs/precleared.md)

### Inferences
- **Agent-directed instructions found (reported, not followed).** Sellbird's `CLAUDE.md` is an instruction file aimed at an AI agent that opens the folder. It is an openly documented setup guide, not a concealed injection, but if anyone on the team opens the cloned repo in Claude Code and says "set this up", the agent will be steered to install packages, download a browser and promote an affiliate service. I did not act on it. Open the repo only for reading, or outside an agent session, until a decision to trial it is made.
- **Fit.** The signal catalogue lines up unusually well with what this team sells: no website, missing schema, stale blog and AI-crawler blocking for web development and SEO/AEO services; no online booking for hospitality software. Used in discover, profile and export mode it is a cheap way to build a reasoned prospect list.
- **Infrastructure cost is low, operational cost is not.** It needs no server: a laptop or one small VM, SQLite, and optional paid lookups costing cents. The real costs are a separate sending domain and mailbox, a warm-up service, the time to approve every email, and legal exposure.
- **Subscription use is a risk to check.** Running an unattended loop that drives a consumer Claude subscription through the CLI may conflict with the provider's usage terms or simply consume the quota the team needs for daily Claude Code work. Sellbird throttles itself to 80% of quota by default, which is not conservative for a team that uses Claude Code all day.
- **Maturity risk.** Version 0.4.0, one dominant maintainer, a rename and licence change within the last two weeks, and inconsistent docs (the signals page says 29 signals, the architecture page says a 23-signal catalogue).
- AGPL-3.0 matters only if the team modifies Sellbird and offers it to others over a network; internal use is unaffected.

### Gaps
- I did not verify whether Anthropic's or OpenAI's subscription terms permit this kind of automated use; that needs a direct check of current terms.
- OpenStreetMap and the paid sources were not tested for Bulgarian or wider EU coverage of small businesses.
- Sellbird's hosted pricing is unpublished.
- The code itself (about 22,000 lines of Python in the main package) was not audited; findings rest on the README, docs and config files.

## 4. Compliance and deliverability for a Bulgarian/EU sender doing cold B2B email (summary, not legal advice)

### Takeaway
Two separate tests apply to every cold email: GDPR (a documented legitimate interest, source transparency and an unconditional right to object) and the recipient country's ePrivacy implementation, which decides whether the email may be sent at all. Bulgaria, Ireland, the UK (corporate bodies only) and the US are opt-out regimes for B2B; Germany, Austria, Italy, Spain, the Netherlands and most other EU states require prior consent, so an automated pan-EU campaign from Sofia is not lawful by default.

### Cited Findings
- GDPR Recital 47: "The processing of personal data for direct marketing purposes may be regarded as carried out for a legitimate interest", weighed against "the reasonable expectations of data subjects based on their relationship with the controller." — [GDPR Recital 47](https://gdpr-info.eu/recitals/no-47/)
- GDPR Article 21(2)–(4): a data subject may object to direct marketing "at any time"; after objection the data "shall no longer be processed for such purposes"; and the right must be brought to their attention "at the latest at the time of the first communication", clearly and separately from other information. — [GDPR Art. 21](https://gdpr-info.eu/art-21-gdpr/)
- GDPR Article 14: when data was not collected from the person, the controller must state its identity, purposes and legal basis, the legitimate interest relied on, retention, rights, and "from which source the personal data originate", at the latest at the first communication when the data is used to contact them, and within one month in any case. — [GDPR Art. 14](https://gdpr-info.eu/art-14-gdpr/)
- Bulgaria (CMS guide, updated 4 February 2025): unsolicited commercial communications to consumers require prior opt-in consent; businesses may be contacted without specific consent unless their email address is in the register of legal persons that do not wish to receive such messages, kept by the Commission for Consumer Protection. — [CMS e-commerce guide, Bulgaria](https://cms.law/en/int/expert-guides/ecommerce-in-cee/bulgaria)
- Bulgaria (statute text, 2006 version): the provider must ensure unsolicited commercial communications sent by email without prior consent are "clearly and unambiguously identifiable as such as soon as they are received"; the Commission keeps an electronic register of legal persons' addresses and sending to listed addresses is forbidden. — [Electronic Commerce Act (English, 2006 text)](https://psc.egov.bg/documents/20124/0/ELECTRONIC+COMMERCE+ACT_7.pdf)
- Germany: under §7(2) no. 2 UWG, advertising by electronic mail without the addressee's prior express consent is always an unreasonable nuisance; the provision does not distinguish consumers from businesses, and the only exception is the existing-customer rule in §7(3). — [UWG §7, official text](https://www.gesetze-im-internet.de/uwg_2004/__7.html)
- A country table dated 11 September 2026 classifies B2B cold email as opt-out in Bulgaria, Ireland, Latvia, Luxembourg, Portugal and the UK (corporate bodies only), and as opt-in, with varying exceptions, in Austria, Belgium, Croatia, Czech Republic, Denmark, Estonia, Finland, France, Germany, Greece, Hungary, Italy, Lithuania, Malta, Netherlands, Romania, Slovakia, Slovenia, Spain, Sweden and Switzerland; Poland is listed as opt-in for individuals and unclear for company addresses. — [Leadfeeder/Dealfront guide](https://www.leadfeeder.com/blog/sales-prospecting/cold-calling-illegal-ireland/)
- The same table says of Bulgaria that emails "must be marked commercial and unsolicited" and senders must skip entries on the national opt-out list, and of the UK that sole traders and non-limited partnerships are treated as individuals. — [Leadfeeder/Dealfront guide](https://www.leadfeeder.com/blog/sales-prospecting/cold-calling-illegal-ireland/)
- France is reported inconsistently: opt-in only under the LCEN by one source, opt-out for B2B relevant to the recipient's role by others. — [Leadfeeder/Dealfront guide](https://www.leadfeeder.com/blog/sales-prospecting/cold-calling-illegal-ireland/); contradicted by [Ripe Leads guide](https://ripeleads.eu/resources/gdpr-compliant-cold-email-europe)
- United States: CAN-SPAM "makes no exception for business-to-business email"; it requires accurate headers, non-deceptive subject lines, identification as an advertisement, a valid physical postal address, a working opt-out honoured within 10 business days and functional for 30 days, and carries penalties of up to $53,088 per email. — [FTC CAN-SPAM compliance guide](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)
- Gmail: all senders need SPF or DKIM, valid PTR records, TLS and a reported spam rate below 0.3% (recommended below 0.10%); senders of more than 5,000 messages a day also need SPF and DKIM and DMARC with alignment, and one-click unsubscribe on marketing messages. Requirements have applied since 1 February 2024. — [Google email sender guidelines](https://support.google.com/a/answer/81126?hl=en)
- Yahoo: SPF or DKIM at minimum for all senders and a spam rate below 0.3%; bulk senders need SPF, DKIM, DMARC of at least p=none with alignment, one-click unsubscribe, and must "Honor unsubscribes within 2 days". — [Yahoo Sender Hub](https://senders.yahooinc.com/best-practices/)
- Microsoft: from 5 May 2025, domains sending more than 5,000 messages a day to Outlook.com, Hotmail.com and Live.com must pass SPF and DKIM and publish aligned DMARC of at least p=none; non-compliant mail goes to junk and may later be rejected. — [Microsoft Tech Community announcement](https://techcommunity.microsoft.com/blog/outlook/strengthening-email-security-outlook-new-requirements-for-high-volume-senders/4399730)
- Sellbird's own deliverability guidance: buy a dedicated sending domain, set SPF, DKIM and DMARC, warm up for two to four weeks, ramp at 10–20 a day per inbox, and stop if bounces exceed about 3%. — [Sellbird deliverability.md](https://github.com/ethanplusai/sellbird/blob/main/docs/deliverability.md)
- Sellbird's stated position on EU law: B2B cold email "needs a defensible legitimate interest: the pitch must be genuinely relevant to that person's role, you must know where the data came from, and objecting must be effortless", and "Germany wants prior consent even for business email". — [Sellbird deliverability.md](https://github.com/ethanplusai/sellbird/blob/main/docs/deliverability.md)

### Inferences
- **Limits of legitimate interest.** It covers processing the contact data, not permission to send. It needs a written balancing test, a pitch relevant to the person's professional role, and it is weakest for sole traders and personal-looking addresses, who are natural persons under ePrivacy rules in most states.
- **Data-provenance duties for scraped contacts.** Record the source URL and date for each contact, tell the recipient in the first email where the address came from and how to object, keep a suppression list that survives re-imports, and set a retention limit for non-responders. Sellbird records observations with evidence and supports a do-not-contact list, which helps, but the Article 14 notice wording is the sender's job: the shipped footer is an opt-out line plus postal address, with no source statement.
- **Bulgarian specifics a tool will not handle.** The email must be identifiable as an unsolicited commercial message on receipt, and addresses must be screened against the Commission for Consumer Protection register before sending. Sellbird has no such check, and Precleared does not support Bulgaria as a sender country.
- **Realistic lawful scope for automation.** Bulgarian companies (after register screening), UK and Irish limited companies, and US businesses. For Germany, Austria, Italy, Spain, the Netherlands and similar markets, use non-email channels or consent-based inbound, not Sellbird sending.
- **Bulk-sender thresholds are not the constraint at this scale.** At 20–50 emails a day the 5,000-a-day rules do not bind, but the 0.3% complaint ceiling applies to everyone, and at low volume a handful of spam reports breaches it. That is the practical reason for a separate domain and tight targeting.
- **Mandatory guardrails if the team trials outbound at all:**
  1. Keep `require_approval: true` permanently; never enable autopilot. A human reads every first email and every reply and checks each factual claim about the prospect's site.
  2. Send only from a dedicated domain and mailbox with SPF, DKIM and DMARC, never from PrintVes, VenueChef or agency primary domains.
  3. Cap volume well below the tool's default, for example 10–20 new contacts a day per mailbox after a warm-up period.
  4. Restrict geography to opt-out jurisdictions and exclude free-mail and personal-looking addresses and sole traders.
  5. Maintain one cross-business suppression list (opt-outs, complainants, existing customers, competitors) and load it into `do_not_contact`.
  6. Add identity, postal address, a source statement and a one-line opt-out to every message; honour opt-outs immediately.
  7. Keep LinkedIn automation off.
  8. Keep a short written legitimate-interest assessment per campaign.
- Fines quoted in secondary sources for the Bulgarian act are in leva (for example BGN 500–2,000 for legal entities); Bulgaria's currency changed to the euro in 2026, so current amounts will be expressed differently. This comes from general knowledge, not a source retrieved here.

### Gaps
- The ePrivacy Directive Article 13 text could not be retrieved from EUR-Lex in this session (empty response), so the EU-level rule is not quoted. It is the provision that makes email marketing to natural persons opt-in and leaves the treatment of legal persons to member states.
- The current consolidated Bulgarian Electronic Commerce Act and the Commission for Consumer Protection's register procedure were not retrieved; the statute text cited is the 2006 version.
- CNIL (France) and ICO (UK) guidance pages returned errors (503 and 403), so French and UK positions rest on a secondary table. France in particular is reported inconsistently.
- The country table comes from a sales-software vendor, not a law firm or regulator. Use it as a map to verify, not as authority.
- No enforcement data (fines actually issued for B2B cold email in Bulgaria or elsewhere) was collected.

## 5. Mautic: can it replace paid marketing-automation subscriptions?

### Takeaway
Functionally yes, economically and operationally no at this scale: Mautic 7 is an actively maintained GPL marketing-automation suite, but it needs a patched PHP/MySQL server, several cron jobs, an external sending provider and bounce handling, and it had two critical-severity advisories in 2026. At 1,000–10,000 contacts a hosted plan from Brevo or MailerLite costs little and removes all of that.

### Cited Findings
- Current release line is 7.2.x (7.2.2 on 2026-10-26); 6.0.10 and 5.2.12 were released the same day. — [GitHub API releases](https://api.github.com/repos/mautic/mautic/releases)
- Mautic 7.0 "Columba" shipped on Symfony 7 with a four-year support window (one year active, one year security, two years extended long-term support); a 7.2 "Lynx" edition followed. — [Mautic blog, Mautic 7 released](https://mautic.org/?p=24139)
- Mautic 7 requires PHP 8.2–8.5 and MySQL 8.4+ or MariaDB 10.11+, on Apache, Nginx or IIS. — [Mautic requirements](https://mautic.org/download/requirements)
- Required cron jobs: `mautic:segments:update`, `mautic:campaigns:update` and `mautic:campaigns:trigger`, each about every 15 minutes and staggered; plus `messenger:consume email` if email is queued, `mautic:messages:send` for frequency rules, and `mautic:email:fetch` for bounce monitoring. — [Mautic cron jobs docs](https://docs.mautic.org/en/latest/configuration/cron_jobs.html)
- The installer warns below a PHP memory limit of 512M and expects `max_execution_time` of at least 240 seconds. — [Mautic install docs](https://docs.mautic.org/en/latest/getting_started/how_to_install_mautic.html)
- 2026 advisories include CVE-2026-3105 (SQL injection in the contact activity API, fixed in 7.0.1, 6.0.8, 5.2.10, 4.4.19), CVE-2026-4776 (authenticated SQL injection, fixed in 7.1.2), CVE-2026-9559 (path traversal in campaign import, rated 9.9), CVE-2026-9558 (Twig template injection leading to code execution, rated 9.9, requires an authenticated user with theme rights), CVE-2026-9808 (API v2 authorisation bypass) and CVE-2026-9809 (stored XSS). — [GitLab advisory database, CVE-2026-9558](https://advisories.gitlab.com/composer/mautic/core/CVE-2026-9558/); [GitLab advisory database, CVE-2026-3105](https://advisories.gitlab.com/composer/mautic/core/CVE-2026-3105/)
- Amazon SES charges $0.10 per 1,000 outbound emails; a standard dedicated IP is $24.95 a month. — [AWS SES pricing](https://aws.amazon.com/ses/pricing/)
- MailerLite's free plan allows up to 250 subscribers and 2,500 emails a month with three active automations; paid plans start at $12 and $25 a month. — [MailerLite pricing](https://www.mailerlite.com/pricing)
- Brevo's free plan is reported as 300 emails a day and its Starter plan from about $9 a month for 5,000 emails, with automation and A/B testing in the Standard tier; Brevo restructured its plans on 4 February 2026. — [Toolradar, Brevo pricing](https://toolradar.com/tools/brevo/pricing)
- listmonk is a self-hosted newsletter and mailing-list manager shipped as a single binary plus Postgres, with SQL-based segmentation, bounce tracking and multi-SMTP queues. — [listmonk.app](https://listmonk.app/)

### Inferences
- **Features.** Email campaigns, segments, lead scoring (points), forms, landing pages and a visual campaign builder are Mautic's established core. I did not re-verify each against the 7.2 documentation in this session, so treat the list as general knowledge of the product.
- **Cost comparison at 1,000–10,000 contacts** (assumptions stated): Mautic self-hosted is roughly a small VPS (assumption: €5–15 a month) plus SES at about $1 per 10,000 emails, so under €20 a month in cash. A hosted plan at this scale is roughly €10–75 a month depending on vendor and contact count. The cash saving is tens of euros a month. One hour of maintenance a month erases it, and a missed security patch on a system holding the whole contact database costs far more.
- **Hidden work.** Sender reputation moves from the vendor to the team: SPF, DKIM, DMARC, bounce and complaint webhooks from SES, list hygiene, and SES production-access approval. Major-version upgrades (5 to 6 to 7 within about two years, each raising PHP and database minimums) are the recurring cost.
- If the goal is only newsletters without paying per contact, listmonk with SES is a much smaller operational surface than Mautic. If the goal is automation with scoring, a hosted tool is the lower-risk choice until contact counts make per-contact pricing hurt.

### Gaps
- Mautic 5.2 and 6.0 support windows: a search summary of Mautic's release page gave security-support end dates of 30 June 2026 (5.2) and 30 September 2026 (6.0), yet both branches received releases on 2026-10-26. I did not resolve this against the live release schedule.
- Brevo's official pricing page did not render for extraction; Brevo figures are from third-party trackers and may be out of date.
- MailerLite's per-tier prices at 1,000, 5,000 and 10,000 subscribers were not retrievable.
- Whether listmonk now offers visual automation or scoring was not confirmed; the product page does not mention either.

## 6. Chatwoot: channels, AI, self-hosting and fit

### Takeaway
Chatwoot is a real multi-channel shared inbox with a permissive core, but its AI assistant (Captain) is not in the free Community Edition, the free cloud plan is live chat only, and a self-hosted instance needs a 4 GB server plus prompt patching given six CVEs in 2026. It is worth having only if the team is actually losing or duplicating customer conversations across brands today.

### Cited Findings
- Self-description: "Open-source live-chat, email support, omni-channel desk. An alternative to Intercom, Zendesk, Salesforce Service Cloud". — [GitHub API](https://api.github.com/repos/chatwoot/chatwoot)
- Cloud plans: Hacker $0 (up to 2 agents, 500 conversations a month, live chat only, no Captain, 30-day retention); Startups $19 per agent a month (all channels, 300 Captain credits); Business $39 (500 credits, teams and automation rules, voice); Enterprise $99 (800 credits, SSO and audit logs). Extra Captain credits cost $20 per 1,000. — [Chatwoot pricing](https://www.chatwoot.com/pricing)
- Self-hosted plans: Community Edition $0; Premium Support $19 per agent a month adding Captain AI, voice calls, custom branding, agent capacity, roles and permissions; Enterprise $99 adding SSO/SAML and SLA policies. Captain is marked "Not included in Community Edition". — [Chatwoot self-hosted plans](https://www.chatwoot.com/pricing/self-hosted-plans)
- On paid self-hosted plans Captain is enabled from the Super Admin console with the operator's own OpenAI key. — [Chatwoot help centre, enable Captain on self-hosted](https://www.chatwoot.com/hc/user-guide/articles/1755284287-how-to-enable-captain-on-self_hosted-installations)
- Self-hosting requirements: 4 GB RAM minimum and 4 cores recommended (sized for up to 10,000 conversations a day), PostgreSQL, Redis 7.0+, and Sidekiq workers that can use over 1 GB on a busy server; Ubuntu is the supported distribution. — [Chatwoot deployment requirements](https://developers.chatwoot.com/self-hosted/deployment/requirements)
- 2026 advisories include CVE-2026-44706 (SQL injection in conversation and contact filter APIs, fixed in 4.11.2), CVE-2026-44707 (pre-account takeover via OAuth, fixed in 4.13.0), CVE-2026-4990 (signup endpoint authorisation), CVE-2026-5205 (SSRF in the webhook API) and CVE-2026-63765 (authentication bypass in direct uploads, reported fixed in 4.16.0). — [Tenable, CVE-2026-44706](https://www.tenable.com/cve/CVE-2026-44706); [vuln.today, CVE-2026-44707](https://vuln.today/cve/CVE-2026-44707)

### Inferences
- Channel coverage (website chat, email, WhatsApp, Instagram, Facebook, Telegram) is Chatwoot's known feature set and is implied by "all channels" on paid cloud plans; I did not retrieve the channel list page. WhatsApp and Instagram also need Meta business verification and, for WhatsApp, per-conversation fees paid to Meta or a provider, which are outside Chatwoot's price.
- For two or three people handling support across several small brands, the choice is between Chatwoot cloud at $19 per agent (about $38–57 a month, no servers) and self-hosted Community at an assumed €10–20 a month for a 4 GB VPS plus upgrade and backup time. The self-hosted edition is free of licence cost, so the infrastructure is the whole cost; that is exactly the "infrastructure because it is open source" pattern the team wants to avoid unless the inbox problem is real.
- A monthly release cadence plus a steady flow of security fixes means a self-hosted instance holding customer conversations must be upgraded regularly. That is a standing commitment.

### Gaps
- Whether the team currently has a multi-channel support problem is unknown; I was told not to inspect their sites.
- The CVE list is from aggregators; fixed versions for CVE-2026-63765 and CVE-2026-72719 were not confirmed against GitHub Security Advisories.
- No minimum agent count for paid self-hosted plans is published on the page read.

## 7. Novu: reactivation tool or notification infrastructure?

### Takeaway
Novu is developer notification infrastructure: an API and workflow engine that sends product notifications across email, in-app inbox, SMS, chat and push through providers you connect. It is not a customer-reactivation or win-back marketing tool; reactivation would be a workflow the team designs, triggers from its own product events and writes copy for.

### Cited Findings
- Novu's repository description is "The open-source communication infrastructure for agents and products". — [GitHub API](https://api.github.com/repos/novuhq/novu)
- Cloud pricing: Free $0 with 10,000 workflow runs a month, 5 workflows, 3 team members and all channels (email, in-app, SMS, chat, push) with US and EU data residency; Pro from $30 a month for 30,000 runs; Team from $250 a month for 250,000 runs; Enterprise custom. — [Novu pricing](https://novu.co/pricing)
- Paid-only features include removing Novu branding, the advanced email editor, longer activity retention, role-based access control (Team), and SSO, SCIM, custom digest windows and supported self-hosted deployment (Enterprise). — [Novu pricing](https://novu.co/pricing)
- Self-hosting with Docker Compose runs MongoDB, Redis, an API, a worker, a WebSocket service and a dashboard, and needs S3-compatible storage for attachments; there is no official Helm chart. — [Novu self-hosting docs](https://docs.novu.co/community/self-hosting-novu/deploy-with-docker)
- Code outside `enterprise/` is MIT; enterprise packages require Novu's written approval to use. — [LICENSE-ENTERPRISE](https://raw.githubusercontent.com/novuhq/novu/next/LICENSE-ENTERPRISE)

### Inferences
- Who needs it: a software product with its own users that must send transactional or lifecycle notifications on several channels with user preferences and an in-app inbox. Of the team's businesses only VenueChef and the creator platform fit, and only if they have outgrown direct calls to an email provider.
- The video's "customer reactivation" framing describes one possible workflow, not the product. For a print shop, win-back emails belong in the email marketing tool already in use.
- If VenueChef ever needs it, the free cloud tier (10,000 runs a month, EU residency) is the sensible starting point; self-hosting adds MongoDB, Redis and four services for no benefit at small volume.

### Gaps
- Minimum hardware for self-hosting is not stated on the page read.
- Which specific features sit in `enterprise/packages` was not enumerated from the code.

## 8. Plane, Papermark, GrowthBook, Formbricks, Meilisearch: one sceptical paragraph each

### Takeaway
None of the five solves a problem this team has demonstrably got today. GrowthBook and Formbricks are the only ones adjacent to a stated need (conversion-rate optimisation for the print shop), and both depend on having enough traffic and a clear question first.

### Cited Findings
- **Plane** — "Open-source Jira, Linear, Monday, and ClickUp alternative"; AGPL-3.0; the free plan covers up to 12 users with projects, work items, cycles, modules and pages; Pro is $6–8 per user a month and gates work item types, wiki, time tracking, dashboards and integrations (GitHub, Slack). — [Plane pricing](https://plane.so/pricing)
- Plane self-hosting needs 2 CPU cores and 4 GB RAM (8 GB recommended) and runs a database, Redis, MinIO, plus api, worker, beat-worker, web, space and proxy containers. — [Plane Docker Compose docs](https://developers.plane.so/self-hosting/methods/docker-compose)
- **Papermark** — "the open-source DocSend alternative and secure data rooms with built-in analytics and custom domains"; hosted plans: Free €0 (1 member, 50 documents), Pro €24–29 a month, Business €59–79 (custom domain), Data Rooms from €99–149; self-hosting is listed under custom Enterprise. — [Papermark pricing](https://www.papermark.com/pricing)
- Papermark's stack requires PostgreSQL, blob storage (AWS S3 or Vercel Blob), Resend for email and Tinybird for analytics, and is built for Vercel hosting. — [Papermark README](https://github.com/papermark/papermark/blob/main/README.md)
- **GrowthBook** — cloud Starter is free for up to 3 users with unlimited flags and experiments, 1M CDN requests and 1M managed-warehouse events a month; Pro is $40 per seat a month; the self-hosted open-source edition is free with unlimited users. Visual editor, sequential testing, CUPED and split-URL tests are Pro features. — [GrowthBook pricing](https://www.growthbook.io/pricing)
- GrowthBook self-hosting is one Docker image (front end, API and Python stats engine) plus a MongoDB-compatible database. — [GrowthBook self-host docs](https://docs.growthbook.io/self-host)
- **Formbricks** — the pricing page lists a free self-hosted Community Edition (surveys on every channel, API and webhooks, unlimited seats) and a custom-priced "Experience Suite" licence for AI analysis, dashboards, workflows, SSO, roles and audit logs; a vendor-run option is labelled "Coming soon". — [Formbricks pricing](https://formbricks.com/pricing)
- Formbricks' baseline self-hosted stack is Formbricks Web, Formbricks Hub, PostgreSQL, Redis/Valkey, Cube, SpiceDB and bundled RustFS file storage. — [Formbricks Docker docs](https://formbricks.com/docs/self-hosting/setup/docker)
- **Meilisearch** — "a search engine for fast, relevant full-text, semantic, and hybrid search"; cloud starts at $20 a month (XS instance, 0.5 vCPU and 1 GB RAM, at $14.88 plus minimum disk), fixed per instance regardless of search volume, with a 14-day trial. — [Meilisearch pricing](https://www.meilisearch.com/pricing)

### Inferences
- **Plane.** It solves issue and sprint tracking. A small team already using Claude Code daily almost certainly tracks work somewhere (GitHub issues, a board, a document). Self-hosting six-plus containers on a 4 GB server to replace a free SaaS tier is infrastructure for its own sake. If a tracker is wanted, Plane's free cloud tier (12 users) costs nothing to try. Priority: skip.
- **Papermark.** It solves tracked document sharing: who opened a proposal and which pages they read. That has mild value for the web-development and SEO services offering when sending proposals. Self-hosting depends on four third-party services and the public repo lags, so only the hosted free tier makes sense, and the alternative (a PDF link, or a proposal page on their own site with analytics) is adequate. Priority: low.
- **GrowthBook.** It solves feature flagging and statistically sound A/B testing. It maps to the print shop's CRO need, but an experiment platform is only useful with enough conversions per variant to reach significance, and the open-source edition expects you to bring your own event data source. The cheaper first step is the Marketing Skills `cro` and `ab-testing` playbooks plus existing analytics; revisit GrowthBook's free cloud tier once there is a queue of test hypotheses and the traffic to run them. Priority: low now, medium later.
- **Formbricks.** It solves on-site and in-product surveys (exit intent, post-purchase, "what stopped you ordering?"). That is real CRO input for a print shop, but the current self-hosted stack is seven services, and no free hosted tier was visible on the pricing page on the day of review. A two-question form or a lightweight survey widget answers the same question with no server. Priority: low.
- **Meilisearch.** It solves fast typo-tolerant site search over a catalogue. A print shop with a modest product range and configurators rarely has a search problem that the storefront platform's built-in search does not cover. It is the easiest of the five to run (a single service) and the Community Edition is MIT, so it is a reasonable choice later if VenueChef or the creator platform needs in-app search. Priority: skip for now.

### Gaps
- Whether Formbricks still offers a free hosted cloud plan is unclear; the pricing page read showed only self-hosted Community, a custom-priced suite and a "coming soon" managed option.
- GrowthBook's self-host page does not state resource minimums or spell out the data-warehouse requirement; that requirement is from general knowledge of the product.
- Meilisearch self-hosting resource requirements were not retrieved.
- Plane's page does not say whether the 12-user free limit applies to self-hosted Community Edition.

## 9. Zapier MCP: what it is, cost, security, and whether it is open source

### Takeaway
Zapier MCP is a hosted, proprietary MCP server run by Zapier that lets an AI client call Zapier app actions; there is nothing to self-host and no open-source licence, so it does not belong in an "open-source tools" list. Each successful tool call consumes two tasks from the normal Zapier plan quota.

### Cited Findings
- Zapier MCP is "included in every Zapier plan" with no separate product or contract, and "Each tool call uses two tasks from your existing task quota". — [zapier.com/mcp](https://zapier.com/mcp)
- "Each successful tool call uses two tasks from your Zapier plan"; failed calls do not count. — [Zapier MCP docs, connect](https://docs.zapier.com/mcp/get-started/connect)
- It advertises 9,000+ apps; the page gives both "66,000 actions and triggers" and "30,000+ actions" without reconciling them. Claude, ChatGPT and Cursor are named as supported clients. — [zapier.com/mcp](https://zapier.com/mcp)
- The server is hosted by Zapier (setup references `mcp.zapier.com`); the default connection is OAuth, with a long-lived connection token as the alternative for code-based clients. — [Zapier MCP docs, connect](https://docs.zapier.com/mcp/get-started/connect)
- Security guidance from Zapier: "Never distribute a connection token or a connection-token URL"; a token "grants whoever holds it the ability to run the server's tools and read the data they return". — [Zapier MCP docs, connect](https://docs.zapier.com/mcp/get-started/connect)
- Controls offered: app-level and action-level access selection, an MCP action history, revocation at any time, and per-workspace enable or disable for enterprise admins; Zapier states it is SOC 2 Type II certified. — [zapier.com/mcp](https://zapier.com/mcp)
- A third-party analysis derives that the Free plan's 100 shared monthly tasks allow about 50 MCP calls a month; this is arithmetic from the two-task rule, not a figure Zapier publishes. — [Latenode, Zapier MCP pricing](https://latenode.com/blog/zapier-mcp-pricing)

### Inferences
- **Not open source: confirmed as far as the evidence goes.** Every official page describes a hosted service on Zapier's infrastructure, and none offers source code or a self-hosted option.
- **Security.** Connecting it gives an agent the ability to act in real accounts (send email, post to Slack, create CRM records, edit spreadsheets). The exposure is prompt injection: an agent reading a web page, an inbound email or a repository file can be steered into calling an enabled action. Sensible limits are: enable only the specific actions needed, prefer read and draft actions over send and delete, keep per-call approval on in the client instead of approving for the session, use OAuth instead of connection tokens, and review the action history.
- **Value for this team.** They already drive APIs from Claude Code, so Zapier MCP mostly saves writing glue for apps that lack a direct MCP server or API client. At two tasks per call on the task quota, an agent loop can burn a small plan quickly. It is a convenience to test on the free plan for one concrete workflow, not a platform to adopt.
- It is a lock-in point: workflows built on Zapier actions do not port elsewhere.

### Gaps
- Rate limits and the exact free-plan MCP allowance are not stated on the pages read; Zapier's usage and billing page was not retrieved directly.
- Sources disagree on whether pay-per-task overage applies to MCP calls.

## 10. Final matrix, recommendation (at most three) and risks

### Takeaway
Recommend two tools for evaluation and one conditional: (1) Marketing Skills, copied selectively, now; (2) Sellbird as a prospect-research and export tool with approval-only sending, as a small, tightly bounded trial; (3) Chatwoot on its hosted plan only if a multi-brand inbox problem actually exists. Everything else is either not needed today or better served by a SaaS free tier already available.

### Cited Findings

Matrix (all facts are sourced in sections 1–9; "assumption" marks unsourced VPS estimates):

| Tool | Actual functionality | Licence | Hosting cost | Maintenance burden | Relevant project | Existing alternative | Priority |
|---|---|---|---|---|---|---|---|
| Marketing Skills | 53 Markdown playbooks in Agent Skills format for SEO, AEO, CRO, copy, ads, outbound, strategy | MIT | None; files in the repo | Low: re-pull occasionally and re-review changes | PrintVes (SEO/AEO, comparison and programmatic pages, CRO, content); services offerings; YouTube and creator platform | Ad hoc prompting with Claude Code | **High** — zero infrastructure, maps directly to stated needs |
| Sellbird | Self-hosted Python outbound pipeline: discover companies, read sites for signals, infer and verify email, draft with Claude/Codex subscription, send from own mailbox, handle replies | AGPL-3.0 since v0.4.0 (earlier MIT) | No server; laptop or small VM. Separate domain and mailbox (about $7 a month per its docs), warm-up service, optional lookups at cents per 1,000; hosted version unpriced, early access | Medium–high: pre-1.0, one main maintainer, legal and deliverability work, approving every email, uses Claude quota | Web development, SEO/AEO services, AI content services, VenueChef | Manual prospect research; referrals and inbound | **Medium** — strong signal fit, but trial only in research/export and approval mode |
| Novu | Notification infrastructure: API, workflows, in-app inbox across email, SMS, push, chat | MIT core; `enterprise/` commercial | Cloud free 10,000 runs a month; Pro from $30. Self-host: MongoDB, Redis, 4 services, S3 (assumption: €10–20 a month VPS) | Medium–high self-hosted; low on cloud | VenueChef, creator platform (only if notification needs grow) | Direct calls to an email provider | **Skip** — not a reactivation tool; no current need |
| Chatwoot | Shared multi-channel support inbox with live chat widget | MIT core; `enterprise/` commercial; Captain AI paid | Cloud: free (2 agents, live chat only), $19 per agent for all channels. Self-host: 4 GB RAM, Postgres, Redis, Sidekiq (assumption: €10–20 a month VPS) | Medium–high self-hosted: monthly releases, six CVEs in 2026, backups | PrintVes and VenueChef support | Shared mailbox plus each platform's native inbox | **Medium–low** — only if cross-brand support is a real pain; use cloud |
| Mautic | Marketing automation: email campaigns, segments, scoring, forms, landing pages | GPL-3.0 | Self-host only: PHP 8.2+, MySQL 8.4+ (assumption: €5–15 a month VPS) plus SES at $0.10 per 1,000 emails | High: cron jobs, bounce handling, sender reputation, major upgrades, two 9.9-rated CVEs in 2026 | PrintVes email marketing | Brevo or MailerLite free and low tiers | **Low** — saving is tens of euros a month against real ops risk |
| Plane | Project and issue tracker | AGPL-3.0; paid tiers for extras | Cloud free to 12 users; Pro $6–8 per user. Self-host: 2 vCPU, 4 GB, about nine containers | Medium self-hosted | Internal team coordination | Whatever tracker is in use today | **Skip** |
| Zapier MCP | Hosted MCP server exposing Zapier app actions to AI clients | Proprietary SaaS; not open source | Included in Zapier plans; 2 tasks per successful call | Low to run; ongoing permission hygiene | Any agent workflow needing an app without its own API client | Direct API calls or existing MCP connectors from Claude Code | **Low** — test one workflow on the free plan if a gap appears |
| Papermark | Tracked document sharing and data rooms | AGPLv3; `ee` commercial | Cloud free (50 documents); €24–99+ a month paid. Self-host needs Postgres, S3, Resend, Tinybird | High self-hosted relative to value; public repo lags | Proposals for web and SEO services | PDF link or a proposal page with analytics | **Low** |
| GrowthBook | Feature flags and A/B testing with a stats engine | MIT core; `enterprise` dirs commercial | Cloud free (3 users); Pro $40 per seat. Self-host: one image plus MongoDB | Medium; needs an event data source | PrintVes CRO | Analytics plus sequential manual changes | **Low now** — revisit when traffic supports experiments |
| Formbricks | On-site and in-app surveys | AGPLv3; `ee` commercial; SDKs MIT | Self-host free but seven services; paid suite custom-priced | Medium–high self-hosted | PrintVes CRO research | A simple form or survey widget | **Low** |
| Meilisearch | Full-text and hybrid search engine | MIT Community; BUSL-1.1 Enterprise (sharding) | Cloud from $20 a month; self-host single service | Low–medium | Possibly VenueChef or creator platform search later | Platform built-in search | **Skip for now** |

### Inferences
- **Recommended for further evaluation (maximum three):**
  1. **Marketing Skills — immediate.** Clone, read, and copy a first set into the print shop project: `product-marketing`, `seo-audit`, `ai-seo`, `schema`, `site-architecture`, `programmatic-seo`, `competitors`, `competitor-profiling`, `content-strategy`, `copywriting`, `cro`. Write the `.agents/product-marketing.md` context for PrintVes first, since every skill reads it. Do not install the whole plugin, do not run `npx skills add`, and do not run the bundled scripts until someone has read them. Measure on one deliverable (for example a set of comparison pages) against the team's current output before rolling it into the other businesses.
  2. **Sellbird — bounded trial, research mode first.** Use it to build and export a signal-qualified prospect list for the web development, SEO/AEO and VenueChef offers (signals such as no schema markup, stale blog, blocked AI crawlers, no online booking). Decide separately whether to send anything; if so, apply every guardrail in section 4. Before any trial, check the Claude subscription terms and quota impact, and do not open the repo in an agent session with a "set it up" request.
  3. **Chatwoot — conditional.** Only if support messages across brands are being missed or duplicated today. Start on the hosted Startups plan or the free live-chat tier; do not self-host unless per-agent cost becomes the problem.
- **Immediate opportunities:** Marketing Skills for PrintVes SEO, AEO, comparison pages, programmatic landing pages and CRO audits; the same library's `prospecting` and `cold-email` skills as a compliance-aware checklist even if Sellbird is never used.
- **Interesting but not needed now:** GrowthBook (when traffic supports testing), Formbricks (when a specific research question needs on-site surveys), Meilisearch (if a product needs search), Novu (if VenueChef outgrows simple email notifications), Zapier MCP (one-off glue), Papermark (hosted free tier for proposals), Mautic and Plane (existing SaaS is cheaper in total).
- **Risks to carry into the decision:**
  - **Automatic outbound messages.** Sellbird's autopilot, Mautic campaigns, Novu workflows and any Zapier MCP "send" action can all emit messages without a human reading them. For cold outreach from an EU sender this is the highest legal and reputational risk on the list. Keep approval on and volumes low.
  - **Hidden hosting and operations cost.** Self-hosted Chatwoot, Mautic, Plane, Novu and Formbricks each need a 2–4 GB server, backups, monitoring and security upgrades. Chatwoot and Mautic had multiple CVEs in 2026, including critical ones. The licence is free; the time is not.
  - **Open-core paywalls.** Captain AI (Chatwoot), dashboards and AI analysis (Formbricks), the visual editor and advanced statistics (GrowthBook), sharding (Meilisearch), enterprise packages (Novu) and data rooms (Papermark) are paid. The video's "free alternative" framing overstates what the free editions do.
  - **Lock-in.** Zapier MCP ties workflows to Zapier's task pricing. Sellbird ties lead data to a young project that changed its name and licence within the last two weeks, although it stores data in local SQLite and exports CSV.
  - **Supply-chain and agent-instruction risk.** Sellbird's `CLAUDE.md` steers an agent to install software and promote affiliate links; Marketing Skills includes scripts, `npx` suggestions and sponsored tool mentions. Review before use and copy only what was read.
  - **Sender reputation.** Any cold email from a primary business domain puts that domain's transactional mail (order confirmations for the print shop) at risk. Use a separate domain.

### Gaps
- The team's actual traffic, contact-list sizes, support volume and current tool stack are unknown, so priorities rest on the business descriptions given.
- VPS prices are assumptions, not quotes.
- No tool was run or trialled; all assessments are from documentation, licence files and, for two repos, reading the source tree.
