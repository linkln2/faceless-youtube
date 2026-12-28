# Cloud AI image/video backends and rented GPUs: cost, API availability and commercial terms (accessed 2026-11-19)

Scope notes that apply to every section:

- All pages were opened on 2026-11-19 unless a different "data date" is stated. Prices are USD list prices as shown. No sign-ups, purchases or API calls were made.
- "Primary" = the vendor's own page. "Secondary" = third-party blog, tracker or search-result summary, and is flagged as such.
- Several vendor pages are JavaScript-rendered and could not be read by the fetch tool (higgsfield.ai/pricing, kling.ai/dev/pricing, BytePlus ModelArk pricing doc, vast.ai live price grid, cloud.google.com Vertex pricing, TikTok support). For those, the numbers below come from the vendor's own blog/docs where possible, otherwise from dated secondary sources.
- Derived numbers (per-clip costs, break-even) are my arithmetic and are labelled "derived".

## Higgsfield (incumbent): tiers, credits, cost per image/video, Soul ID, motion control

### Takeaway
Higgsfield's own October 2026 explainer lists Starter $15/200 credits, Plus $49/1,000 and Ultra $129/3,000, which puts a credit at about $0.043–0.075; a 5 s 720p Kling 3.0 clip costs 10 credits (about $0.49 on Plus) and a Seedance 2.0 5 s 720p clip 30 credits (about $1.47). Higgsfield also has a separate pay-as-you-go API (dollar balance, no subscription), but I found no published credit or dollar price for Motion Control or Soul ID training.

### Cited Findings
- Plans (monthly, "verified in October 2026", published 2026-10-24): Free $0/no credits; Starter $15/200 credits; Plus $49/1,000; Ultra $129/3,000; Team $79/seat/1,000 per seat (2–9 members); Scale $215/seat/2,500 per seat (5–15); Enterprise custom. Annual prices are not listed on that page. — [Higgsfield blog, pricing explained](https://higgsfield.ai/blog/higgsfield-pricing-explained)
- The official pricing page itself renders the plan cards as images only, so tier prices could not be read from it directly. — [higgsfield.ai/pricing](https://higgsfield.ai/pricing)
- Third-party sources give different plan prices (e.g. Starter/Plus/Ultra at $19/$47/$99 billed annually; a "Max" tier at $59/month annual with 1,800 credits), so plan pricing has changed during 2026 or differs by billing period. — [Creatify, Higgsfield pricing 2026](https://creatify.ai/blog/higgsfield-pricing-(2026)-plans-and-what-you-ll-actually-pay); [Luma, Higgsfield pricing](https://lumalabs.ai/news/higgsfield-pricing) (secondary, conflicting)
- Image credit costs: FLUX.2 Pro 1 credit/image; Nano Banana Pro 2 credits/image (4 credits at 4K); FLUX.2 Max 4 credits; Soul 2.0 at 2K about 0.125 credits/image. — [Higgsfield blog, pricing explained](https://higgsfield.ai/blog/higgsfield-pricing-explained)
- Video credit costs: Seedance 2.0 5 s = 30 credits at 720p, 60 at 1080p, 130 at 4K; Seedance 2.5 5 s = 35 credits at 720p, 80 at 1080p; Veo 3 Fast with audio 8 s 720p about 22 credits; Veo 3 with audio 8 s 720p about 58 credits; Wan 2.5 Speak 5 s about 6 credits at 480p and about 20 at 1080p. — [Higgsfield blog, pricing explained](https://higgsfield.ai/blog/higgsfield-pricing-explained)
- Kling 3.0 on Higgsfield: 5 s 720p = 10 credits ($0.49 on Plus), 15 s 720p = 30 credits ($1.47), 5 s 1080p = 12.5 credits ($0.61), 15 s 1080p = 37.5 credits ($1.84) (published 2026-10-19). — [Higgsfield blog, Higgsfield vs Kling](https://higgsfield.ai/blog/higgsfield-vs-kling-2026)
- "Kling 4.0 isn't available on Higgsfield yet" (as of 2026-10-19). — [Higgsfield blog, Higgsfield vs Kling](https://higgsfield.ai/blog/higgsfield-vs-kling-2026)
- Soul ID "trains a persistent character identity from reference photos" that can be reused for images and videos; Motion Control "takes movement from a reference video and applies it to a character". No credit cost is stated for either. — [Higgsfield blog, Higgsfield vs Kling](https://higgsfield.ai/blog/higgsfield-vs-kling-2026)
- Soul ID is reported at about 25 credits per character (a reviewer citing a Higgsfield short-film cost sketch). — [Creatify, Higgsfield AI review 2026](https://creatify.ai/blog/higgsfield-ai-review-(2026)-is-it-worth-it) (secondary)
- "Unlimited" means certain models do not consume credits while the Unlimited toggle is on; Plus and Ultra include a 365-day unlimited model set, others get 7-day windows. — [Higgsfield blog, pricing explained](https://higgsfield.ai/blog/higgsfield-pricing-explained)
- Unused subscription credits do not roll over; credit packs and auto-refill credits expire 90 days after purchase; failed generations are usually refunded, completed ones are not. — [Higgsfield blog, pricing explained](https://higgsfield.ai/blog/higgsfield-pricing-explained)
- Commercial use is included on paid plans including Starter; the page does not state commercial rights for the Free plan. — [Higgsfield blog, pricing explained](https://higgsfield.ai/blog/higgsfield-pricing-explained)
- Higgsfield API: separate self-serve product, Python/TypeScript SDK or REST, asynchronous (request ID then polling or webhook), pay-as-you-go dollar balance with no subscription, funds expire one year after being added, failed requests not charged, 20 concurrent requests on key creation, outputs stored at least 7 days, API output may be used in commercial products, ads and client work (published 2026-09-16). — [Higgsfield blog, API](https://higgsfield.ai/blog/higgsfield-api)
- Higgsfield API starting rates: Soul 2 $0.0032/image; Soul Cinema $0.0032/image; DoP $0.125/generation; Kling 2.5 $0.042/s; Kling 2.6 $0.07/s; Kling 3.0 $0.112/s; Seedance 2.5 $0.0738/s; Seedance 2.0 listed as "$0.9332/s". Veo and Motion Control are not listed. — [Higgsfield blog, API](https://higgsfield.ai/blog/higgsfield-api)
- The API's minimum top-up is $5 and the API balance is separate from plan credits; plan "unlimited" access applies only to web sessions, not API/CLI/MCP. — [Higgsfield help center, What is the Higgsfield API](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api) (read via search summary, not opened directly)

### Inferences
- Effective credit price (derived): Starter $15/200 = $0.075; Plus $49/1,000 = $0.049; Ultra $129/3,000 = $0.043.
- Effective per-unit costs on Plus (derived from the credit tables above): Soul 2.0 image about $0.006; Nano Banana Pro image $0.098; Kling 3.0 8 s 720p about 16 credits = $0.78 (linear from 2 credits/s); Seedance 2.0 8 s 720p about 48 credits = $2.35 (linear from 6 credits/s); Veo 3 Fast 8 s with audio about $1.08; Veo 3 8 s with audio about $2.84. On Ultra multiply by 0.88.
- The API list rate for Kling 3.0 ($0.112/s) equals Kling's own official 1080p no-audio rate (0.8 units x $0.14, see Kling section), so the Higgsfield API is not a discount route for Kling.
- The "$0.9332/s" Seedance 2.0 API rate is about 12x the Seedance 2.5 rate on the same page and far above every other provider; it is probably a 4K rate or an error on the page and should not be used without checking.
- A monthly plan is a fixed cost only if the monthly credits are actually consumed; with no rollover, light months raise the effective cost per clip.

### Gaps
- Credit or dollar cost of Kling Motion Control on Higgsfield: not published on any page I could read.
- Soul ID training cost from a primary source: not found (only the secondary "about 25 credits").
- Whether Soul ID and Motion Control are exposed in the Higgsfield API: the API article does not mention either.
- Annual-billing prices and the current official tier list: the pricing page is image-only for the fetch tool.

## MuAPI (muapi.ai): what it is, operator, pricing, white-label, terms

### Takeaway
MuAPI is a pay-as-you-go aggregator/reseller of third-party generative model APIs (it claims 500+/768 models under one key) operated by Vadoo Internet Services Private Limited (India). Its list prices are at or below upstream list prices (Kling 3.0 is listed at one third of Kling's own API price), but its "competitor price" columns are self-declared estimates that do not match fal's real prices, its terms prohibit nudity/sexually explicit content and deepfakes, credits are non-refundable, and liability is capped at $100.

### Cited Findings
- Operator: "Vadoo Internet Services Private Limited" (copyright 2026), contact support@vadoo.tv. — [MuAPI white-label page](https://muapi.ai/white-label)
- Positioning: one API key for many generative models; the pricing page is titled "Pay Per Generation", reports 768 total models and is paginated in 16 groups. — [MuAPI pricing](https://muapi.ai/pricing)
- Billing: "pay-as-you-go credit system" with no monthly subscription for API access; "Credits never expire"; top-ups via Stripe; minimum top-up not stated. — [MuAPI docs, pricing](https://www.muapi.ai/docs/pricing)
- Automation API exists: a public models/pricing listing endpoint, a per-model estimate-cost endpoint that returns the USD cost without running inference, and per-request cost reporting in responses and headers. — [MuAPI docs, pricing](https://www.muapi.ai/docs/pricing)
- Per-request credit example in the docs: $0.0042 = 1 credit. — [MuAPI docs, pricing](https://www.muapi.ai/docs/pricing)
- Video prices (per generation unless noted): veo3-fast t2v/i2v $0.60; veo3 t2v/i2v $2.50; kling-v2.1-standard-i2v $0.225; kling-v2.1-pro-i2v $0.40; kling-v2.1-master-i2v $0.30; kling-v2.1-master-t2v $1.20; wan2.2-image-to-video $0.30; wan2.2-text-to-video $0.30; wan2.2-5b-fast-t2v $0.016; wan2.2-speech-to-video $0.20; wan2.2-animate $0.35; minimax-hailuo-02-standard-i2v $0.15; runway-act-two-v2v $0.30. — [MuAPI pricing](https://muapi.ai/pricing)
- veo3-fast has dynamic pricing: base $0.40, and the docs' estimate example for an 8 s 720p request is $0.64. flux-dev is $0.025 per call. — [MuAPI docs, pricing](https://www.muapi.ai/docs/pricing)
- Kling 3.0 on MuAPI, per 5 s segment with audio: Standard 720p $0.14; Pro 1080p $0.28; 4K $0.56; Omni Standard 1080p $0.22; Omni Pro 1080p $0.42; Omni 4K $0.84; "Failed generations not charged". Motion control is not on that page. — [MuAPI Kling 3.0 pricing](https://muapi.ai/kling-3-pricing)
- Kling 2.6 Pro Motion Control on MuAPI: "$0.145 per generation" (no per-second rate stated), with claimed fal/Replicate price of $0.190; max duration 10 s in image-orientation mode and 30 s in video-orientation mode; inputs are a character image, a driving video and an orientation setting. — [MuAPI playground, Kling 2.6 Pro Motion Control](https://muapi.ai/playground/kling-v2.6-pro-motion-control)
- A generic "Motion Controls" model is listed at $0.30 per generation (claimed fal/Replicate $0.50). — [MuAPI comparison, Motion Controls](https://muapi.ai/comparison/motion-controls)
- Wan 2.2 Animate on MuAPI: $0.35 per generation, 480p or 720p, animate and replace modes, up to 120 s; claimed fal/Replicate price $0.50. — [MuAPI playground, wan2.2-animate](https://muapi.ai/playground/wan2.2-animate)
- Lip-sync: latent-sync $0.04; creatify-lipsync $0.04; sync-lipsync $0.04; veed-lipsync $0.52 per minute (1-minute minimum). — [MuAPI pricing](https://muapi.ai/pricing)
- Images: Nano Banana Pro $0.12 per generation (claimed fal/Replicate $0.18); the page says competitor prices are estimates. — [MuAPI playground, Nano Banana Pro](https://muapi.ai/playground/nano-banana-pro)
- Images: Seedream 5.0 Pro Edit $0.045 (1K) and $0.09 (2K) plus $0.003 per extra input image; fal listed at $0.0675 (up to 1536x1536) and $0.135 (up to 2048x2048) plus $0.0045 per extra input image. — [MuAPI comparison, Seedream 5.0 Pro Edit](https://muapi.ai/comparison/bytedance-seedream-5.0-pro-edit)
- Images: qwen-image-edit $0.03; qwen-image-edit-plus $0.03; qwen-image-edit-2511 $0.04; qwen-image $0.03; Qwen LoRA text-to-image $0.02. — [MuAPI pricing](https://muapi.ai/pricing)
- MuAPI says Kling 4.0 API access is live on MuAPI. — [MuAPI Kling 4](https://muapi.ai/kling-4) (seen via search result, not opened)
- White-label plans (monthly platform fee, billed separately from the API wallet): Starter $49/month up to 100 end users (Image and Video studios); Growth $149/month up to 1,000 end users; Scale $499/month unlimited end users. Revenue comes from a credit markup multiplier over MuAPI's cost; end-user checkout runs through the customer's own Stripe keys; custom subdomain via CNAME; one white-label instance per account. — [MuAPI docs, white-label](https://muapi.ai/docs/white-label)
- Terms: users own inputs and outputs "subject to these Terms and any third-party model terms"; no guarantee outputs are unique or copyrightable; no separate commercial-use clause. — [MuAPI terms](https://muapi.ai/terms)
- Terms, prohibited content: producing or distributing nudity, pornography, sexually explicit or obscene content; impersonating individuals; non-consensual synthetic media; creating "deepfakes or disinformation"; users must be 18+. — [MuAPI terms](https://muapi.ai/terms)
- Terms, reliability/liability: "We strive to ensure uptime but do not guarantee uninterrupted service"; services "as is"; total liability limited to the amount paid in the past 6 months or $100, whichever is less; no SLA; governed by the laws of India, courts of Bangalore. — [MuAPI terms](https://muapi.ai/terms)
- Refunds: credit purchases (top-ups, bonus, "lifetime" credits) are non-refundable and non-transferable; consumed credits are never refunded; annual subscriptions refundable within 7 days with no significant usage; outages "may be considered" for refund or credit; a chargeback may lead to suspension and revoked credits. — [MuAPI refund policy](https://muapi.ai/refund-policy)
- No independent reviews of MuAPI turned up; search results are almost entirely MuAPI's own comparison pages plus software-directory listings. — [Software Advice listing](https://www.softwareadvice.co.uk/software/640977/Muapi) (listing seen in search results only)

### Inferences
- MuAPI versus direct/other aggregators for the same model (derived from prices in this file):
  - Kling 3.0 Standard 720p: MuAPI $0.028/s versus Kling official API $0.084/s (no audio) and Kie.ai from $0.0755/s. Pro 1080p with audio: MuAPI $0.056/s versus Kling official $0.168/s. MuAPI is about 67% below the model owner's list price.
  - Nano Banana Pro: MuAPI $0.12 versus Google direct $0.134 (1K/2K), fal $0.15, Kie.ai from $0.09.
  - Seedream 5.0 Pro: MuAPI $0.045/$0.09 equals the reported BytePlus official price; fal is 50% higher.
  - Veo 3 Fast 8 s: MuAPI $0.60–0.64 versus fal Veo 3.1 Fast $0.80 (no audio) / $1.20 (audio).
  - Wan 2.2 Animate: MuAPI $0.35 "per generation" versus fal/WaveSpeed $0.08/s at 720p ($0.80 per 10 s) and Kie.ai from $0.03/s ($0.30 per 10 s). If MuAPI's price really is flat regardless of duration it is cheap for long clips; the unit is not explained.
- MuAPI's competitor columns are unreliable: it claims fal charges $0.18 for Nano Banana Pro (fal's page says $0.15) and $0.50 "per generation" for Wan Animate (fal bills $0.08 per second). Do not use MuAPI's comparison tables as evidence of fal/Replicate prices.
- Selling Kling and Veo far below the owner's list price implies volume contracts, non-official upstream channels or loss-leading; combined with a $100 liability cap, no SLA, non-refundable credits and no independent reviews, MuAPI is a price-attractive but unproven dependency. Keep balances small and have a fallback provider.
- The content policy does not ban non-explicit fashion/dance content of fictional adults, but "obscene" is undefined and each upstream model's own filter still applies.
- "Per generation" prices for Kling 2.6 motion control conflict across MuAPI's own pages ($0.145 on the Pro page, $0.45 reported for the Standard page in search results), so motion-control pricing must be confirmed with the estimate-cost endpoint before budgeting.

### Gaps
- MuAPI prices for Veo 3.1 (fast/lite), Seedance 2.x, Wan 2.5/2.6, Flux Kontext/Flux.2, Nano Banana 2 and Kling 3.0 Motion Control: the pricing page only renders the first of 16 groups to a fetcher and I made no API calls, so these were not obtained.
- Whether MuAPI's upstream access is official (licensed reseller) for Kling, Veo and Seedance: not stated anywhere I could read.
- Uptime history, rate limits and concurrency limits: not published.
- Credit expiry is "never" in the docs but is not addressed in the terms or refund policy.

## Google Veo 3.1 / Gemini Omni Flash / Flow

### Takeaway
The Veo 3.1 preview models (standard, Fast, Lite) were shut down on the Gemini API on 2026-10-22; Google's replacement on the Gemini API is Gemini Omni 1.2 Flash at about $0.07 per second at 720p (about $0.56 per 8 s clip) with native audio, 9:16 output and up to 6 reference images. Veo 3.1 Lite/Fast/Quality remain selectable in the Flow app at 10/20/100 credits per 8 s clip (AI Pro: $19.99 for 1,000 credits), but I found no official API for Flow.

### Cited Findings
- Google's video docs list `veo-3.1-generate-preview`, `veo-3.1-fast-generate-preview` and `veo-3.1-lite-generate-preview` as shut down on the Gemini API on October 22, 2026, and recommend migrating to Gemini Omni Flash or to GA models through the Gemini Enterprise Agent Platform. — [Google AI Studio docs, video](https://aistudio.google.com/docs/video)
- Gemini Omni 1.2 Flash (`gemini-omni-1.2-flash`), paid tier only: input $1.50 per 1M tokens (text/image/video); video output $12.00 per 1M tokens; about $0.07/s at 720p (about $0.70 for 10 s), about $0.023/s at 360p, $0.104/s at 1080p with upsampling, $0.209/s at 4K with upsampling. — [Google AI Studio docs, pricing](https://aistudio.google.com/docs/pricing)
- Gemini Omni 1.1 Flash: video output $17.50 per 1M tokens, about $0.10/s; from December 3, 2026 requests route automatically to 1.2 Flash at 1.2 rates. — [Google AI Studio docs, pricing](https://aistudio.google.com/docs/pricing)
- Omni 1.2 Flash capabilities: 3–15 s clips (default 10) with native audio; 16:9 or 9:16; 360p/720p native, 1080p/4K upscaled; up to 6 reference images (up to 3 per character, up to 2 characters); reference videos only for new generation and only short (up to 3 s each); uploaded videos up to 15 s can be edited. — [Google AI Studio docs, Omni](https://aistudio.google.com/docs/omni)
- "All generated videos include SynthID watermarking"; images containing certain recognizable people are unsupported; editing or extending uploaded videos is unavailable in the EEA, Switzerland and the UK. — [Google AI Studio docs, Omni](https://aistudio.google.com/docs/omni)
- Last published Gemini API Veo 3.1 prices before shutdown (read 2026-10-13): Veo 3.1 $0.40/s at 720p and 1080p, $0.60/s at 4K; Veo 3.1 Fast $0.10/s at 720p, $0.12/s at 1080p, $0.30/s at 4K; Veo 3.1 Lite $0.05/s at 720p, $0.08/s at 1080p (no 4K); no free tier. — [BenchLM Veo pricing](https://benchlm.ai/md/media-pricing/veo.md) (secondary, cites Google's pricing page)
- Veo 3.1 Fast was cut from $0.15/s to $0.10/s at 720p from April 7, 2026 when Lite launched. — [The Decoder](https://the-decoder.com/googles-veo-3-1-lite-cuts-video-generation-costs-by-more-than-half/) (secondary)
- Veo 3.1 "ingredients to video": up to 3 reference images of a character, object or scene via the Gemini API. — [Google Developers Blog](https://developers.googleblog.com/en/introducing-veo-3-1-and-new-creative-controls-in-the-gemini-api)
- Enhanced Ingredients to Video and native vertical format rolled out to Flow, the Gemini API, Vertex AI and Google Vids. — [Google blog, Veo 3.1 Ingredients to Video](https://blog.google/innovation-and-ai/technology/ai/veo-3-1-ingredients-to-video/)
- Veo 3.1 Lite reportedly cannot accept reference images and has no 4K. — [The Decoder](https://the-decoder.com/googles-veo-3-1-lite-cuts-video-generation-costs-by-more-than-half/) (secondary, via search summary; third-party pages conflict on Fast/Lite reference support)
- Veo 3.1 Fast is still sold on fal: $0.10/s without audio and $0.15/s with audio at 720p/1080p; $0.30/$0.35 at 4K; tagged "Commercial use". — [fal, Veo 3.1 Fast image-to-video](https://fal.ai/models/fal-ai/veo3.1/fast/image-to-video)
- Flow plans and credits (checked 2026-11-05): Google AI Plus $4.99/month, 200 credits; AI Pro $19.99/month, 1,000 credits; AI Ultra from $99.99/month, 10,000 credits; AI Ultra $199.99/month, 25,000 credits; 50 free Flow credits per day; unused credits do not roll over. — [Sagnik Bhattacharya, Google Veo pricing](https://sagnikbhattacharya.com/blog/google-veo-pricing-ai-plus-pro-ultra) (secondary, cites Google's plan and Flow help pages)
- Flow credit cost per 8 s clip: Veo 3.1 Lite 10 (5 on Ultra); Veo 3.1 Fast 20 (10 on Ultra); Veo 3.1 Quality 100; Gemini Omni Flash 720p 12; Omni Flash 360p draft 6; upscaling to 1080p free on paid plans, 4K 50 credits and Ultra-only. — [Sagnik Bhattacharya, Google Veo pricing](https://sagnikbhattacharya.com/blog/google-veo-pricing-ai-plus-pro-ultra) (secondary)
- Top-up packs of 2,500, 5,000 and 20,000 credits exist but prices are shown only at checkout; retries typically add two or three attempts per usable clip. — [Sagnik Bhattacharya, Google Veo pricing](https://sagnikbhattacharya.com/blog/google-veo-pricing-ai-plus-pro-ultra) (secondary)
- AI credits are only spent when an activity completes (a failed run does not deduct credits) and credits may expire after a period set at acquisition. — [Google One help, AI credits](https://support.google.com/googleone/answer/16287445)

### Inferences
- 8 s clip cost (derived): Omni 1.2 Flash 720p $0.56, 1080p-upscaled $0.83; Veo 3.1 Lite 720p $0.40 / 1080p $0.64; Veo 3.1 Fast 720p $0.80 / 1080p $0.96; Veo 3.1 standard $3.20. Flow on AI Pro ($0.02/credit): Lite $0.20, Fast $0.40, Quality $2.00, Omni Flash $0.24. Flow on AI Ultra $99.99 ($0.01/credit): Lite $0.05, Fast $0.10, Quality $1.00.
- An AI Pro subscription buys at most 100 Lite or 50 Fast clips per month before retries, so Flow is cheap per clip but capped, and it is a manual web tool: every official automation route I found is the Gemini API or Vertex/"Gemini Enterprise Agent Platform", not Flow.
- For a character pipeline, Omni Flash (6 reference images, 9:16, native audio, about $0.07/s) is now the cheapest first-party Google API route with identity references; Veo 3.1 with 3 reference images survives only on Vertex and on resellers such as fal.
- SynthID is embedded in every Google output; that makes automatic "AI-generated" labelling by platforms more likely for this content.
- Neither Omni Flash nor Veo accepts a full-length driving video for motion transfer (reference videos are limited to about 3 s), so Google is not an option for the dance-transfer use case.

### Gaps
- Official Vertex / Gemini Enterprise Agent Platform per-second prices for GA Veo 3.1 models: the Google Cloud pricing page did not render and no primary source was read.
- Whether Flow has any official API: no Google source found that says it does; treated as "no API" on the evidence above.
- Google's commercial-use wording for Gemini API/Flow output and visible-watermark rules by plan: not read from a primary source.
- Whether Omni Flash blocks photoreal fictional adult faces as "recognizable people": not documented.
- Top-up credit prices for Flow: not published.

## Kling AI: versions, Motion Control, official API, third-party prices, terms

### Takeaway
Kling's official API bills in prepaid units at $0.14 list (5,000 units for $700, valid 180 days): Kling 3.0 costs $0.084–0.168 per second and Motion Control costs $0.126/s (standard) or $0.168/s (pro), i.e. about $1.26–1.68 for a 10 s dance transfer. Motion Control is the most directly relevant commercial feature (character image plus driving video, up to 30 s in video-orientation mode) and is also available per-second with no minimum on fal ($0.168/s) and cheaper via Kie.ai (from $0.1135/s).

### Cited Findings
- Official API pricing (read 2026-10-09): unit price $0.14 at list; prepaid package 5,000 units for $700, valid 180 days, no rollover. — [Flexprice pricing index, Kling AI](https://flexprice.io/pricing-index/kling-ai) (secondary; Kling's own page could not be rendered)
- Kling 3.0 units per second: 720p no audio 0.6; 1080p no audio 0.8; 1080p with audio 1.2; 4K (3.0 and 3.0 Omni) 3.0; Kling 3.0 Turbo 0.8 base and 1.0 at 1080p; billed per second rounded to the whole second. — [Flexprice pricing index, Kling AI](https://flexprice.io/pricing-index/kling-ai) (secondary)
- Motion Control units per second: 0.9 (standard) and 1.2 (pro) since March 4, 2026, up from 0.5 and 0.8; Motion Control moved to per-second billing on December 22, 2025. — [Flexprice pricing index, Kling AI](https://flexprice.io/pricing-index/kling-ai) (secondary)
- Timeline: Kling 2.6 launched December 15, 2025 (billed per 5 or 10 s clip); Kling 3.0 and 3.0 Omni February 25, 2026; native 4K April 23, 2026; Kling 3.0 Turbo June 17, 2026; the official API card does not support Kling 4.0. — [Flexprice pricing index, Kling AI](https://flexprice.io/pricing-index/kling-ai) (secondary)
- Kling 4.0 reportedly launched October 15, 2026 with native clips up to 30 s, and the official API was announced as rolling out from October 21, still labelled Preview. — [aireiter, Kling 4 API availability](https://aireiter.com/blog/kling-4-api-availability) (secondary, via search summary)
- The official developer pricing page exists but its content is JavaScript-rendered and could not be read. — [Kling dev pricing](https://kling.ai/dev/pricing)
- fal: Kling v3 Pro Motion Control is $0.168 per second of output; inputs are a character image, a reference video, a prompt and a character-orientation setting; tagged "Commercial use" and "Partner". — [fal, Kling v3 Pro Motion Control](https://fal.ai/models/fal-ai/kling-video/v3/pro/motion-control)
- Motion Control duration limits (Kling 2.6 Pro): 10 s maximum with image orientation, 30 s maximum with video orientation. — [MuAPI playground, Kling 2.6 Pro Motion Control](https://muapi.ai/playground/kling-v2.6-pro-motion-control)
- Kie.ai "from" prices (1 credit about $0.005): Kling 3.0 $0.0755/s; Kling 3.0 Motion Control $0.1135/s; Kling 2.6 Motion Control $0.063/s. — [Kie.ai pricing](https://kie.ai/pricing)
- Consumer app credits for Motion Control: 9 credits/s standard, 12 credits/s professional (Kling 3.0). — [aireiter, Kling Motion Control guide](https://aireiter.com/blog/kling-motion-control-guide) (secondary, via search summary)
- Consumer plans (one tracker): Standard $6.99 first month then $8.80, 660 credits; Pro $25.99 then $32.56, 3,000 credits; Premier $64.99 then $80.96, 8,000; Ultra $127.99 then $159.99, 26,000; subscription credits expire after 31 days. — [Flexprice pricing index, Kling AI](https://flexprice.io/pricing-index/kling-ai) (secondary)
- Consumer plans (Higgsfield's comparison, October 2026): Standard $10/660 credits; Pro $37/3,000; Premier $207/18,000; Ultra+ $619/57,000; native Kling 3.0 on Kling Pro works out to $0.56 per 5 s 720p clip. — [Higgsfield blog, Higgsfield vs Kling](https://higgsfield.ai/blog/higgsfield-vs-kling-2026) (conflicts with the Flexprice figures)
- Commercial terms: free-tier output is watermarked and not for commercial use; paid plans remove the watermark and add commercial rights; one guide notes a licence-back clause (section 4.7) still applies on paid plans. — [HackerNoon commercial-use checklist](https://hackernoon.com/can-you-use-ai-generated-video-commercially-heres-the-checklist-tool-by-tool) (secondary, via search summary)

### Inferences
- Dollar rates (derived, $0.14/unit): Kling 3.0 720p no audio $0.084/s (8 s = $0.67); 1080p no audio $0.112/s (8 s = $0.90); 1080p with audio $0.168/s (8 s = $1.34); Motion Control standard $0.126/s (10 s = $1.26); Motion Control pro $0.168/s (10 s = $1.68).
- Consumer-app Motion Control (derived): on Kling Pro at $32.56/3,000 credits ($0.0109/credit), 12 credits/s is about $0.13/s, so a 10 s pro clip is about $1.30 and a standard one about $0.98; a Pro plan funds roughly 25 ten-second pro clips per month.
- The official API's $700 prepaid entry point with 180-day expiry is a poor fit for a small team; fal or Kie.ai give the same model per second with no minimum, and fal's price equals Kling's list.
- Motion Control is the closest hosted equivalent to Wan Animate for dance transfer, with a 30 s ceiling in video-orientation mode.

### Gaps
- Primary confirmation of Kling's API unit prices, package sizes and any smaller trial package: the official page did not render.
- Official API price and Motion Control support for Kling 4.0: not confirmed.
- Kling's own terms text on output ownership for API output: not read.

## Seedance (ByteDance): versions, references, API access, pricing, face restrictions

### Takeaway
Seedance 2.0 (and now 2.5 / 2.5 Flash) is the strongest multi-reference model (up to 9 images, 3 videos and 3 audio clips per request) and is reachable via BytePlus ModelArk and many resellers, with 720p prices from about $0.11/s (Atlas) to $0.30/s (fal). The official API refuses reference images or videos that contain real human faces, which is a material risk for photoreal fictional characters, and official per-token prices could not be read from a primary page.

### Cited Findings
- Seedance 2.0 launched February 12, 2026; it accepts up to 9 images, up to 3 videos and up to 3 audio clips as references; Seedance 2.5 Flash reference-to-video accepts up to 10 images, 5 videos and 5 audio clips and generates 4–30 s clips with audio at 480p or 720p. — [Atlas Cloud, Seedance pricing breakdown](https://www.atlascloud.ai/blog/seedance-2.0-pricing-full-cost-breakdown-2026) (secondary/vendor)
- BytePlus's product page is headed "Dreamina-seedance-2.5 API Now Fully Available to Clients". — [BytePlus Seedance product page](https://www.byteplus.com/en/product/seedance)
- The BytePlus ModelArk pricing doc (last updated November 19, 2026) links tutorials for the Dreamina Seedance 2.0 series, the Seedance 2.5 series and Seedream 5.5, but its price tables did not render. — [BytePlus ModelArk pricing doc](https://docs.byteplus.com/en/docs/ModelArk/1544106)
- fal Seedance 2.0 reference-to-video, 720p: standard $0.3024/s without video input and $0.1814/s with video input; fast tier $0.2419/s and $0.1452/s; token rates $0.014 per 1,000 tokens without video references and $0.0086016 with; tokens = (height x width x (input_duration + output_duration) x 24) / 1024; duration 4–15 s; up to 9 images, 3 videos (combined 2–15 s) and 3 audio clips, 12 files total; tagged "Commercial use". — [fal, Seedance 2.0 reference-to-video](https://fal.ai/models/bytedance/seedance-2.0/reference-to-video)
- Provider comparison for Seedance 2.0 with audio (list prices checked 2026-08-20), 720p per second: Atlas Cloud $0.112; Segmind $0.151; Apiframe $0.19; EvoLink $0.199; WaveSpeed $0.24; fal $0.303. 1080p per second: Segmind $0.34; Apiframe $0.43; EvoLink $0.496; WaveSpeed $0.60; fal $0.682. Seedance 2.5 on Apiframe: $0.29/s. — [Apiframe, Seedance 2.0 pricing](https://apiframe.ai/models/seedance-2.0/pricing) (secondary/vendor)
- Kie.ai "from" prices: Seedance 2.0 $0.057/s; Seedance 2.0 Fast $0.034/s; Seedance 2.5 $0.085/s; Seedance 2.5 Flash 720p $0.1275/s with video input and $0.205/s without, 480p $0.0575/s and $0.0925/s; video-input requests are billed on input plus output duration. — [Kie.ai pricing](https://kie.ai/pricing)
- Volcengine (China) priced Seedance 2.0 at 46 yuan (about $6.66) per million tokens for pure video generation and 28 yuan with video input. — [CnTechPost, 2026-03-04](https://cntechpost.com/2026/03/04/bytedance-announces-api-pricing-seedance-2-0) (secondary, via search summary)
- A blog reports BytePlus at $4.70 per million tokens for 1080p with video input and $7.70 without, and tells readers to verify on the ModelArk pricing doc. — [PicassoIA blog](https://blog.picassoia.com/seedance-api-pricing-key-byteplus-access-and-docs) (secondary, unverified)
- Real faces: Volcengine docs say "the Seedance 2.0 series does not support directly uploading reference images or videos containing real human faces"; BytePlus docs say "generating videos using real human images is not supported" and recommend platform-provided virtual characters; the approved route is the virtual portrait/asset library (as of April 3, 2026). — [AIVidPipeline, Seedance real human face rules](https://aividpipeline.com/blog/seedance-real-human-face-rules-2026) (secondary, quoting official docs)
- Seedream 5.0 Pro image prices: BytePlus $0.045 at standard resolution and $0.09 at 2K; fal $0.0675 / $0.135 with $0.0045 per additional reference image; Seedream 5.0 Lite on fal $0.035. — [Atlas Cloud, Seedream 5.0 Pro price](https://www.atlascloud.ai/blog/ai-updates/seedream-5-0-pro-price) (secondary, via search summary)

### Inferences
- 8 s Seedance 2.0 clip, image references only (derived): 720p $0.90 (Atlas), $1.21 (Segmind), $1.92 (WaveSpeed), $2.42 (fal standard), $1.94 (fal fast); 1080p $2.72 (Segmind) to $5.46 (fal).
- Derived from fal's token formula, 720p is 1280 x 720 x 24 / 1024 = 21,600 tokens per second and 1080p is 48,600 tokens per second. At Volcengine's 46 yuan (about $6.66) per million tokens that is about $0.14/s at 720p ($1.15 per 8 s) and $0.32/s at 1080p ($2.59 per 8 s); fal's $14 per million tokens is about 2.1x that rate.
- Using Seedance 2.0 as a motion-transfer tool is expensive because the driving video is billed too: a 10 s output with a 10 s reference video at 720p on fal is about 20 s x $0.1814 = $3.63 (derived), and reference video is capped at 15 s combined.
- Kie.ai's "from" figures are the lowest variant (480p and/or video-input rate) and should not be compared directly with 720p prices elsewhere.
- Face screening is the main practical risk: a photoreal AI-generated influencer face can be classified as a "real human face" and rejected, and the sanctioned workaround (platform virtual portraits) does not fit a custom recurring character.

### Gaps
- Official BytePlus ModelArk per-token prices for Seedance 2.0 / 2.0 Fast / 2.5 / 1.5 Pro / 1.0 Pro: page not machine-readable; only unverified secondary figures found.
- Whether AI-generated fictional photoreal faces pass the real-face filter on BytePlus or on fal: no source addresses this.
- BytePlus commercial-use wording for outputs: not read.
- Minimum spend or business verification needed for a BytePlus account: not checked (no sign-up allowed).

## Hosted Wan (Animate and I2V) on fal, Replicate, WaveSpeed, Alibaba Model Studio, Kie.ai, RunPod

### Takeaway
Hosted Wan 2.2 Animate costs $0.08 per second at 720p and $0.04 at 480p on both fal and WaveSpeed ($0.80 / $0.40 per 10 s dance clip), $0.12–0.18/s on Alibaba's own Model Studio and from $0.03/s on Kie.ai. Hosted Wan 2.6 image-to-video is $0.10/s at 720p and $0.15/s at 1080p on both fal and Alibaba, with Alibaba's "flash" variants at $0.025–0.05/s; fal has announced it will remove Wan 2.2 Animate on January 4, 2027.

### Cited Findings
- fal Wan 2.2 14B Animate (move): $0.08 per video second at 720p, $0.06 at 580p, $0.04 at 480p, billed on frames at 16 frames per video second; tagged "Commercial use"; "This model will be removed on January 4, 2027" with a suggested migration to "H3 Max Recast" or another model. — [fal, Wan 2.2 Animate move](https://fal.ai/models/fal-ai/wan/v2.2-14b/animate/move)
- WaveSpeed Wan 2.2 Animate: $0.20 per 5 s at 480p and $0.40 per 5 s at 720p ($0.04/s and $0.08/s), 3 s minimum, billed up to 120 s; animate and replace modes; commercial rights "depend on the model's license". — [WaveSpeed, Wan 2.2 Animate](https://wavespeed.ai/models/wavespeed-ai/wan-2.2/animate)
- Alibaba Model Studio (Singapore): wan2.2-animate-move $0.12/s standard and $0.18/s professional; wan2.2-animate-mix $0.18/s standard and $0.26/s professional; no free quota. — [Alibaba Cloud Model Studio pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing)
- Alibaba Model Studio (Singapore) I2V per second: wan2.2-i2v-flash $0.015 (480p) / $0.036 (720p); wan2.2-i2v-plus $0.02 (480p) / $0.10 (1080p); wan2.5-i2v-preview $0.05 / $0.10 / $0.15 (480p/720p/1080p); wan2.6-i2v $0.10 (720p) / $0.15 (1080p); wan2.6-i2v-flash $0.05 with audio or $0.025 silent at 720p and $0.075 / $0.0375 at 1080p; wan2.7-i2v $0.10 / $0.15; wan3.0-video $0.05 / $0.10 / $0.20 "original" with a limited-time 30% discount; wan3.0-video-prime $0.068 / $0.14 / $0.28. — [Alibaba Cloud Model Studio pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing)
- fal Wan 2.6 image-to-video: $0.10/s at 720p and $0.15/s at 1080p; tagged "Commercial use"; fal's menu also lists "Wan 3.0". — [fal, Wan 2.6 image-to-video](https://fal.ai/models/wan/v2.6/image-to-video)
- Kie.ai "from" prices: Wan 2.2 Animate $0.03/s; Wan 2.6 $0.35 per video. — [Kie.ai pricing](https://kie.ai/pricing)
- RunPod Public Endpoints: Wan 2.2 I2V 720p $0.30 per 5 s ($0.06/s); Wan 2.2 I2V 720p LoRA $0.35 for 5 s and $0.56 for 8 s. — [RunPod guide, ComfyUI Wan 2.2](https://www.runpod.io/articles/guides/comfyui-wan-2-2)
- Replicate hosts wan-video/wan-2.2-animate-animation; the model page shows no per-second price in readable text and states the Wan 2.2 weights are Apache 2.0 licensed with no rights claimed over generated content. — [Replicate, Wan 2.2 Animate](https://replicate.com/wan-video/wan-2.2-animate-animation)
- Wan Animate 2 (released into ComfyUI on August 8, 2026) takes the driving video directly into the transformer without an intermediate motion extractor, adds text-driven viewpoint control and a Lite variant, with weights on Hugging Face; licence, VRAM and timings are not stated. — [ComfyUI blog, Wan Animate 2](https://blog.comfy.org/p/wan-animate-2-is-now-available-in)

### Inferences
- 10 s dance clip (derived): fal or WaveSpeed 720p $0.80, 480p $0.40; Alibaba animate-move $1.20 standard / $1.80 professional; Kie.ai from $0.30.
- 8 s I2V clip (derived): Wan 2.6 720p $0.80, 1080p $1.20 (fal or Alibaba); wan2.6-i2v-flash silent 720p $0.20, with audio $0.40; wan2.2-i2v-flash 720p $0.29; RunPod public endpoint Wan 2.2 720p $0.48–0.56.
- Hosted Wan Animate is roughly half the price of Kling Motion Control per second ($0.08 versus $0.126–0.168) and has no 30 s cap on WaveSpeed (120 s), but fal's planned removal shows hosted open-model endpoints can disappear; the open weights (Apache 2.0) are what make the local/rented-GPU route durable.
- The open-weights ecosystem has moved on (Wan Animate 2, Wan 2.7, Wan 3.0); whether Wan 3.0 weights are open was not checked.

### Gaps
- Replicate's per-second price for Wan 2.2 Animate: not shown in the readable page text.
- Hosted price for Wan Animate 2 on any provider, and its licence: not found.
- fal's "H3 Max Recast" price and capability: not researched.

## Hosted image models with identity/reference support

### Takeaway
Per-image prices for reference-capable models range from about $0.03 (Qwen Image, Nano Banana 2.1, Flux.2 Pro at 1 MP) through $0.045–0.09 (Seedream 5.0 Pro) to $0.134–0.15 (Nano Banana Pro at 1K/2K), with Nano Banana Pro accepting up to 14 input images and Flux.2 Pro up to 9. Image cost is small relative to video: even 1,000 Nano Banana Pro images a month is about $134.

### Cited Findings
- Google direct (paid tier): Gemini 2.5 Flash Image (Nano Banana) $0.039 per image up to 1024x1024 (batch $0.0195), deprecated with shutdown on March 15, 2027; Gemini 3 Pro Image (Nano Banana Pro) $0.134 at 1K/2K and $0.24 at 4K; Nano Banana 2 (Gemini 3.1 Flash Image) $0.045 (0.5K), $0.067 (1K), $0.101 (2K), $0.151 (4K); Nano Banana 2.1 $0.0336 (1K), $0.0504 (2K), $0.113 (4K) with batch at half; Gemini 3.1 Flash Lite Image $0.0336 (1K). — [Google AI Studio docs, pricing](https://aistudio.google.com/docs/pricing)
- fal Nano Banana Pro edit: $0.15 per image, 4K at double rate; up to 14 input images in one composition, character consistency for up to 5 people; commercial use permitted. — [fal, Nano Banana Pro edit](https://fal.ai/models/fal-ai/nano-banana-pro/edit)
- fal FLUX.2 Pro edit: $0.03 for the first output megapixel plus $0.015 per additional megapixel of input and output (1024x1024 = $0.03; 1920x1080 = $0.045); up to 9 reference images, 9 MP total input; tagged "Commercial use". — [fal, FLUX.2 Pro edit](https://fal.ai/models/fal-ai/flux-2-pro/edit)
- Seedream 5.0 Pro Edit: MuAPI $0.045 (1K) / $0.09 (2K) plus $0.003 per extra input image; fal $0.0675 / $0.135 plus $0.0045 per extra input image; no dedicated Replicate endpoint. — [MuAPI comparison, Seedream 5.0 Pro Edit](https://muapi.ai/comparison/bytedance-seedream-5.0-pro-edit)
- Kie.ai "from" prices: Nano Banana Pro $0.09; Nano Banana 2 $0.04; Seedream 4.5 $0.0325; Seedream 5 Flash $0.0162; Flux Kontext $0.025; Flux 2 Pro $0.025; Flux 2 Flex $0.07. — [Kie.ai pricing](https://kie.ai/pricing)
- Alibaba Model Studio (Singapore): qwen-image-3.0 $0.03 (1K and 2K); qwen-image-3.0-pro $0.04 (1K) / $0.075 (2K); qwen-image-2.1-turbo $0.016; wan2.7-image $0.03; wan2.7-image-pro $0.075; wan2.5-i2i-preview (editing) $0.03. — [Alibaba Cloud Model Studio pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing)
- MuAPI: qwen-image-edit $0.03; qwen-image-edit-2511 $0.04; Nano Banana Pro $0.12. — [MuAPI pricing](https://muapi.ai/pricing); [MuAPI playground, Nano Banana Pro](https://muapi.ai/playground/nano-banana-pro)
- Higgsfield: Nano Banana Pro 2 credits (4 at 4K), FLUX.2 Pro 1 credit, Soul 2.0 at 2K about 0.125 credits; Higgsfield API Soul 2 $0.0032 per image. — [Higgsfield blog, pricing explained](https://higgsfield.ai/blog/higgsfield-pricing-explained); [Higgsfield blog, API](https://higgsfield.ai/blog/higgsfield-api)
- FLUX Kontext Pro is about $0.04 per image and Kontext Max about $0.08; Qwen Image Edit is listed at $0.015 and Qwen Image Edit Plus at $0.02 in one price index. — [BudgetPixel AI generation price index](https://budgetpixel.com/data/ai-generation-price-index) (secondary, via search summary; another comparison puts Qwen edit-plus at $0.03)
- GPT Image 2 is billed by tokens ($8 per million image input tokens, $30 per million image output tokens); a 1024x1024 output costs from about $0.006 (low quality) to $0.211 (high quality). — [invideo, AI image model pricing](https://invideo.io/blog/ai-image-model-pricing/) (secondary, via search summary)

### Inferences
- A vertical 1080x1920 frame is 2.07 MP, so a FLUX.2 Pro edit with one 1 MP reference image costs about $0.03 + $0.015 (second output MP) + $0.015 (input MP) = $0.06 on fal (derived; rounding rules may add one more megapixel).
- Cheapest credible identity-capable routes: Nano Banana 2.1 at $0.034 (1K) direct from Google, Qwen Image 3.0 at $0.03 from Alibaba, Seedream 5.0 Pro at $0.045. Nano Banana Pro at $0.134 is about 4x those.
- Kie.ai's page also showed "Seedream 5 Pro from $0.0025/image" and "Veo 3.1 from $0.025/video"; these are implausible as real per-output prices (lowest-variant artefacts) and are excluded from the tables.

### Gaps
- Maximum reference images for Seedream 5.0 Pro, Nano Banana 2/2.1, Qwen Image 3.0 and GPT Image 2: not confirmed from primary pages.
- Primary OpenAI and Black Forest Labs price pages were not opened; those figures are secondary.
- Which of these models refuse or degrade photoreal adult fashion content (swimwear, dance outfits): not tested and not documented.

## Rented GPUs: RunPod and Vast.ai prices, storage, serverless, templates, estimated cost per clip

### Takeaway
A rented 24 GB GPU costs about $0.15–0.22 per hour (RTX 3090 on Vast.ai or RunPod Community Cloud) and $0.34–0.49 for an RTX 4090, so one Wan clip that takes 3–15 minutes costs roughly $0.01–0.06 in pure compute, plus about $7 per month for a 100 GB model volume. No reliable published benchmark for Wan 2.2 Animate on a 3090/4090 was found, so the per-clip figures rest on stated assumptions extrapolated from RunPod's own Wan 2.2 timings.

### Cited Findings
- RunPod pods, per hour (Community Cloud / Secure Cloud): RTX 3090 $0.22 / $0.50; RTX 4090 $0.34 / $0.89; RTX 5090 $0.69 / $1.39; RTX A5000 $0.16 / $0.27; RTX A6000 $0.33 / $0.69; L40S $0.79 / $1.09; A100 PCIe $1.19 / $2.09; A100 SXM $1.39 / $2.19; H100 PCIe $1.99 / $2.89; H100 SXM $2.69 / $4.39. Community Cloud values came from the page's structured data rather than the main table. — [RunPod pricing](https://www.runpod.io/pricing)
- RunPod Serverless, per hour (single listed rate): 24 GB group (RTX 3090 / A5000 / L4) $0.75; RTX 4090 $1.34; RTX 5090 $1.89; A6000/A40 $1.22; L40S $1.89; A100 $2.99; H100 $5.89. — [RunPod pricing](https://www.runpod.io/pricing)
- RunPod storage: container disk $0.10/GB/month; volume disk $0.10/GB/month running and $0.20/GB/month idle; network storage $0.07/GB/month under 1 TB, $0.05 over 1 TB, $0.14 high-performance. — [RunPod pricing](https://www.runpod.io/pricing)
- RunPod Serverless billing: pay per second, from worker start until fully stopped, rounded up to the second; billed phases are cold start (loading models into GPU memory), execution and the idle timeout (default 5 s); pulling the container image while scaled down is not billed; default spend limit $80/hour. — [RunPod docs, serverless pricing](https://docs.runpod.io/serverless/pricing)
- RunPod templates: an official ComfyUI template (CUDA 12.8, ComfyUI-Manager, KJNodes), "One Click - ComfyUI Wan2.1 - Wan 2.2" by HearmemanAI on RunPod Hub, and in-ComfyUI workflow templates for Wan 2.2 14B T2V/I2V, Wan 2.2 Animate and TI2V-5B (page updated 2026-11-12). — [RunPod guide, ComfyUI Wan 2.2](https://www.runpod.io/articles/guides/comfyui-wan-2-2)
- RunPod's GPU guidance: 14B fp8 at 640x640 or 480p fits 24 GB (RTX A5000 at $0.27/h Secure); 14B fp8 at 720p wants 48 GB (L40S at $1.09/h); "Wan 2.2 Animate (practical start)" is 48 GB (L40S or RTX A6000 at $0.69/h). — [RunPod guide, ComfyUI Wan 2.2](https://www.runpod.io/articles/guides/comfyui-wan-2-2)
- RunPod's measured timings on a 24 GB GPU, 640x640, 81 frames (5 s): about 536 s first run and 513 s second run at 20 steps; about 108 s first run and 71 s second run at 4 steps with the Lightning LoRA. The Animate template uses 640x640, 16 fps, 6 steps, CFG 1 and 77-frame segments (about 4.8 s); no Animate timings are given. — [RunPod guide, ComfyUI Wan 2.2](https://www.runpod.io/articles/guides/comfyui-wan-2-2)
- Model storage: full Wan 2.2 setup about 80.5 GB; Animate fp8 set about 28.8 GB; recommended network volume 100 GB (about $7/month); the HearmemanAI template defaults to 300 GB volume plus 300 GB container disk (about $60/month). — [RunPod guide, ComfyUI Wan 2.2](https://www.runpod.io/articles/guides/comfyui-wan-2-2)
- Alibaba's reference script (T2V-A14B, 40 steps, single GPU): 480p 13.1 min on A100 and 5.4 min on H100; 720p 45.6 min on A100 and 17.4 min on H100, peak memory 59.8 GB. — [RunPod guide, ComfyUI Wan 2.2](https://www.runpod.io/articles/guides/comfyui-wan-2-2)
- Independent RTX 4090 measurements: TI2V-5B at 1280x704, 121 frames, 50 steps took 667 s; T2V-A14B Q4_K_M GGUF at 832x480, 81 frames, 20 steps took 516 s with 14.9 GB peak VRAM. — [ComputingForGeeks, run Wan locally](https://computingforgeeks.com/run-wan-video-generation-locally/)
- A GGUF guide reports about 83 s for Wan 2.2 14B Q4_K_M with LightX2V 4-step at 720p, 81 frames on an RTX 4090. — [wan27.org, Wan 2.2 GGUF guide](https://wan27.org/blog/wan-2-2-gguf-guide) (secondary, via search summary; table row partly garbled)
- A previously published claim of 6–8 minutes per Wan 2.2 Animate clip on a 3090/4090 has been withdrawn by its publisher as unsubstantiated. — [Apatero, withdrawal notice](https://apatero.com/blog/wan22-animate-14b-character-animation-guide-2025)
- Vast.ai: prices are set by the market, on-demand is billed per second with no minimum, interruptible instances are "50%+ cheaper", reserved terms give up to 50% off; the live price grid did not render. — [Vast.ai pricing](https://vast.ai/pricing)
- Vast.ai tracked prices (updated 2026-11-19): RTX 3090 minimum $0.151/GPU-h, median about $0.215 (6 configurations); RTX 4090 minimum $0.336, median about $0.485 (12 configurations); RTX 5090 minimum $0.427, median $0.436 (7 configurations). — [ComputePrices, Vast RTX 3090](https://computeprices.com/providers/vast/gpus/rtx3090); [RTX 4090](https://computeprices.com/providers/vast/gpus/rtx4090); [RTX 5090](https://computeprices.com/providers/vast/gpus/rtx5090) (secondary tracker)
- Another tracker (reviewed 2026-11-10) puts the Vast.ai RTX 5090 median at $0.78/GPU-h with hosts at $0.49–1.12, versus $1.19 on RunPod. — [GetDeploying, RTX 5090](https://getdeploying.com/reference/cloud-gpu/nvidia-rtx-5090) (secondary, via search summary; conflicts with ComputePrices)

### Inferences
- Time assumptions used below (my estimates, not measurements): (a) image edit about 45 s on a 24 GB card; (b) 8 s I2V clip "fast" about 3 min (Lightning 4-step at about 640 px: 71–108 s per 81 frames scaled to 129 frames) and "quality" about 15 min (20 steps: 513 s per 81 frames scaled to 129 frames); (c) 10 s Wan 2.2 Animate clip = two 77-frame segments, "fast" about 6 min at 640x640 with 6 steps and "720p" about 15 min (2.25x the pixels). A 3090 is assumed to be in the same class as the 24 GB card RunPod timed.
- Cost per unit on rented GPUs (derived, compute only, no idle time): at $0.22/h (RunPod Community 3090 or Vast median) image $0.003, 8 s video $0.011 fast / $0.055 quality, 10 s dance $0.022 fast / $0.055 at 720p. At $0.34/h (RunPod Community 4090, same durations as an upper bound) $0.004 / $0.017–0.085 / $0.034–0.085. At $0.79/h (L40S, the 48 GB card RunPod suggests for Animate) dance $0.08–0.20. On Serverless at $0.75/h (24 GB) dance $0.075–0.19 plus billed cold starts.
- Real rented cost is higher than compute-only: interactive ComfyUI sessions idle between runs (50% utilisation doubles the per-clip figure), models must be re-downloaded or kept on a paid volume ($7/month for 100 GB), and Community/Vast hosts can be pre-empted or unavailable. Even at 3x overhead a rented-GPU dance clip stays under $0.20, well below every API price above $0.30.
- Serverless suits batch automation (per-second billing, scale to zero) but 14B video models have multi-minute cold starts that are billed, so pods are cheaper for sessions of more than a few clips.

### Gaps
- A measured Wan 2.2 Animate (or Wan Animate 2) time per 5 s clip on an RTX 3090 or 4090 at 720p: no reliable source found; the one widely cited figure was withdrawn.
- Vast.ai prices for A5000, A6000, L40S, A100 and H100, and Vast storage/bandwidth charges: not obtained (live grid did not render).
- RunPod Serverless flex versus active per-second split: the pricing page showed a single hourly figure per GPU.
- RunPod Community Cloud prices were read from structured data, not the visible table; confirm in the console.

## Synthesis tables: cost per image, per 8 s video, per 10 s dance clip, and break-even versus a local RTX 3090

### Takeaway
At list prices a 10 s motion-transfer clip costs about $1.26–1.68 on Kling Motion Control, $0.30–0.80 on hosted Wan Animate and about $0.02–0.06 on a rented or owned 24 GB GPU; a $1,300 local 3090 upgrade pays back in 12 months at about 65–100 Kling-priced dance clips per month or about 140 hosted-Wan-priced clips per month, while at the revised $2,800 capex those thresholds rise to about 140–210 and about 300 per month; in neither case does owning pay back within 12 months against renting the same GPU at $0.22/h. Images alone never justify the hardware (800+ Nano Banana Pro images per month at $1,300, 1,750+ at $2,800, for a 12-month payback).

### Cited Findings
- Table 1 inputs (cost per image) are the cited per-image prices in the image-model and Higgsfield sections: Google direct prices — [Google AI Studio docs, pricing](https://aistudio.google.com/docs/pricing); fal Nano Banana Pro $0.15 — [fal](https://fal.ai/models/fal-ai/nano-banana-pro/edit); FLUX.2 Pro — [fal](https://fal.ai/models/fal-ai/flux-2-pro/edit); Seedream 5.0 Pro and MuAPI — [MuAPI comparison](https://muapi.ai/comparison/bytedance-seedream-5.0-pro-edit); Qwen Image 3.0 — [Alibaba Model Studio pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing); Higgsfield credits — [Higgsfield blog](https://higgsfield.ai/blog/higgsfield-pricing-explained).
- Table 2 inputs (8 s video): Omni Flash $0.07/s — [Google AI Studio docs, pricing](https://aistudio.google.com/docs/pricing); Veo 3.1 Lite/Fast per second — [BenchLM](https://benchlm.ai/md/media-pricing/veo.md); fal Veo 3.1 Fast — [fal](https://fal.ai/models/fal-ai/veo3.1/fast/image-to-video); Flow credits — [Sagnik Bhattacharya](https://sagnikbhattacharya.com/blog/google-veo-pricing-ai-plus-pro-ultra); Kling units — [Flexprice](https://flexprice.io/pricing-index/kling-ai); MuAPI Kling 3.0 — [MuAPI](https://muapi.ai/kling-3-pricing); Seedance — [fal](https://fal.ai/models/bytedance/seedance-2.0/reference-to-video) and [Apiframe](https://apiframe.ai/models/seedance-2.0/pricing); Wan 2.6 — [fal](https://fal.ai/models/wan/v2.6/image-to-video) and [Alibaba](https://www.alibabacloud.com/help/en/model-studio/model-pricing); Higgsfield — [Higgsfield vs Kling](https://higgsfield.ai/blog/higgsfield-vs-kling-2026).
- Table 3 inputs (10 s dance clip): Kling Motion Control units — [Flexprice](https://flexprice.io/pricing-index/kling-ai); fal Kling v3 Pro Motion Control $0.168/s — [fal](https://fal.ai/models/fal-ai/kling-video/v3/pro/motion-control); Kie.ai — [Kie.ai pricing](https://kie.ai/pricing); Wan Animate — [fal](https://fal.ai/models/fal-ai/wan/v2.2-14b/animate/move), [WaveSpeed](https://wavespeed.ai/models/wavespeed-ai/wan-2.2/animate), [Alibaba](https://www.alibabacloud.com/help/en/model-studio/model-pricing), [MuAPI](https://muapi.ai/playground/wan2.2-animate).
- Rented GPU hourly rates used in the tables: RunPod Community RTX 3090 $0.22/h, Secure $0.50/h, Serverless 24 GB $0.75/h — [RunPod pricing](https://www.runpod.io/pricing); Vast.ai RTX 3090 median about $0.215/h — [ComputePrices](https://computeprices.com/providers/vast/gpus/rtx3090).
- Timing basis for all GPU rows: 71–108 s (4-step Lightning) and 513–536 s (20 steps) per 81-frame 640x640 clip on a 24 GB GPU; Animate template 6 steps, 77-frame segments. — [RunPod guide, ComfyUI Wan 2.2](https://www.runpod.io/articles/guides/comfyui-wan-2-2)

### Inferences

All four tables are derived. Assumptions: local capex is shown at $1,300 and at $2,800 (see Table 4 for why; break-even counts scale linearly with capex); EUR 1 = USD 1.10 where a conversion is needed (not sourced); local electricity EUR 0.11 per GPU-hour = $0.121/h (as given in the brief); local/rented generation times as stated in the rented-GPU section (image 45 s; 8 s video 3 min fast or 15 min quality; 10 s dance 6 min fast or 15 min at 720p). Labour, failed takes and quality differences between models are not priced.

Table 1. Cost per image

| Option | Unit price | Notes |
|---|---|---|
| Local RTX 3090 | about $0.0015 | 45 s x $0.121/h electricity |
| Rented 3090 at $0.22/h | about $0.003 | compute only |
| Higgsfield Soul 2.0 (Plus) | about $0.006 | 0.125 credit x $0.049 |
| Higgsfield API Soul 2 | $0.0032 | starting rate |
| Qwen Image 3.0 (Alibaba) / MuAPI qwen-image-edit | $0.03 | |
| Nano Banana 2.1 (Google) | $0.034 (1K) / $0.050 (2K) | batch half price |
| Seedream 5.0 Pro (BytePlus or MuAPI) | $0.045 (1K) / $0.09 (2K) | fal $0.0675 / $0.135 |
| FLUX.2 Pro edit (fal) | about $0.045–0.06 | 2 MP output plus reference megapixels |
| Nano Banana 2 (Google) | $0.067 (1K) / $0.101 (2K) | |
| Higgsfield Nano Banana Pro (Plus) | $0.098 | 2 credits; $0.086 on Ultra, $0.15 on Starter |
| MuAPI Nano Banana Pro | $0.12 | |
| Nano Banana Pro (Google) | $0.134 (1K/2K) / $0.24 (4K) | |
| Nano Banana Pro (fal) | $0.15 | up to 14 input images |

Table 2. Cost per 8 s video (720p unless noted)

| Option | Cost per 8 s | Arithmetic |
|---|---|---|
| Local RTX 3090 | $0.006–0.030 | 3–15 min x $0.121/h |
| Rented 3090 at $0.22/h | $0.011–0.055 | 3–15 min x $0.22/h |
| Flow, AI Ultra, Veo 3.1 Lite / Fast | $0.05 / $0.10 | 5 / 10 credits x $0.01; no API |
| Flow, AI Pro, Veo 3.1 Lite / Fast / Quality | $0.20 / $0.40 / $2.00 | 10 / 20 / 100 credits x $0.02; no API; 1,000 credits per month |
| Alibaba wan2.6-i2v-flash (silent / audio) | $0.20 / $0.40 | $0.025 / $0.05 per s |
| MuAPI Kling 3.0 Standard / Pro 1080p | $0.22 / $0.45 | $0.14 / $0.28 per 5 s |
| Veo 3.1 Lite, Gemini API (shut down 2026-10-22) | $0.40 | $0.05/s |
| RunPod public endpoint Wan 2.2 I2V | $0.48–0.56 | $0.06/s; $0.56 with LoRA |
| Gemini Omni 1.2 Flash | $0.56 ($0.83 at 1080p) | $0.07/s; $0.104/s |
| Higgsfield API Kling 2.6 / Seedance 2.5 | $0.56 / $0.59 | $0.07/s; $0.0738/s |
| MuAPI veo3-fast | $0.60–0.64 | listed price; docs estimate |
| Kie.ai Kling 3.0 | from $0.60 | $0.0755/s lowest variant |
| Kling 3.0 official API, 720p no audio | $0.67 | 0.6 units x $0.14 x 8 |
| Higgsfield Kling 3.0 (Plus / Ultra) | $0.78 / $0.69 | about 16 credits |
| Veo 3.1 Fast (fal, no audio / audio) | $0.80 / $1.20 | $0.10 / $0.15 per s |
| Wan 2.6 I2V (fal or Alibaba) | $0.80 ($1.20 at 1080p) | $0.10/s; $0.15/s |
| Seedance 2.0 (Atlas / Segmind / WaveSpeed) | $0.90 / $1.21 / $1.92 | $0.112 / $0.151 / $0.24 per s |
| Kling 3.0 official API, 1080p no audio / audio | $0.90 / $1.34 | 0.8 / 1.2 units |
| Higgsfield Veo 3 Fast with audio (Plus) | about $1.08 | 22 credits |
| Higgsfield Seedance 2.0 (Plus) | about $2.35 | about 48 credits (linear from 30 per 5 s) |
| Seedance 2.0 (fal standard) | $2.42 | $0.3024/s |
| Veo 3.1 standard (last Gemini API price) | $3.20 | $0.40/s |

Table 3. Cost per roughly 10 s dance motion-transfer clip (character image plus driving video)

| Option | Cost per 10 s | Arithmetic and limits |
|---|---|---|
| Local RTX 3090, Wan 2.2 Animate | $0.012–0.030 | 6–15 min x $0.121/h |
| Rented 3090 at $0.22/h (RunPod Community or Vast median) | $0.022–0.055 | 6–15 min; compute only |
| Rented 3090 at $0.50/h (RunPod Secure) | $0.05–0.125 | |
| RunPod Serverless 24 GB at $0.75/h | $0.075–0.19 | plus billed cold start |
| Rented L40S 48 GB at $0.79/h | $0.08–0.20 | RunPod's suggested class for Animate |
| Kie.ai Wan 2.2 Animate | from $0.30 | $0.03/s lowest variant |
| MuAPI Wan 2.2 Animate | $0.35 | "per generation"; duration basis unclear |
| Wan 2.2 Animate 480p (fal or WaveSpeed) | $0.40 | $0.04/s |
| Kie.ai Kling 2.6 Motion Control | from $0.63 | $0.063/s |
| Wan 2.2 Animate 720p (fal or WaveSpeed) | $0.80 | $0.08/s; fal removes the model 2027-01-04 |
| Kling app, Pro plan, Motion Control std / pro | about $0.98 / $1.30 | 9 / 12 credits per s x $0.0109 |
| Kie.ai Kling 3.0 Motion Control | from $1.14 | $0.1135/s |
| Alibaba wan2.2-animate-move std / pro | $1.20 / $1.80 | $0.12 / $0.18 per s |
| Kling Motion Control official API, standard | $1.26 | 0.9 units x $0.14 x 10 |
| Kling Motion Control pro (official API or fal) | $1.68 | 1.2 units x $0.14 x 10; $0.168/s on fal |
| Seedance 2.0 with 10 s reference video (fal) | about $3.63 | 20 billed s x $0.1814 |
| Higgsfield Motion Control | unknown | no published credit cost |
| Google Veo / Omni Flash | not applicable | reference video limited to about 3 s |

Table 4. Break-even for a local RTX 3090 upgrade at two capex levels

Two capex cases are shown because the hardware estimate changed during the project: $1,300 (close to the brief's original EUR 1,300 figure taken at face value in USD; at the assumed EUR 1 = USD 1.10 that would be $1,430, so multiply the $1,300 columns by 1.10) and $2,800 (mid-point of the $2,400-3,250 full-upgrade range reported by the hardware researcher; that figure is not sourced in this file). Every count scales linearly with capex: for any other capex C, multiply the $1,300 columns by C / 1,300.

Formula: units to break even = capex / (cloud price per unit - local electricity per unit); per month = units / 12 or / 24. Local electricity per unit uses the slow assumptions ($0.03 per dance clip, $0.03 per 8 s video, $0.002 per image), which is conservative for local.

| Replaced cloud option | Cloud price | Saving per unit | $1,300: units | $1,300: per month, 12 / 24 mo | $2,800: units | $2,800: per month, 12 / 24 mo |
|---|---|---|---|---|---|---|
| Dance: Kling Motion Control pro (fal / official) | $1.68 | $1.65 | 788 | 66 / 33 | 1,697 | 141 / 71 |
| Dance: Kling Motion Control standard (official) | $1.26 | $1.23 | 1,057 | 88 / 44 | 2,276 | 190 / 95 |
| Dance: Kie.ai Kling 3.0 Motion Control | $1.135 | $1.105 | 1,176 | 98 / 49 | 2,534 | 211 / 106 |
| Dance: Wan 2.2 Animate 720p (fal / WaveSpeed) | $0.80 | $0.77 | 1,688 | 141 / 70 | 3,636 | 303 / 152 |
| Dance: Kie.ai Kling 2.6 Motion Control | $0.63 | $0.60 | 2,167 | 181 / 90 | 4,667 | 389 / 194 |
| Dance: Wan 2.2 Animate 480p (fal / WaveSpeed) | $0.40 | $0.37 | 3,514 | 293 / 146 | 7,568 | 631 / 315 |
| Dance: Kie.ai Wan 2.2 Animate | $0.30 | $0.27 | 4,815 | 401 / 201 | 10,370 | 864 / 432 |
| Video 8 s: Seedance 2.0 (fal) | $2.42 | $2.39 | 544 | 45 / 23 | 1,172 | 98 / 49 |
| Video 8 s: Kling 3.0 1080p with audio (official) | $1.34 | $1.31 | 992 | 83 / 41 | 2,137 | 178 / 89 |
| Video 8 s: Higgsfield Veo 3 Fast (Plus) | $1.08 | $1.05 | 1,238 | 103 / 52 | 2,667 | 222 / 111 |
| Video 8 s: Seedance 2.0 (Atlas) | $0.90 | $0.87 | 1,494 | 125 / 62 | 3,218 | 268 / 134 |
| Video 8 s: Veo 3.1 Fast / Wan 2.6 720p | $0.80 | $0.77 | 1,688 | 141 / 70 | 3,636 | 303 / 152 |
| Video 8 s: Higgsfield Kling 3.0 (Plus) | $0.78 | $0.75 | 1,733 | 144 / 72 | 3,733 | 311 / 156 |
| Video 8 s: Kling 3.0 720p no audio (official) | $0.67 | $0.64 | 2,031 | 169 / 85 | 4,375 | 365 / 182 |
| Video 8 s: Gemini Omni 1.2 Flash 720p | $0.56 | $0.53 | 2,453 | 204 / 102 | 5,283 | 440 / 220 |
| Video 8 s: Veo 3.1 Lite (last API price) | $0.40 | $0.37 | 3,514 | 293 / 146 | 7,568 | 631 / 315 |
| Video 8 s: MuAPI Kling 3.0 Standard | $0.224 | $0.194 | 6,701 | 558 / 279 | 14,433 | 1,203 / 601 |
| Video 8 s: Flow AI Pro Veo 3.1 Lite / Wan 2.6 flash silent | $0.20 | $0.17 | 7,647 | 637 / 319 | 16,471 | 1,373 / 686 |
| Image: Nano Banana Pro (fal) | $0.15 | $0.148 | 8,784 | 732 / 366 | 18,919 | 1,577 / 788 |
| Image: Nano Banana Pro (Google) | $0.134 | $0.132 | 9,848 | 821 / 410 | 21,212 | 1,768 / 884 |
| Image: Nano Banana Pro (MuAPI) | $0.12 | $0.118 | 11,017 | 918 / 459 | 23,729 | 1,977 / 989 |
| Image: Higgsfield Nano Banana Pro (Plus) | $0.098 | $0.096 | 13,542 | 1,128 / 564 | 29,167 | 2,431 / 1,215 |
| Image: Nano Banana 2 1K (Google) | $0.067 | $0.065 | 20,000 | 1,667 / 833 | 43,077 | 3,590 / 1,795 |
| Image: Seedream 5.0 Pro 1K | $0.045 | $0.043 | 30,233 | 2,519 / 1,260 | 65,116 | 5,426 / 2,713 |
| Image: Qwen Image 3.0 / Nano Banana 2.1 | about $0.032 | $0.030 | 43,333 | 3,611 / 1,806 | 93,333 | 7,778 / 3,889 |

Break-even against renting the same class of GPU, in GPU-hours: hours = capex / (rental $/h - $0.121 electricity). A month has about 730 hours, so any monthly figure above 730 cannot be reached.

| Rental option | $/h | Saving per GPU-hour | $1,300: hours | $1,300: h/month, 12 / 24 mo | $2,800: hours | $2,800: h/month, 12 / 24 mo |
|---|---|---|---|---|---|---|
| RunPod Community RTX 3090 | $0.22 | $0.099 | 13,131 | 1,094 (impossible) / 547 | 28,283 | 2,357 (impossible) / 1,178 (impossible) |
| Vast.ai RTX 3090 median | $0.215 | $0.094 | 13,830 | 1,152 (impossible) / 576 | 29,787 | 2,482 (impossible) / 1,241 (impossible) |
| RunPod Community RTX 4090 | $0.34 | $0.219 | 5,936 | 495 / 247 | 12,785 | 1,065 (impossible) / 533 |
| RunPod Secure RTX 3090 | $0.50 | $0.379 | 3,430 | 286 / 143 | 7,388 | 616 / 308 |
| RunPod Serverless 24 GB | $0.75 | $0.629 | 2,067 | 172 / 86 | 4,452 | 371 / 185 |

Adding the $7/month 100 GB network volume to the rental side changes little. Against the RunPod Community 3090: at $1,300, ($1,300 - $84) / $0.099 = 12,283 h over 12 months (1,024 h/month, impossible) and ($1,300 - $168) / $0.099 = 11,434 h over 24 months (476 h/month, about 16 h per day); at $2,800, 27,434 h (2,286 h/month) and 26,586 h (1,108 h/month), both impossible.

Worked monthly mixes (derived):
- Premium-API mix: 60 dance clips on Kling Motion Control pro ($100.80) + 60 eight-second clips on Kling 3.0 720p ($40.20) + 300 Nano Banana Pro images ($40.20) = $181.20 per month in the cloud versus about $4.20 local electricity (60 x $0.03 + 60 x $0.03 + 300 x $0.002). Saving about $177 per month; payback 7.3 months at $1,300 and 15.8 months at $2,800.
- Cheapest-API mix at the same volume: Wan Animate 720p ($48) + wan2.6-i2v-flash silent ($12) + Seedream 5.0 Pro ($13.50) = $73.50 per month; saving about $69.30; payback 18.8 months at $1,300 and 40.4 months at $2,800.
- Replacing a Higgsfield subscription outright: Ultra $129/month, saving $125, gives payback of 10.4 months at $1,300 and 22.4 months at $2,800; Plus $49/month, saving $45, gives 28.9 months and 62.2 months.
- The same premium-API volume on a rented 3090: (60 x 15 min + 60 x 15 min + 300 x 45 s) = 33.75 GPU-hours, about $7.40 at $0.22/h plus $7 storage, about $14.40 per month. Renting captures about 92% of the saving with no capex; owning saves only a further $10.20 per month over renting at this volume, which is a payback of 127 months at $1,300 and 275 months at $2,800.

Reading of the tables:
- At $1,300 capex, local hardware is justified by cost only if it replaces premium per-second APIs (Kling Motion Control, Seedance, Veo/Kling at 1080p) at roughly 45-170 clips per month for a 12-month payback, or a $129/month-class subscription. Against cheap hosted open models it needs about 140-640 clips per month.
- At $2,800 capex every threshold is 2.15x higher: about 140-210 Kling-Motion-Control-priced dance clips per month for a 12-month payback (70-106 for 24 months), about 300 hosted-Wan-Animate-720p clips per month (150 for 24 months), and a $129/month subscription takes 22 months to pay back.
- Against renting an identical GPU at about $0.22/h, owning does not pay back within 12 months at any utilisation in either case; over 24 months it needs about 18 h per day at $1,300 and is impossible at $2,800. Renting only loses to owning against the dearer rental tiers (Secure Cloud at $0.50/h, Serverless at $0.75/h) and then only at sustained use: 86-286 GPU-hours per month at $1,300 and 185-616 at $2,800, depending on tier and payback period.
- Retries shift the balance toward flat-cost compute: at 2-3 attempts per usable clip, API cost per usable clip doubles or triples while local/rented cost stays negligible.
- The economic case for owning rather than renting therefore rests on non-price factors (always-on availability, no cold starts or host pre-emption, no upload of character assets, no content filters, resale value of the card), not on per-clip cost. At $2,800 the cost-minimising order is: rented community GPU, then cheap hosted open models, then owned hardware, then premium APIs.
- Quality is not equal across rows: Kling 3.0 Motion Control and Seedance 2.x are stronger than Wan 2.2 Animate at 640-720p; the tables price like-for-like duration, not like-for-like quality.

### Gaps
- All local and rented per-clip costs depend on unmeasured Wan 2.2 Animate timings on a 3090; a one-hour rented-GPU test (about $0.25) would replace the assumptions with measurements.
- EUR/USD rate was assumed at 1.10, not sourced.
- The $2,800 capex case uses the mid-point of the $2,400-3,250 range reported by the hardware researcher; that range is not verified or sourced in this file, and the break-even at the range ends is 0.86x and 1.16x the $2,800 columns.
- Higgsfield Motion Control cannot be placed in Table 3 (no published cost).
- Hardware price, resale value, PSU/cooling and actual wall-power draw are being verified by another researcher and are not included beyond the two capex cases and the brief's EUR 0.10–0.12 per GPU-hour.

## Official automation APIs and commercial-use terms (cross-option summary)

### Takeaway
Every option except Google Flow and the Kling/Higgsfield consumer web apps has an official programmatic route; commercial use is explicitly allowed on Higgsfield paid plans and its API, on fal's "Commercial use"-tagged endpoints and on Wan's Apache 2.0 weights, while MuAPI passes rights through "subject to third-party model terms" and prohibits sexually explicit content and deepfakes.

### Cited Findings
- Higgsfield: official API with SDKs and REST, separate dollar balance; API output may be used in commercial products, ads and client work; paid web plans include commercial use. — [Higgsfield blog, API](https://higgsfield.ai/blog/higgsfield-api); [Higgsfield blog, pricing explained](https://higgsfield.ai/blog/higgsfield-pricing-explained)
- MuAPI: official REST API with public pricing and estimate-cost endpoints; users own outputs subject to the terms and third-party model terms; nudity/sexually explicit content, impersonation and deepfakes prohibited; liability capped at $100 or 6 months of fees. — [MuAPI docs, pricing](https://www.muapi.ai/docs/pricing); [MuAPI terms](https://muapi.ai/terms)
- Google: the Gemini API (Omni Flash; Veo 3.1 previews shut down 2026-10-22) and the Gemini Enterprise Agent Platform are the programmatic routes; all generated videos carry SynthID. — [Google AI Studio docs, video](https://aistudio.google.com/docs/video); [Google AI Studio docs, Omni](https://aistudio.google.com/docs/omni)
- Kling: official developer API sold as prepaid unit packages; Kling Motion Control is also exposed on fal with "Commercial use" and "Partner" tags. — [Flexprice pricing index, Kling AI](https://flexprice.io/pricing-index/kling-ai) (secondary); [fal, Kling v3 Pro Motion Control](https://fal.ai/models/fal-ai/kling-video/v3/pro/motion-control)
- Seedance: API via BytePlus ModelArk (Seedance 2.5 "fully available to clients") and resellers; fal's Seedance 2.0 endpoint is tagged "Commercial use". — [BytePlus Seedance product page](https://www.byteplus.com/en/product/seedance); [fal, Seedance 2.0](https://fal.ai/models/bytedance/seedance-2.0/reference-to-video)
- Wan: open weights under Apache 2.0, with the project claiming no rights over generated content; hosted on fal (tagged "Commercial use"), WaveSpeed (rights "depend on the model's license"), Alibaba Model Studio and Replicate. — [Replicate, Wan 2.2 Animate](https://replicate.com/wan-video/wan-2.2-animate-animation); [fal, Wan 2.2 Animate move](https://fal.ai/models/fal-ai/wan/v2.2-14b/animate/move); [WaveSpeed, Wan 2.2 Animate](https://wavespeed.ai/models/wavespeed-ai/wan-2.2/animate)
- RunPod: pods and per-second Serverless endpoints with ready ComfyUI and Wan 2.2 templates. — [RunPod guide, ComfyUI Wan 2.2](https://www.runpod.io/articles/guides/comfyui-wan-2-2); [RunPod docs, serverless pricing](https://docs.runpod.io/serverless/pricing)

### Inferences
- API availability at a glance: Higgsfield yes (separate API product; Soul ID and Motion Control exposure unconfirmed); MuAPI yes; Gemini API yes (Omni Flash); Flow no official API found; Kling yes ($700 prepaid entry) or via fal/Kie.ai with no minimum; Seedance yes (BytePlus or resellers); hosted Wan yes (fal, WaveSpeed, Alibaba, Replicate, Kie.ai); RunPod/Vast yes (self-hosted ComfyUI API on a pod or serverless worker).
- For a fictional-character pipeline, the fewest contractual unknowns are with open-weight Wan on owned or rented GPUs (Apache 2.0, no provider content filter) and with first-party paid APIs; aggregators add a second set of terms plus the upstream model's terms.
- "Commercial use" tags on fal and paid-plan rights on Higgsfield/Kling grant a licence to use outputs; none of the sources promises that outputs are copyrightable, and MuAPI explicitly disclaims it.

### Gaps
- Primary terms-of-service text for Kling, BytePlus, Google (Gemini API additional terms), fal, WaveSpeed and Kie.ai was not read in full; statements above come from product pages, vendor blogs or secondary summaries.
- No provider's policy on synthetic-influencer personas specifically (as opposed to real-person likeness) was found.

## Platform-policy note: AI-generated realistic people on YouTube, TikTok and Meta

### Takeaway
All three platforms require disclosure of realistic synthetic video, and photoreal AI-influencer footage falls inside that requirement; platforms also auto-label using C2PA metadata and their own detection, so undisclosed uploads risk labels, penalties or removal rather than going unnoticed.

### Cited Findings
- YouTube: creators must disclose content that seems realistic and is fully or partially AI-generated or meaningfully altered, via the "AI use" attribute in YouTube Studio; realistic scenes that never happened require disclosure, while clearly unrealistic or animated content and minor edits do not; labels may appear on the video player for photorealistic AI content; YouTube may add labels automatically for content with C2PA metadata or content its systems detect; repeated non-disclosure can lead to a manually applied label, penalties, content removal or loss of Partner Program eligibility; disclosure alone does not limit reach or monetization. — [YouTube Help, disclosing altered or synthetic content](https://support.google.com/youtube/answer/14328491)
- Meta: on Facebook, Instagram and Threads, Meta "may require an AI label when content has photorealistic video or realistic-sounding audio that was digitally created, modified or altered, including with AI"; the requirement does not apply to images; there may be penalties for not labelling. — [Meta Help, identifying AI content on Meta products](https://www.meta.com/help/artificial-intelligence/1783222608822690/) (read via search summary)
- TikTok: creators and brands must label AI-generated content that depicts realistic people or scenes, using TikTok's AI-generated content label or their own disclaimer, and TikTok, Meta and YouTube all auto-detect AI content through C2PA Content Credentials. — [Billo, platform AI labeling in 2026](https://billo.app/blog/ai-labeling/) (secondary, via search summary; TikTok's own support page did not render)
- YouTube reportedly switched on automatic detection and labelling of AI videos on May 27, 2026, with the label shown as an overlay on Shorts for photorealistic content. — [Music Business Worldwide](https://www.musicbusinessworldwide.com/youtube-will-now-automatically-detect-and-label-ai-videos/) (secondary, via search summary)
- One source says Instagram has required an "AI-generated profile" label since August 31, 2026; this was not corroborated. — [Wersm, Instagram AI disclosure rules](https://wersm.com/instagram-ai-disclosure-rules-brands-creators/) (secondary, unverified, attribution via search summary)

### Inferences
- A photoreal fictional adult dancing in a realistic setting is "a realistic scene that never happened", so the YouTube "AI use" disclosure and the Meta and TikTok AI labels should be applied on every upload as a default workflow step.
- Outputs from Google models carry SynthID and many commercial generators attach C2PA metadata, so platform auto-labelling is likely regardless of the creator's choice; locally generated Wan output carries neither by default, which makes self-disclosure the only safeguard against a later non-disclosure penalty.
- Motion transfer from a real dancer's video raises a separate likeness/copyright question about the driving clip (the source performer and the choreography); none of the pages read addresses it.

### Gaps
- TikTok's official AI-generated content policy text and its penalties: the support page did not render; only secondary coverage was read.
- Meta's Transparency Center policy text and the Instagram "AI-generated profile" requirement: not verified from a primary page.
- EU AI Act transparency obligations for deployers of synthetic media and any monetization-specific rules for AI persona accounts: not researched.
