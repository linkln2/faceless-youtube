# "Free AI image and video generation" tools from the faceless-video YouTube workflow: claims check against the team's Veo/Kling/Wan baseline (as of 2026-11-19)

Method notes that apply to every section:

- Research only. No account was created, nothing was generated, and no service was tested hands-on. Every "works / does not work" statement is from a published source, not from my own use.
- All pages were accessed on 2026-11-19 unless another date is given. The date after each finding is the source's own date.
- Source labels used below: **[official]** = the provider's own page; **[press]** = independent news outlet; **[creator]** = an individual user's write-up; **[3P blog]** = third-party or competitor blog (often SEO or affiliate content; treat as weak); **[affiliate]** = the page declares or contains affiliate/referral links.
- I could not read the primary text of Meta's AI terms (https://www.facebook.com/legal/ai-terms returned an error page to automated fetches). Everything about Meta's output ownership and commercial use is therefore from secondary sources and is marked as such.
- Quotation marks reproduce wording as returned by an automated page-extraction tool, not copied by hand from a browser. Wording without quotation marks is paraphrase. Before relying on any quoted term legally, re-check it on the live page. Translated Japanese creator articles are always paraphrased.
- Where a finding says "via search summary", I did not open the page; the claim and its attribution come from a search-engine summary and are weaker.
- The YouTube video's transcript was not available. The product identification in the first section is my reading of the summary, with a stated confidence.

## 1. Which products are "Muse AI" and "Vibes AI"?

### Takeaway
"Muse AI" is almost certainly Meta's **Muse personal agent** (iOS/Android apps, muse.ai, WhatsApp; launched 2026-09-08), which can generate short clips with Meta's **Muse Video** model from a chat; "Vibes AI" is Meta's **Vibes** AI-video feed and creation tool inside the Meta AI app and at meta.ai/vibes. Several non-Meta websites use the same names and should not be mistaken for either.

### Cited Findings
- Meta Superintelligence Labs released Muse Image and previewed Muse Video on 2026-07-07. Official wording: Muse Video "delivers exceptional visual fidelity with native audio support" and "Muse Video is coming soon to creators and Meta AI." [official] — [AI at Meta blog, 2026-07-07](https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/)
- Meta announced the Muse personal agent on 2026-09-08: it is "rolling out in the US on iOS, Android, and muse.ai, and coming soon to AI glasses", and is also reachable through WhatsApp. The post does not mention image or video generation. [official] — [Meta Newsroom, 2026-09-08](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)
- Two Japanese creators documented free video generation inside the Muse agent in late October 2026 (Japan got Muse on 2026-10-23). One: "Meta Muse AI: If you want to create AI videos for free, use 'Muse'", describing chat-driven generation of 4 s or 10 s clips, up to 6 per instruction. [creator] — [note.com aivy_lab, 2026-10-27](https://note.com/aivy_lab/n/nd44569709beb?hl=en); [note.com noel_ai_lab, late Oct 2026](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en)
- The second creator notes that video generation is not listed in Muse's official help skill list and that official guidance has not caught up. [creator] — [note.com noel_ai_lab](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en)
- Vibes is Meta's feed of AI-generated videos in the Meta AI app, launched in the US on 2025-09-25 and in Europe in early November 2025. [press] — [The Decoder, 2025-11-07](https://the-decoder.com/meta-launches-ai-video-feed-vibes-in-europe-through-its-meta-ai-app/); [eWeek](https://www.eweek.com/news/meta-vibes-expands-to-europe-ai-app/)
- Meta's Vibes page offers "Create a vibe" at meta.ai/vibes, says users can "animate your own images", and refers only to "industry-leading media creation models"; it does not name Muse Video. [official] — [ai.meta.com/meta-ai/vibes](https://ai.meta.com/meta-ai/vibes/)
- Early Vibes used third-party models (Midjourney, Black Forest Labs) "while Meta builds its own". [3P blog] — [felloai.com](https://felloai.com/meta-ai-video-generator/)
- Name collisions: the independent video-hosting company that owned muse.ai rebranded to Skiv on 2026-03-03. — [blog.skiv.com](https://blog.skiv.com/); [getaiperks.com](https://www.getaiperks.com/en/ai/meta-muse-vs-muse-ai-skiv)
- Non-Meta sites trading on the name (none is a Meta domain): [musevideos.io](https://musevideos.io/), [museaivideo.com](https://museaivideo.com/muse-video), [infomuseai.com](https://infomuseai.com/muse-ai-video-generator/), [metamuseai.site](https://metamuseai.site/muse/availability/), [getmusehelp.com](https://www.getmusehelp.com/make-videos-with-muse/) (calls itself "Written help for Meta Muse"; unofficial), [builtwithmuse.com](https://builtwithmuse.com/blog/muse-available-countries).

### Inferences
- Confidence that "Vibes AI" = Meta's Vibes: high (the name is unique to Meta in this context and the function matches).
- Confidence that "Muse AI" = Meta's Muse agent generating with Muse Video: medium-high. The October 2026 creator reports match the "free video generator called Muse" framing exactly. The alternative reading (Muse Video inside the Meta AI app) cannot be excluded without the transcript, but I found no official announcement that Muse Video has launched in the Meta AI app or Vibes.
- A viewer in Bulgaria who searches "Muse AI video generator" is likely to land on one of the third-party lookalike sites rather than on Meta's product, because Meta's own product is not offered in the EU (section 2).

### Gaps
- No transcript, so the exact product shown on screen is unconfirmed.
- Whether Vibes or the Meta AI app now runs Muse Video (rather than Movie Gen or partner models) is not stated on any Meta page I could read.

## 2. Meta Muse agent / Muse Video ("Muse AI") — the fourteen questions

### Takeaway
Muse video generation is free only within an unpublished weekly usage allowance (Meta's wording: free "for most of what people need"; paid plans at $20 and $100 per month), it is not available in the EU or Bulgaria as of mid-November 2026, and the only identity evidence (anecdotal) says faces and bodies drift, which is the same failure the team already has with Veo. It has no API and no motion transfer.

### Cited Findings
**Q1–Q3, limits and price**
- Official wording: Muse "is free for most of what people need, with subscription plans for people who want to do more." No numbers. [official] — [Meta Newsroom, 2026-09-08](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)
- Paid plans: Power $20/month (500 million Muse tokens per week) and Maximum $100/month (3 billion per week); the free tier resets periodically with no published token figure. [3P blog citing Meta's subscription help page meta.com/help/subscriptions/1021145227643680] — [layer3labs.io, updated 2026-11-02](https://www.layer3labs.io/guides/meta-muse-explained)
- A payment card is required to get started, and the app has a usage meter that warns when free usage runs out. [press] — [TechCrunch, 2026-09-08](https://techcrunch.com/2026/09/08/meta-debuts-its-muse-ai-agent-will-consumers-trust-it/)
- One creator generated 43 videos in a day (40 clips plus 3 joined edits) and used about 99% of the free quota; the author says the quota resets every week. [creator] — [note.com noel_ai_lab](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en)
- The same creator reports an in-app invitation code said to grant 1 billion tokens to both parties if entered within 48 hours of registering (author's claim; the article is therefore referral-motivated). [creator, referral] — [note.com noel_ai_lab](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en)
- A free cap of "about 100M tokens a week" circulates on third-party sites; Meta has not published it. [3P blog, unverified] — [shattered.io](https://shattered.io/meta-muse-ai-agent-launch-2026/)

**Q4, availability**
- US at launch (2026-09-08); Meta Newsroom headlines add Singapore (2026-10-27) and Australia (2026-11-17). [official] — [Meta Newsroom](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)
- Japan from 2026-10-23. [creator] — [note.com noel_ai_lab](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en). Third-party country lists also name Canada and Mexico (Mexico reportedly added 2026-11-05). [3P blog, via search summary] — [aiagentslibrary.com](https://www.aiagentslibrary.com/blog/meta-muse-availability/)
- Not in Europe: Muse "isn't in Europe yet", no date given. [3P] — [twspace.substack.com, 2026-10-26](https://twspace.substack.com/p/meta-muse-europe); an analysis that checked Meta's pages on 2026-11-12 found no consumer access offered in Europe. [3P blog, via search summary] — [fourweekmba.com](https://fourweekmba.com/ai-metas-muse-openais-dots-pro-skip-europe-537m-left-out/)

**Q5, commercial terms**
- The Muse terms make the user responsible for content Muse creates. [creator's reading] — [note.com noel_ai_lab](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en)
- No Muse-specific terms link appears in the launch post; it links only general Meta terms. [official] — [Meta Newsroom](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)

**Q6, watermark and provenance**
- Muse Image carries "Content Seal", Meta's invisible watermark, with a public checker at meta.ai/identification. For video: "We plan to extend Content Seal to video soon." [official] — [AI at Meta blog, 2026-07-07](https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/)
- Neither C2PA nor a visible watermark is mentioned in the official post. [official] — [same](https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/)

**Q7–Q8, output and inputs**
- 10-second clips in the closed beta. [press] — [TestingCatalog, 2026-08-19](https://www.testingcatalog.com/exclusive-early-outputs-of-muse-video-model-from-meta/). In the Muse agent: 4 s or 10 s per clip, up to 6 clips per instruction, joined to about 60 s; duration requests are not reliably honoured (a 4 s request may return 10 s). [creator] — [note.com aivy_lab, 2026-10-27](https://note.com/aivy_lab/n/nd44569709beb?hl=en)
- Native audio; Meta itself lists "audio-video synchronization and physically accurate fast motion" as current gaps. [official] — [AI at Meta blog](https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/)
- A reference image can be set as the first frame; start and end frame images do not produce exact matches. [creator] — [note.com noel_ai_lab](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en); [note.com aivy_lab](https://note.com/aivy_lab/n/nd44569709beb?hl=en)
- Muse Image (not Video) can blend multiple input photos into one image. [3P blog] — [digitalapplied.com](https://www.digitalapplied.com/blog/meta-muse-image-video-generation-models-2026)

**Q9, identity preservation**
- Human reference accuracy is described as low; faces shift slightly between clips; clothing and hairstyles change partway through (paraphrase of a translated article). [creator] — [note.com aivy_lab, 2026-10-27](https://note.com/aivy_lab/n/nd44569709beb?hl=en)
- A collection of 18 X posts includes a clip labelled "the face changes too much", a report that two reference characters "became different people", and one that a referenced woman's identity and body type changed. [3P vendor blog, unverified user posts] — [Atlas Cloud, 2026-10-28](https://www.atlascloud.ai/blog/tips/meta-muse-video-early-examples)

**Q10, motion transfer**
- No source describes video-to-video, a driving-video input, or motion transfer for Muse Video; Meta describes a prompt-to-video model. [official] — [AI at Meta blog](https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/)

**Q11, API**
- Muse Image and Muse Video are described as closed, in-app products with no open API and no self-hosted weights at launch. [3P blog] — [digitalapplied.com](https://www.digitalapplied.com/blog/meta-muse-image-video-generation-models-2026)

**Q12, privacy and filters**
- "People can also opt out of their interactions being used to train Meta's AI models." (So training is on by default.) [official] — [Meta Newsroom](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/); the control is a "Help improve AI models" switch under Data Controls. [creator] — [note.com noel_ai_lab](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en)
- Muse Image shipped with an on-by-default feature that lets users @-mention public Instagram accounts to pull their photos into generations; users pushed back. [press] — [TechCrunch, 2026-07-07](https://techcrunch.com/2026/07/07/meta-rolls-out-muse-a-new-ai-image-generator/); [digitalapplied.com](https://www.digitalapplied.com/blog/meta-muse-image-video-generation-models-2026)

**Q14, still available?**
- Yes in supported countries as of late October/November 2026 per the creator reports; there was never an "unlimited" offer in Meta's own wording. — [note.com aivy_lab](https://note.com/aivy_lab/n/nd44569709beb?hl=en)

### Inferences
- The free quota is real but small for production: one user's roughly 40 clips used a whole week's allowance. At a keep rate of 1 in 3 to 4 for identity-critical shots, that is about 10–13 usable 10 s clips per week, if the account could be opened at all from Bulgaria.
- Using Muse from Bulgaria would require misrepresenting location, on a product that asks for a payment card and connects to personal accounts. That is a terms and account-ban risk, not a production plan.
- Video is an undocumented capability of an agent product, so limits and behaviour can change without notice.

### Gaps
- Output resolution, frame rate and aspect-ratio options for Muse Video are not published; 9:16 support is unconfirmed.
- Whether downloads carry a visible watermark is unknown.
- Token cost per video is unpublished.
- No Muse terms text was read; ownership and commercial-use wording is unknown.
- No information on content filters for fictional adult women in fashion or dance content.

## 3. Meta AI image generation and Vibes ("Vibes AI") — the fourteen questions

### Takeaway
Vibes and Meta AI image/video creation are free to use with a Meta account and are available in Europe (Vibes since November 2025), but Meta publishes no quota and sells Meta One plans that give "more images and videos", so "unlimited" is not an official claim. Posts to Vibes are public and remixable, there is no API, and I could not verify the commercial-use clause, so it should be treated as not cleared for monetised channels until someone reads the terms in a browser.

### Cited Findings
**Q1–Q3**
- "The core experience across our apps and Meta AI has always been free, and that's not changing." and "Meta AI will still be free for everyday use." [official] — [Meta Newsroom, Meta One, 2026-09-15](https://about.fb.com/news/2026/09/introducing-meta-one-subscription-service-more-features-ai/)
- Meta One Core ($7.99/month): "generate more images and videos with Meta AI"; Premium ($19.99/month): "the most room to create content with Meta AI and across our family of apps." No numeric caps are published. "Plans, benefits, pricing, and availability may vary by region, by app, and by account." [official] — [same](https://about.fb.com/news/2026/09/introducing-meta-one-subscription-service-more-features-ai/)
- Third-party summary: "Meta has not published a fixed per-clip length limit or a daily quota for Vibes." [3P blog] — [felloai.com](https://felloai.com/meta-ai-video-generator/); a second guide likewise finds no universal quota or guaranteed number of free generations published. [3P competitor blog] — [magichour.ai, checked 2026-09-13](https://magichour.ai/blog/meta-ais-vibes-feed)
- Registration: a Meta account; Muse Image is free at the point of use in the Meta AI app and on meta.ai, under a usage-capped free tier. [3P blog] — [digitalapplied.com](https://www.digitalapplied.com/blog/meta-muse-image-video-generation-models-2026)

**Q4, availability**
- Vibes launched in Europe in the Meta AI app around 2025-11-06; no country list is given in the coverage. [press] — [The Decoder, 2025-11-07](https://the-decoder.com/meta-launches-ai-video-feed-vibes-in-europe-through-its-meta-ai-app/); [Thurrott](https://www.thurrott.com/a-i/329351/meta-ai-app-brings-its-vibes-feed-of-ai-generated-videos-to-eu-users)
- Muse Image at launch (2026-07-07): Meta AI app and meta.ai, Instagram Stories in the US only, WhatsApp "in limited countries", Facebook "coming soon". EU status not stated. [press/official summary] — [CNBC, 2026-07-07](https://www.cnbc.com/2026/07/07/meta-ai-muse-image.html); [AI at Meta blog](https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/)
- "Meta One plans are now available globally." [official] — [Meta Newsroom, 2026-09-15](https://about.fb.com/news/2026/09/introducing-meta-one-subscription-service-more-features-ai/)

**Q5, commercial terms and visibility**
- Meta's help page title: "Post your AI videos on Meta AI and Vibes"; search-engine extract of that page: "Posts on Meta AI and Vibes are public" and appear in the Feed, on the profile and in search results. [official, read via search extract only; the page body did not load for me] — [Meta Help Center](https://www.meta.com/help/artificial-intelligence/1692468361674368/)
- Users can "discover and remix vibes from other creators". [official] — [ai.meta.com/meta-ai/vibes](https://ai.meta.com/meta-ai/vibes/)
- Search-engine extract of Meta's AI terms: Meta retains all rights in the AIs and is not responsible for Outputs. [official, extract only] — [facebook.com/legal/ai-terms](https://www.facebook.com/legal/ai-terms)
- A secondary analysis says Meta's terms state the user continues to own input and output. [3P, could not open; reported by search summary] — [TermsFeed](https://www.termsfeed.com/blog/ai-terms-service-fine-print/)
- "Meta's pages do not establish unrestricted commercial rights for remixed material"; a remix button does not clear the underlying assets. [3P competitor blog] — [magichour.ai](https://magichour.ai/blog/meta-ais-vibes-feed)
- Meta's updated business Commercial Terms (reported effective 2026-10-30, extended to 2026-11-20) make customers "solely responsible" for AI feature output and forbid altering or removing "any watermark or content-authenticating metadata generated by AI". These govern business use of Meta products, not necessarily the consumer app. [press/secondary] — [CIO](https://www.cio.com/article/4237395/metas-new-enterprise-contract-says-if-its-ai-makes-a-mistake-it-will-legally-be-the-customers-fault.html); [The Register, 2026-10-16](https://www.theregister.com/ai-and-ml/2026/10/16/meta-grants-itself-right-to-scrape-content-from-business-customers-for-model-training/5303658)

**Q6, watermark**
- Content Seal invisible watermark applies to Muse Image only for now; video is planned. [official] — [AI at Meta blog](https://ai.meta.com/blog/introducing-muse-image-muse-video-msl/)
- Meta "labels AI-generated content with metadata and may add visible AI markers, especially on content shared publicly." [3P blog paraphrase] — [felloai.com](https://felloai.com/meta-ai-video-generator/)

**Q7–Q8**
- Vibes creation paths: text prompt, "animate your own images", lip-synced dialogue, music, voiceover and text; users can turn themselves and friends into characters with "complete control over when your likeness is used". [official] — [ai.meta.com/meta-ai/vibes](https://ai.meta.com/meta-ai/vibes/)
- No fixed output specification is published for resolution or aspect ratio. [3P competitor blog] — [magichour.ai](https://magichour.ai/blog/meta-ais-vibes-feed)
- Movie Gen research specs (not a product guarantee): up to 16 s at 16 fps, 1080p, aspect ratios 1:1, 9:16, 16:9. [3P blog citing Meta research] — [felloai.com](https://felloai.com/meta-ai-video-generator/)

**Q9–Q10**
- Guidance for animated images: review the result for drift in faces, products, marks and text. [3P competitor blog] — [magichour.ai](https://magichour.ai/blog/meta-ais-vibes-feed)
- No source describes a driving-video or motion-transfer input in Vibes; the feature list is remix and restyle. [official] — [ai.meta.com/meta-ai/vibes](https://ai.meta.com/meta-ai/vibes/)

**Q11, API**
- "Public developer access: No" for Movie Gen; no Meta video API. [3P blog] — [felloai.com](https://felloai.com/meta-ai-video-generator/). Meta does run a separate "Meta Model API" with its own terms; I found nothing saying it serves video. — [dev.meta.ai terms](https://dev.meta.ai/legal/terms-of-service)

**Q12, privacy**
- Meta announced in April 2025 that it would train on EU adults' public posts and "interactions with Meta AI", with an objection form honoured for past and new objections. [official] — [Meta Newsroom, 2025-04](https://about.fb.com/news/2025/04/making-ai-work-harder-for-europeans/); training reported to have begun 2025-05-27. [3P] — [itpro.com](https://www.itpro.com/business/meta-just-revived-plans-to-train-ai-models-with-european-user-data-heres-how-you-can-opt-out)

**Q14**
- Vibes creation is still described as free on Meta's page as of 2026-11-19; the Meta One paid tiers arrived on 2026-09-15. — [ai.meta.com/meta-ai/vibes](https://ai.meta.com/meta-ai/vibes/); [Meta Newsroom](https://about.fb.com/news/2026/09/introducing-meta-one-subscription-service-more-features-ai/)

### Inferences
- The existence of paid tiers that promise "more images and videos" shows that free generation is capped, even though the cap is not published. "Unlimited" is the creator's word, not Meta's.
- Public-by-default posting and open remixing make Vibes a poor home for a proprietary recurring character: anyone can remix a posted clip. Whether a clip can be generated and downloaded without posting is not confirmed.
- Reusing Vibes output on YouTube/TikTok would be a commercial use of a consumer social product whose terms I could not read. Treat as unverified, not as permitted.

### Gaps
- Primary text of Meta's AI terms (ownership, licence back to Meta, commercial use, automation ban) was not readable; needs a manual read in a browser.
- Whether Bulgaria specifically has Vibes creation and image-to-video is unconfirmed (sources say "Europe" only).
- Clip length, resolution, frame rate, download watermark, and daily caps for Vibes are unpublished.
- No evidence either way on filters for non-explicit fashion/dance content with fictional adult women.

## 4. Google Flow, Nano Banana images and the Flow free tier — the fourteen questions

### Takeaway
Flow's free tier is officially 50 credits per day (about 5 Veo 3.1 Lite clips), with video blocked at peak hours for non-subscribers, so it is free but explicitly not unlimited. Flow is officially available in Bulgaria, all output carries invisible SynthID, and it remains the only one of the "free" tools the team can legitimately use today; it is the team's existing baseline, with the same face-drift problem.

### Cited Findings
**Q1–Q3**
- "you receive 50 Google Flow credits per day", with or without a subscription; "the unused Google Flow credits don't roll over." [official] — [Flow Help, credits](https://support.google.com/flow/answer/16526234)
- "During peak hours, roughly 2 PM to 5 PM UTC, you may not be able to generate videos without a subscription." (16:00–19:00 Bulgarian winter time, 17:00–20:00 in summer.) Non-subscribers "can still generate images" then. [official] — [same](https://support.google.com/flow/answer/16526234)
- Credit costs: Veo 3.1 Lite 10 credits (5 on Ultra), Fast 20 (10 on Ultra), Quality 100; Omni Flash 1.2 at 720p 3 credits per second and at 360p 1 credit per second; edits of videos 40 credits. [official] — [same](https://support.google.com/flow/answer/16526234)
- Monthly extras: AI Plus 200, AI Pro 1,000, Ultra ($100) 10,000, Ultra ($200) 25,000 credits; monthly credits do not roll over. A 0-credit "Lower Priority mode" for Veo 3.1 Lite exists for "Ultra 20x subscribers & family plan managers only." [official] — [same](https://support.google.com/flow/answer/16526234)
- Plan prices: AI Plus $4.99, AI Pro $19.99, Ultra $99.99 / $199.99 per month. [3P blog] — [costgoat.com, 2026-10-20](https://costgoat.com/pricing/google-flow)
- Conflict on free models: an August/September 2026 blog says free video is the older Veo 2 and free images use Nano Banana 2 and cost credits. [3P blog] — [solidaitech.com](https://www.solidaitech.com/2026/09/unlimited-free-ai-image-generator-google-flow.html); an October 2026 page says the free tier "now runs Veo 3.1" at 720p with Nano Banana Pro images. [3P blog] — [costgoat.com](https://costgoat.com/pricing/google-flow)
- Registration: Google account, 18+, age verified. "To use certain features of Google Flow, you must also have a Google AI subscription." [official] — [Flow Help, get started](https://support.google.com/flow/answer/16353333?hl=en)

**Q4, availability**
- Bulgaria is in the official list, as are all 27 EU member states. EEA limits: editing uploaded videos is not supported in the European Economic Area, Switzerland and the United Kingdom, and Avatars are unavailable there. [official] — [Flow Help, where you can use Flow](https://support.google.com/flow/answer/16353544)

**Q5, commercial terms**
- "The Terms of Service govern how these tools may be used, and must be consulted and followed in their entirety." On ownership, Google's terms say that for services that generate original content, "Google won't claim ownership over that content". [official] — [Flow Help, get started](https://support.google.com/flow/answer/16353333?hl=en)
- Google's Generative AI Additional Terms page now reads "Last Modified: August 9, 2023" and says those terms "no longer apply"; it still shows "You may not use the Services to develop machine learning models or related technology." [official] — [policies.google.com](https://policies.google.com/terms/generative-ai)
- Claims that free-tier output is "Personal Use Only" appear only on third-party blogs and are not backed by a Google quote. [3P blog, unverified] — [glbgpt.com](https://www.glbgpt.com/hub/can-i-use-veo-3-1-for-commercial-use/)

**Q6, watermark**
- All outputs from Veo, Omni, or Nano Banana include "invisible SynthID watermarks". A visible watermark is a toggle ("Visible watermarking"); "A visible watermark will be applied automatically for users in India, South Korea, and Vietnam" unless on the Ultra 20x plan. [official] — [Flow Help, get started](https://support.google.com/flow/answer/16353333?hl=en)
- Older reporting: Google added a visible watermark to Veo videos on 2025-05-30 for all but Ultra members in Flow. [press] — [BGR](https://www.bgr.com/tech/those-amazing-veo-3-videos-will-finally-tell-you-they-were-made-with-ai/)

**Q7–Q11 (already covered by earlier research; not repeated)**
- Veo 3.1 Lite/Fast/Quality at 10/20/100 credits per 8 s clip; Omni Flash supports 9:16, native audio and up to 6 reference images; no official API for Flow; the Veo 3.1 preview API was shut down 2026-10-22. — [earlier note: cloud_backends_costs.md](../Open%20Generative%20AI%20studio%20feasibility/cloud_backends_costs.md)
- Why image-to-video changes faces and apparent age, and that evidence of Veo ageing faces is anecdotal. — [earlier note: video_identity_preservation.md](../Video%20character%20identity%20preservation/video_identity_preservation.md)
- Q10: no motion transfer in Flow; in the EEA even editing an uploaded video is unsupported. [official] — [Flow Help](https://support.google.com/flow/answer/16353544)

**Q12, privacy and filters**
- Unsupported everywhere: generating videos of prominent people, editing uploaded videos of identifiable minors, and editing or generating what people say in uploaded videos. [official] — [Flow Help](https://support.google.com/flow/answer/16353544)

**Q14**
- The 50-credits-per-day free tier is current on Google's help page as of 2026-11-19. — [Flow Help, credits](https://support.google.com/flow/answer/16526234)

### Inferences
- Free capacity: 50 credits per day is 5 Veo 3.1 Lite clips per day, at most about 150 raw clips per month, none of them reliably during 16:00–19:00 Bulgarian winter time. At a keep rate of 1 in 3 to 4 that is roughly 37–50 usable clips per month, enough for 4–10 Shorts but not a schedule to depend on.
- Outside India, South Korea and Vietnam the visible watermark appears to be optional on every tier (the help page describes a toggle and an automatic watermark only for those three countries). SynthID cannot be turned off, so platform detection and disclosure duties are unchanged.
- The "unlimited free images in Flow" claim is unverified: Google's credit page lists no image cost, and the one blog that addresses it says images consume credits.

### Gaps
- Official per-image credit cost for Nano Banana models in Flow was not found.
- Which Veo model the free tier may use is contradicted between third-party sources; the official credit table lists Lite at 10 credits "for non-Ultra subscribers" without saying whether non-subscribers qualify.
- Flow's wording on training on prompts/uploads and EU opt-out was not retrieved (the FAQ URL redirects to the help centre home).

## 5. Higgsfield and its Claude integration (sponsored segment) — the fourteen questions, with Q13 in detail

### Takeaway
The Claude integration is a real, official MCP connector (plus a CLI for Claude Code) that lets Claude submit Higgsfield jobs, but it requires a paid plan and "every generation through the connector deducts credits, regardless of your plan"; the "Unlimited MCP" offer was a 24-hour new-user trial that had to be claimed by 31 July 2026 and has ended. Unlimited generation exists only on the website for selected models on paid plans, and Higgsfield says it is for manual use, not automation.

### Cited Findings
**Q13, the Claude integration**
- "The Higgsfield MCP connector gives Claude access to Higgsfield's video, image and audio tools." Server URL https://mcp.higgsfield.ai/mcp; sign-in on Higgsfield's page, no API key; works with claude.ai and Claude Desktop. A paid Higgsfield plan is required. [official] — [Higgsfield blog, updated 2026-10-27](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)
- "Every generation through the connector deducts credits, regardless of your plan." and "Unlimited models and free generations work only on higgsfield.ai, not through MCP." [official] — [same](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)
- Help centre: "The main difference from generating on the web: MCP always uses credits."; "Unlimited access and free generations apply only on higgsfield.ai." They are "intended for manual use, not for automated or programmatic generation."; "Anything generated through MCP, CLI, Canvas, Supercomputer, or other automated tools deducts credits at standard rates."; MCP use "falls under the Developer Terms". [official] — [Higgsfield help centre](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp.md)
- "Unlimited MCP" (2026-07-28): "the first time unlimited generation works directly inside Claude and ChatGPT"; "New users can claim a free 24-hour trial until July 31."; "Unlimited runs one generation at a time by design"; a card is required and the trial "converts into a Plus monthly plan automatically". [official] — [Higgsfield blog, 2026-07-28](https://higgsfield.ai/blog/unlimited-mcp)
- A review updated 2026-08-19 lists that trial as expired. [3P blog] — [aireiter.com](https://aireiter.com/blog/higgsfield-free-unlimited-explained)
- Later trial descriptions conflict: a 3-day trial with 100 credits and a 1-day unlimited trial via MCP. [3P blog, affiliate] — [layer3labs.io, updated 2026-10-26](https://www.layer3labs.io/guides/is-higgsfield-ai-free); a free 3-day trial with unlimited generations tied to an "MCP 2.0" launch. [3P, unverified, via search summary] — [creatorstoolbox.com](https://creatorstoolbox.com/@scout/post/n_3fw7ap4c2x5dc)
- Claude Code uses the CLI instead: `npm i -g @higgsfield/cli`, `higgsfield auth login`, `npx skills add higgsfield-ai/skills`. "Don't confuse the MCP connector with the Higgsfield API: the API is a separate product with its own billing." [official] — [Higgsfield blog](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)
- Limits: Claude cannot pass images attached to the chat (files go through Higgsfield's upload window); no built-in spending limit; upscaling does not show its cost in advance. [official] — [same](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)
- Tools reachable: Seedance, Kling, Veo, MiniMax Hailuo video; Soul Character training; Kling Motion Control; Genjutsu (Motion Transfer, Object Swap, Restyle); audio; reframe to 9:16 and upscale to 4K. [official] — [same](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)
- Example cost at $49 per 1,000 credits: Seedance 2.5, 720p, 10 s = 70 credits (about $3.43); 1080p = 160 credits (about $7.84). [official] — [same](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)
- Higgsfield's Unlimited help article is reported to prohibit automation tools, scripting, credential sharing and reselling access; failed generations refund automatically, usable-but-rejected clips do not; a sponsored walkthrough kept 11 of 13 clips in a session costing 840 credits. [3P blog, affiliate] — [thepostflow.com](https://thepostflow.com/ai/higgsfield-mcp/)
- An unofficial "Higgsfield Unlimited MCP" on LobeHub claims to bypass credits with a browser session cookie; not affiliated with Higgsfield. [3P, unvalidated] — [lobehub.com](https://lobehub.com/mcp/creativecgl-cgl-higgsfield)

**Q1–Q3, Q14**
- Free plan is labelled "Limited use" with no published credit allowance. [3P blog, affiliate] — [layer3labs.io](https://www.layer3labs.io/guides/is-higgsfield-ai-free). Paid tiers and credit prices are in the earlier note (Starter $15/200, Plus $49/1,000, Ultra $129/3,000). — [earlier note: cloud_backends_costs.md](../Open%20Generative%20AI%20studio%20feasibility/cloud_backends_costs.md)
- Unlimited web use is subject to dynamic speed adjustments at peak traffic; Plus is described as including a 7-day unlimited pass for Kling 3.0 and Nano Banana. [3P blog, affiliate] — [layer3labs.io](https://www.layer3labs.io/guides/is-higgsfield-ai-free)
- Price conflict: another affiliate page lists Plus at $47 monthly / $33 annual and Ultra at $79 / $50, with "1,200 credits". [3P blog, affiliate] — [thepostflow.com](https://thepostflow.com/ai/higgsfield-mcp/)

**Q5–Q6, Q12, terms**
- "Higgsfield does not claim ownership of your inputs or outputs" (Terms section 4.4). "The Terms of Use do not tie commercial use rights to a specific plan." Licence to Higgsfield: a "non-exclusive, worldwide, royalty-free license to host and process your content", "limited to operating, providing, and maintaining the Service". "Higgsfield may also use content to train and improve its AI models"; Enterprise content is excluded. "Paid plans include watermark-free downloads." [official] — [Higgsfield help centre, modified 2026-09-12](https://higgsfield.ai/creator-hub/help-center/account/who-owns-my-generations-and-can-i-use-them-commercially)
- The terms were revised after a July 2026 backlash over a broad perpetual licence; the revised terms are reported effective 2026-08-27. [official/3P] — [Higgsfield blog](https://higgsfield.ai/blog/terms-of-use-privacy-policy-update); [mindstudio.ai](https://www.mindstudio.ai/blog/higgsfield-terms-of-service-backlash)

**Q8–Q10**
- Soul Character (trained from photos) and Kling Motion Control are both exposed, so identity reference and driving-video motion transfer are available through Higgsfield, at credit cost. [official] — [Higgsfield blog](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)

### Inferences
- The integration's only real advantage is workflow: an agent can queue, name and iterate jobs from a chat or terminal without the separate dollar-balance API. It has no cost advantage, and it removes the one thing that makes Higgsfield cheap (Unlimited on the web).
- Risk specific to agent use: no hard spend cap. A prompt-level "stay under N credits" instruction is the only control.
- Because Higgsfield forbids scripting on Unlimited and says it is for manual use, driving the website with browser automation to get "free" volume would breach its terms.
- A video that advertises "unlimited through Claude" is repeating a promotion that ended on 2026-07-31, or describing a later short trial that converts to a paid plan.

### Gaps
- Higgsfield's pricing page did not render to automated fetch, so the current free-plan allowance, watermark and "no commercial use" label on the free tier are from third-party reports only.
- Concurrency and batch limits through MCP/CLI are not documented in the pages read.
- Whether any MCP trial is live on 2026-11-19 is unconfirmed (conflicting third-party reports).
- Higgsfield availability or payment restrictions for Bulgaria were not checked; no restriction was seen.
- Credit prices for Motion Control and Soul training remain unpublished (same gap as earlier research).

## 6. Coqui TTS

### Takeaway
The Coqui code is MPL-2.0 and is kept alive by the Idiap fork (`coqui-tts` on PyPI), but the XTTS v2 voice-cloning weights are under the non-commercial Coqui Public Model License and the company that could sell a commercial licence no longer exists. For a team already on Kokoro (Apache-2.0) and monetising its videos, there is no reason to add Coqui.

### Cited Findings
- github.com/coqui-ai/TTS shows licence MPL-2.0, about 46.3k stars and no GitHub archive banner on 2026-11-19. — [coqui-ai/TTS](https://github.com/coqui-ai/TTS)
- The Idiap fork describes itself as a "Fork of the original, unmaintained repository", publishes the PyPI package `coqui-tts`, is MPL-2.0, supports Python >= 3.10, < 3.15, and mentions releases 0.27.x and PyTorch 2.9 support. — [idiap/coqui-ai-TTS](https://github.com/idiap/coqui-ai-TTS)
- XTTS v2 model card: "This model is licensed under Coqui Public Model License" (metadata `coqui-public-model-license`); 17 languages (Bulgarian is not among them); cloning from "just a quick 6-second audio clip"; contact is info@coqui.ai. — [Hugging Face coqui/XTTS-v2](https://huggingface.co/coqui/XTTS-v2)
- The CPML restricts the weights to non-commercial use and "there is no entity to purchase a commercial license from". [3P blog] — [localaimaster.com](https://localaimaster.com/blog/xtts-coqui-commercial-license); maintainers' discussion of the shutdown and the fork. — [GitHub discussion #4145](https://github.com/coqui-ai/TTS/discussions/4145)
- Sources disagree on whether the original repo is formally archived; one says no commits since August 2024 without a formal archive. [3P] — [promptquorum.com](https://www.promptquorum.com/power-local-llm/coqui-tts-review)
- Quality: Kokoro-82M is rated best overall (MOS 4.2, Apache 2.0) and XTTS v2 best for cloning in one March 2026 comparison. [3P] — [codesota.com](https://codesota.com/guides/tts-models); a GPU-hosting blog reverses the MOS order (XTTS 4.1, Kokoro 3.9). [3P, vendor] — [gigagpu.com](https://gigagpu.com/?p=13090). Kokoro has fixed voices only and runs on CPU; XTTS v2 needs a GPU for practical speed. [3P] — [localaimaster.com](https://localaimaster.com/blog/kokoro-vs-xtts-vs-chatterbox)

### Inferences
- Monetised YouTube/TikTok narration is commercial use, so XTTS v2 output is outside its licence; the fact that nobody is left to enforce it is a risk judgment, not a permission.
- The only thing Coqui adds over Kokoro is voice cloning, and the model that does it is the non-commercial one. If cloning is ever needed, a permissively licensed cloning model should be evaluated instead.

### Gaps
- I did not read the CPML text itself.
- No controlled 2026 listening test of Kokoro against XTTS v2 was found; the MOS figures conflict and cite no protocol.

## 7. Pinokio

### Takeaway
Pinokio is an MIT-licensed desktop launcher that runs install scripts which, in its own README's words, "can run anything"; scripts on its Discover page are reviewed by a single project admin, and there is no sandbox. Using it to install Coqui on a creator's recommendation is exactly what the team's policy on downloaded install scripts prohibits.

### Cited Findings
- Repo: MIT licence, about 8.4k stars, Electron source (`main.js`, `preload.js`, `updater.js`). README: "Scripts can run anything" (run any command, download and execute files); scripts live under `~/pinokio/api`; "Scripts are isolated by design" refers to that folder convention, and the README states the risk is "when a script intentionally tries to deviatte away from this". Discover-page scripts are reviewed by the Pinokio admin (named via the X profile cocktailpeanut) after transfer to the "Pinokio Factory" GitHub organisation, and are described as "guaranteed to be secure and safe to install". — [pinokiocomputer/pinokio](https://github.com/pinokiocomputer/pinokio)
- One reviewer says the public repo is MIT but the functional runtime `pinokiod` is a pre-compiled binary that is not open source. [3P, unconfirmed] — [vantaige.io](https://vantaige.io/ai-tool/pinokio)
- CVE-2025-44109: open redirect in Pinokio v3.6.23. — [SentinelOne vulnerability database](https://www.sentinelone.com/vulnerability-database/cve-2025-44109/)
- An unofficial public write-up describes one-click remote code execution in Pinokio v3.9.0 via a crafted `pinokio:` URL on any website; no CVE ID, not independently verified. — [GitHub gist](https://gist.github.com/Suuuuuzy/609c7b2e74a8cc16c8e0302a100b86e0)
- A malicious npm package impersonating the name (pinokio-redis) is listed in OSV; a supply-chain lookalike, not a flaw in the app. — [OSV MAL-2026-6938](https://osv.dev/vulnerability/MAL-2026-6938)

### Inferences
- The folder convention is not a security boundary: scripts run with the user's full privileges, so a script can read the FilmCraft control token directory, browser sessions or SSH keys.
- Vetting depends on one maintainer and covers only Discover-listed scripts; a script URL given in a YouTube description bypasses even that.
- If Coqui were wanted, `pip install coqui-tts` into the team's existing virtual environment achieves the same result without a launcher.

### Gaps
- Whether the v3.9.0 issue was fixed, and the current Pinokio version, were not confirmed.
- No independent security audit of Pinokio was found.

## 8. CapCut

### Takeaway
CapCut's terms (last updated 2026-04-15, contracting entity Bytedance Pte. Ltd., Singapore law) take a perpetual, sub-licensable licence over user content, and exports that use Pro assets require Pro at about $19.99/month. The team already has a working editor and the repository's instructions already allow the installed CapCut, so it adds nothing new to this workflow.

### Cited Findings
- Licence over user content: "a non-exclusive, royalty-free, transferable, sub-licensable, perpetual and worldwide license to use your User Content", granted to the company and its affiliates. "Last updated: April 15, 2026". Agreement is "between you and Bytedance Pte. Ltd."; "governed by the laws of Singapore", subject to mandatory consumer law for EU/UK users. [official] — [CapCut Terms of Service](https://www.capcut.com/clause/terms-of-service)
- Commercial use: no general ban in the terms; "The terms governing whether Company Content can be used for commercial or non-commercial purposes may vary." [official] — [same](https://www.capcut.com/clause/terms-of-service)
- Pricing checked 2026-10-10: Pro $19.99/month or $179.99/year; Ultra $79/month; US App Store also lists a Standard plan at $9.99. The app "does not add a watermark to exports on its own"; projects using Pro-only assets cannot be exported without Pro; template end-cards are deletable. [3P blog, affiliate] — [dupple.com, 2026-10-15](https://dupple.com/learn/is-capcut-free)
- US operations moved to the TikTok USDS Joint Venture, closed 2026-01-22, which also covers CapCut in the US; US users have separate CapCut US terms. [press] — [Engadget](https://www.engadget.com/big-tech/tiktok-finalizes-deal-for-its-us-entity-010543484.html?src=rss); [CapCut terms](https://www.capcut.com/clause/terms-of-service)
- A claim that the free plan forbids commercial use circulates on third-party blogs; it is not in the terms text I read. [3P, unverified] — [veed.io (competitor)](https://www.veed.io/learn/capcut-review)

### Inferences
- The licence clause matters for a proprietary recurring character: drafts stored in CapCut's cloud fall under it. Local-only projects reduce, but may not remove, exposure.
- Nothing in the video's CapCut step is unavailable in the team's current editor.

### Gaps
- EU-specific pricing and any EU data-residency arrangement were not found.
- Free-tier export resolution cap is not published by CapCut.

## 9. Comparison table against the team's baseline

### Takeaway
None of the free services beats the baseline on the properties the team cares about: Muse is unavailable in Bulgaria and drifts on faces, Vibes is public and unspecified, and the Flow free tier is the baseline itself at 5 clips a day. Only Kling Motion Control and Wan Animate address dance motion transfer.

### Cited Findings

Sources for each row are the sections above and, for the baseline rows, the earlier notes [cloud_backends_costs.md](../Open%20Generative%20AI%20studio%20feasibility/cloud_backends_costs.md) and [video_identity_preservation.md](../Video%20character%20identity%20preservation/video_identity_preservation.md). "n/p" means not published; "unverified" means no primary source was read.

| | Meta Muse agent (Muse Video) | Meta Vibes / Meta AI | Flow free tier | Flow paid (team's Veo 3.1 Lite use) | Higgsfield (web / Claude MCP) | Kling Motion Control (API) | Wan Animate on rented GPU |
|---|---|---|---|---|---|---|---|
| Cost | $0 within weekly quota; $20 or $100/month for more | $0; Meta One $7.99 / $19.99 for "more" | $0 | AI Pro $19.99 for 1,000 credits, about $0.20 per 8 s Lite clip | From $15/month; about $0.49 per 5 s Kling 3.0 clip on Plus; MCP always charges credits | $0.126–0.168 per second, about $1.26–1.68 per 10 s | About $0.02–0.06 per clip compute, plus about $7/month storage |
| Limits | Weekly quota n/p; about 40 clips used 99% (one user) | n/p | 50 credits/day, about 5 Lite clips; no video 14:00–17:00 UTC | Monthly credits plus 50/day; no rollover | Credits; Unlimited on web only, manual use | Prepaid units | GPU time only |
| Resolution / duration | n/p; 4 s or 10 s clips | n/p | 720p reported; 8 s | Up to 1080p; 8 s | Model-dependent, up to 1080p/4K upscale | Up to 30 s | 480p/720p; clip length set by workflow |
| 9:16 | Unverified | Unverified | Yes | Yes | Yes | Yes | Yes |
| Image-to-video | Yes (first frame; inexact) | Yes ("animate your own images") | Yes | Yes | Yes | Character image plus driving video | Character image plus driving video |
| Character references | Muse Image blends photos; video n/p | Likeness of self/friends only | Omni Flash up to 6 | Omni Flash up to 6 | Soul Character | Single character image | Single character image |
| Identity preservation | Anecdotal: human reference accuracy reported as low | Unknown; one guide advises checking for face drift | Baseline problem (face/age drift) | Baseline problem | Depends on chosen model | Not measured | Not measured |
| Dance motion transfer | No evidence | No evidence | No | No (uploaded-video editing unsupported in EEA) | Yes via Kling Motion Control | Yes | Yes |
| Watermark | Invisible planned for video; visible unverified | Unverified | SynthID always; visible optional | SynthID always; visible optional | None on paid downloads | n/a in this research | None (own render) |
| Commercial terms | Unverified | Unverified; posts public and remixable | Google "won't claim ownership"; free-tier limits unverified | Same | No ownership claim; not tied to plan; trains on content | See earlier note | Apache 2.0 weights |
| API / automation | None | None | None | None | MCP, CLI, separate API | Official API | Full control |
| Bulgaria | Not available | "Europe" since Nov 2025; Bulgaria unconfirmed | Yes (official list) | Yes | No restriction seen (unchecked) | See earlier note | Yes |

### Inferences
- The free tools add capacity only at the cheap end (extra Flow daily credits); they add no capability the team lacks.
- For dance, the decision remains between Kling Motion Control and Wan Animate, as in the earlier research; the YouTube workflow does not touch that problem.

### Gaps
- Cells marked n/p or unverified would need a signed-in test or a manual terms read to fill.

## 10. Cost inputs per usable clip

### Takeaway
No source gives a measured keep rate for identity-critical photoreal clips, so the rates below are stated assumptions; at 1 usable clip in 3, a usable 8 s Veo 3.1 Lite clip costs about $0.60 on AI Pro, a usable 10 s Kling Motion Control clip about $3.78–5.04, and a usable 10 s hosted Wan Animate clip about $2.40.

### Cited Findings
- No reliable "1 in N" figure exists: the search returned only vendor-adjacent blogs and no creator survey or controlled test. One guide estimates generations per 10 finished minutes by clip length ("roughly 75 generations on Veo ... 40 on Kling"), not by rejection rate. [3P, via search summary; exact page attribution not confirmed] — [nisai.dev](https://nisai.dev/guides/ai-video-generation-2026/)
- One data point, sponsored and not identity-critical: a Higgsfield walkthrough kept 11 of 13 clips (85%). [3P, affiliate] — [thepostflow.com](https://thepostflow.com/ai/higgsfield-mcp/)
- Failed generations are refunded on Higgsfield; usable-but-rejected clips are not. [3P, affiliate] — [thepostflow.com](https://thepostflow.com/ai/higgsfield-mcp/)
- A 2026 Veo 3.1 review calls character drift across shots the most common complaint among professional users. [3P, via search summary; exact page attribution not confirmed] — [kunya.ai](https://kunya.ai/blog/google-veo-3-1-the-2026-standard-for-high-quality-cinematic-video)
- Raw prices: Veo 3.1 Lite 10 credits, Fast 20, Quality 100 per clip; Omni Flash 1.2 at 720p 3 credits per second; AI Pro adds 1,000 credits per month. [official] — [Flow Help, credits](https://support.google.com/flow/answer/16526234). AI Pro $19.99. [3P] — [costgoat.com](https://costgoat.com/pricing/google-flow)
- Raw prices for Kling Motion Control ($0.126–0.168/s), hosted Wan Animate ($0.08/s at 720p), rented-GPU Wan ($0.02–0.06 per clip), Higgsfield Kling 3.0 5 s 720p (10 credits, about $0.49 on Plus). — [earlier note: cloud_backends_costs.md](../Open%20Generative%20AI%20studio%20feasibility/cloud_backends_costs.md)

### Inferences
Assumed keep rates (assumptions, not measurements):
- **1 in 4 (25%)** and **1 in 3 (33%)** for identity-critical photoreal shots, where a clip is rejected if the face or apparent age changes. Basis: the team's own observation that Veo "often" changes the face, plus the anecdotal drift reports above. No published number supports this.
- **1 in 2 (50%)** for shots where the face is small, turned away or not the subject.

Cost per usable clip = raw price ÷ keep rate.

| Generator (raw price per clip) | 1 in 4 | 1 in 3 | 1 in 2 |
|---|---|---|---|
| Veo 3.1 Lite, Flow AI Pro, 8 s ($0.20) | $0.80 | $0.60 | $0.40 |
| Veo 3.1 Fast, Flow AI Pro, 8 s ($0.40) | $1.60 | $1.20 | $0.80 |
| Omni Flash 1.2, Flow AI Pro, 8 s 720p (24 credits, $0.48) | $1.92 | $1.44 | $0.96 |
| Higgsfield Kling 3.0, 5 s 720p ($0.49) | $1.96 | $1.47 | $0.98 |
| Kling Motion Control, 10 s ($1.26–1.68) | $5.04–6.72 | $3.78–5.04 | $2.52–3.36 |
| Hosted Wan Animate, 10 s 720p ($0.80) | $3.20 | $2.40 | $1.60 |
| Wan Animate on rented GPU ($0.02–0.06) | $0.08–0.24 | $0.06–0.18 | $0.04–0.12 |
| Flow free tier ($0) | $0; about 37 usable clips/month | $0; about 50/month | $0; about 75/month |
| Meta Muse free ($0; not available in Bulgaria) | $0; about 10 usable/week | $0; about 13/week | $0; about 20/week |

- Capacity note for AI Pro: 1,000 monthly credits plus 50 per day is up to about 250 raw Lite clips per month, about 83 usable at 1 in 3.
- Rented-GPU figures exclude operator time and the roughly $7/month storage volume; they also rest on extrapolated timings (see earlier note).
- Worked example for the writer (Veo 3.1 Lite on AI Pro at 1 in 3, $0.60 per usable clip): 5 clips for a 30 s video = $3.00; 10 clips for 60 s = $6.00; 30 clips for 3 minutes = $18.00. Replace the clip counts with the real ones; the multiplication is the whole method.
- The Muse row uses a single user's observation (about 40 clips per weekly quota); treat it as an order of magnitude.

### Gaps
- No measured keep rate for any generator on the team's characters. The three-day test proposed in the earlier identity note is the only way to replace the assumptions.
- Token cost per Muse video and credit cost per Flow image are unpublished.

## 11. Bottom line: which claims hold

### Takeaway
"Free" is true for all of the services; "unlimited" is false or unverified for every one. None of the free services is good enough to replace Veo for photoreal AI-influencer content, and from Bulgaria only the Flow free tier is a legitimate supplement (about 5 extra Lite clips a day).

### Cited Findings
- **"Muse AI gives free unlimited video" — misleading, and not available here.** Meta says free "for most of what people need"; a weekly quota exists; not offered in the EU. — [Meta Newsroom](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/); [note.com noel_ai_lab](https://note.com/noel_ai_lab/n/n49e3614af836?hl=en); [twspace.substack.com](https://twspace.substack.com/p/meta-muse-europe)
- **"Vibes is a free secondary video service" — true as to free; "unlimited" unverified.** Meta sells tiers for "more images and videos". Posts are public. — [Meta Newsroom, Meta One](https://about.fb.com/news/2026/09/introducing-meta-one-subscription-service-more-features-ai/); [Meta Help Center](https://www.meta.com/help/artificial-intelligence/1692468361674368/)
- **"Google Flow / Nano Banana free" — true but capped.** "50 Google Flow credits per day", peak-hour video block. — [Flow Help](https://support.google.com/flow/answer/16526234)
- **"Higgsfield unlimited with Claude" (sponsored) — outdated.** The Unlimited MCP trial ran "until July 31" 2026 for 24 hours per new user; today "every generation through the connector deducts credits". — [Higgsfield blog, 2026-07-28](https://higgsfield.ai/blog/unlimited-mcp); [Higgsfield blog, 2026-10-27](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP)
- **"Coqui TTS is a free voice" — true for the code, misleading for monetised use.** XTTS v2 is "licensed under Coqui Public Model License". — [Hugging Face](https://huggingface.co/coqui/XTTS-v2)
- **"Install it with Pinokio" — works, but "Scripts can run anything".** — [pinokiocomputer/pinokio](https://github.com/pinokiocomputer/pinokio)
- **Identity:** the only evidence on Muse Video says faces drift ("the face changes too much"). — [Atlas Cloud](https://www.atlascloud.ai/blog/tips/meta-muse-video-early-examples); [note.com aivy_lab](https://note.com/aivy_lab/n/nd44569709beb?hl=en)

### Inferences
- Replace Veo? No. Muse Video is the only genuinely new model in the workflow; it is unavailable in Bulgaria, undocumented, API-less, and the anecdotal identity evidence is no better than the team's Veo experience.
- Supplement Veo? Only the Flow free tier, which is the same models the team already pays for. It is worth using the 50 daily credits before paid credits.
- Dance content is untouched by the video's workflow; Kling Motion Control and Wan Animate remain the options.
- Higgsfield through Claude is a convenience layer worth considering only if the team wants an agent to queue Kling Motion Control or Soul jobs; budget it at full credit prices and note the missing spend cap.
- The video's Higgsfield segment is sponsored, and several supporting web sources are affiliate pages; the strongest claims ("unlimited") come from the least reliable sources.

### Gaps
- Meta's AI terms need a manual read before any Meta output is used commercially.
- Everything about Muse and Vibes output specifications (resolution, 9:16, watermark) is unpublished and untested here.
- The identity question can only be settled by the team's own controlled test on its characters.
