PIXAZO IMAGE ENGINE - VERIFIED REFERENCE (official Pixazo docs, read 2026-12-28)
Host https://gateway.pixazo.ai   Auth header: Ocp-Apim-Subscription-Key   (only the Worker sends it)
Async: submit -> HTTP 202 {request_id,status:"QUEUED",polling_url}; poll GET /v2/requests/status/{request_id}; statuses QUEUED, PROCESSING, COMPLETED, FAILED/ERROR.
COMPLETED -> output.media_url (array for FLUX, string for GPT Image) + media_type. Failed-after-queue jobs are not charged. Jobs unfinished after 30 min error out.
Errors: 400 (violations[], not charged), 401, 402 insufficient balance, 429, 500.
MODEL                    ENDPOINT (POST)                                     BODY USED BY THE PROXY                                         PRICE/IMAGE
Draft  FLUX 3.1 Image Fast  /flux-3-1-image-fast/v1/text-to-image         prompt, aspect_ratio "9:16", resolution "1k", output_format jpeg   $0.01575
High   FLUX 3.1 Image 1k    /flux-3-1-image/v1/text-to-image              same, resolution "1k"                                              $0.0315
Ultra  FLUX 3.1 Image 2k    /flux-3-1-image/v1/text-to-image              same, resolution "2k"                                              $0.063
Alt    GPT Image 2.6 Flare  /gpt-image-2-6-flare/v1/text-to-image         prompt, n 1, size "1008x1792", quality "medium", format jpeg       base+prompt charge, e.g. 1024x1024 High ~$0.0588 (not auto-estimated)
FLUX 3.1 REJECTS (400): seed, width/height, negative_prompt, n/count, image_urls on text-to-image. => no negative prompt, no seed. The "no text/watermark" instruction is written inside the prompt.
Not verified / not used: FLUX 3.1 Image Edit request body (reference-image character consistency), legacy Flux Schnell schema, rate limits, media_url expiry.
Free tier: Pixazo advertises some models (Flux 1 Schnell, PixelForge, ...) at $0, but FLUX 3.1 is not stated to be free. No free-credit amount is published. Do not assume free generations. Prices can change - check https://www.pixazo.ai/pricing .
Wording: images are "HDR-look / PBR-inspired" via prompt only. They are ordinary 8-bit raster images; no HDR or PBR data exists.
