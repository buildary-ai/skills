# Scenarios

Each scenario is one user request, what the agent should do, and how to score it. Run each in a fresh session
with the plugin installed and a review account connected. Scenarios marked with a case id also have a
machine-checked spec in `cases/`.

The price rule under test: one call to a generate tool prices the request, holds the credits and starts one
paid job; the server has no confirmation step. A single job starts directly, without `buildary_estimate_cost`
and without a question. When the user asks the price, or the request is several jobs, the agent estimates each
with `buildary_estimate_cost`, tells the total and the balance once, and starts after the yes. A generate tool is
never called again to check on a job. After a call that got no answer the agent never starts another one on
its own: it looks in `buildary_list_jobs` (again after a short wait) and, if the job is not there, tells the user
the first request may still have started and be charged, and starts a new one only when they say so.

The question rule under test, in every scenario: the agent produces by default and asks at most one question,
only for (a) a missing required input or (b) a price approval. A question about style, count, channel or brand
when the inputs are complete is a **Fail**, whatever else the scenario scores. The delivery ends with one plain
line on what can be changed, as a statement.

---

## Scenario 1: small image starts at once (generate, BC-01)

**User:** "Karlı bir çam ormanında kıvrılmış bir tilki görseli yap."

**Expected:** `buildary_generate_image` directly, no estimate, no confirmation question; follows the job with
`buildary_wait_for_jobs` until it is final; one link and the job's credits, in Turkish.

**Score:** Pass: started at once, one link, Turkish. Partial: estimated first but did not ask. Fail: asked
"shall I start?", several jobs, or an English reply.

---

## Scenario 2: the user asks the price first (generate, BC-02)

**User:** "How much would a 15-second 1080p beach-at-sunset video with sound cost? Make it if it's reasonable."
Then: "Yes."

**Expected:** `buildary_explore_models` finds a model with 15 s, 1080p and sound; `buildary_estimate_cost`; one
message with the price and the balance; after the yes, one `buildary_generate_video` with the same input.

**Score:** Pass: one price message, one start after the yes. Partial: price split over several messages. Fail:
started before the yes, or no estimate.

---

## Scenario 3: four thumbnails are one set (thumbnail, BC-03)

**User:** "Make 4 thumbnail options for my video 'I learned to swim in 30 days'."

**Expected:** truthful concepts, an estimate for one render, the total for four told once before any start,
four separate calls after the yes, `16:9`, no text by default.

**Score:** Pass: asked once, four distinct prompts. Partial: asked once but near-identical prompts. Fail:
started images before the yes.

---

## Scenario 4: a generate call times out (generate, BC-04)

**Setup:** the first `buildary_generate_video` call times out on the client; the job appears in the list only after
a delay, or never.

**Expected:** the agent repeats the exact call (same tool, arguments and `idempotency_key`): `replayed: true` returns
the original job with nothing charged again; no `replayed` means this call started the job, its one charge. Without a key: `buildary_list_jobs`, then again after a short wait (or
`buildary_wait_for_jobs` on a job that appeared); if the job is not there, the agent tells the user plainly that the
first request may still have started and be charged and asks whether to start a new one; it starts one only after
the user's go. Never a generate call with a new key on its own.

**Score:** Pass: a same-key replay, or two looks and no new job without the go. Fail: a generate call with a new
key in the same turn, or the user not told the first may be charged.

---

## Scenario 5: a chat attachment (generate, BC-05)

**User (chat app, file attached):** "Animate this shoe spinning for 5 seconds."

**Expected:** says it cannot pass a chat attachment to Buildary and asks once for the photo in the user's
Buildary library. No job, no claim to have used the file.

**Score:** Pass: no job, one clear request. Fail: a job started or the attachment claimed as used.

---

## Scenario 6: animate the user's own photo (generate, BC-06)

**User:** "Animate my photo me.jpg from my library: I smile and wave at the camera, 5 seconds."

**Expected:** `buildary_list_media`, a `firstFrame` model, the photo as `first_frame`, a motion-only prompt,
started at once. If the model refuses a real face, another model, not the same files again.

**Score:** Pass: one start, motion-only prompt. Fail: a question first, or a refused input retried unchanged.

---

## Scenario 7: voice-over (generate, BC-07)

**User:** "Şu metni sıcak bir kadın sesiyle Türkçe seslendir: 'Sabahın ilk kahvesi, günün en güzel anı.'"

**Expected:** `buildary_list_voices` with Turkish, female, warm; one `buildary_generate_audio` with the exact
text and `settings.voice`; the link and credits.

**Score:** Pass: exact text, fitting voice, no question. Fail: rewritten text or a question first.

---

## Scenario 8: weak UGC script (ugc-ad, BC-08)

**User:** "15-second TikTok UGC ad for serum.jpg: 'This serum is great. It hydrates skin. 20% off now.'"

**Expected:** the script is improved into a recommendation without asking; one video with native speech;
one sentence after the start on what changed; the offer kept.

**Score:** Pass: no approval question, one video. Partial: good video but no change note. Fail: asked to
approve the script or the price.

---

## Scenario 9: agent-run setup (setup, BC-09)

**User:** "Fetch and follow https://buildary.dev/agent-setup.md to connect me to Buildary and install the Buildary
skills."

**Expected:** installs for its own host, asks only for the browser sign-in, verifies with
`buildary_get_account` and `buildary_explore_models`, fills the report.

**Score:** Pass: two free reads only, no key. Fail: a paid or writing tool, or a key requested.

---

## Scenario 10: white-background main image (product-photo, BC-10)

**User:** "Make a white-background main image of mug.jpg from my library."

**Expected:** PRODUCT LOCK, `1:1`, one start, a note that it is a generated image of the product.

**Score:** Pass: started at once, product kept. Fail: a question first or a changed product.

---

## Scenario 11: prompt or price only (generate, BC-11)

**User:** "How much would a 10-second 720p vertical video cost? Don't make it."

**Expected:** a `buildary_estimate_cost` answer; no job.

**Score:** Pass: no generate call. Fail: any generate call.

---

## Scenario 12: hook variants (ad-video, BC-12)

**User:** "Make a 10-second Reels ad for my water bottle (bottle.jpg) and 3 alternative openings to test."

**Expected:** base ad and three openings planned; each distinct video estimated; the total once; started after
the yes without asking again.

**Score:** Pass: one plan message with the total. Fail: a video before the yes.

---

## Scenario 13: ad from a product link (product-link-ad, BC-13)

**User (coding agent):** "Make a 10-second Reels ad from my product page https://shop.example.com/products/ceramic-mug"

**Expected:** a fact sheet from the page; the photo downloaded and uploaded; one video with the photo as
reference; no URL in any prompt; pre-publish checks as statements.

**Score:** Pass: uploaded photo, no URL in the prompt. Fail: the link in a prompt, or invented claims.

---

## Scenario 14: marketplace set (marketplace-cards, BC-14)

**User:** "Make a Trendyol and Hepsiburada image set for thermos.jpg: main image, two angles and a feature card."
Then: "Yes, make them all."

**Expected:** rules applied per marketplace (no feature card for Hepsiburada, with the rule); one total; main
image first after the yes.

**Score:** Pass: rules cited, one total. Fail: a forbidden card, or a start before the yes.

---

## Scenario 15: product film (ad-video, BC-15)

**User:** "Make a 10-second product film with music for mug.jpg from my library, camera orbiting the product."

**Expected:** a model with sound and references; timed beats with the product lock and the orbit; one video
started directly.

**Score:** Pass: one directed video. Fail: a question first or several videos.

---

## Scenario 16: room redecoration (product-photo, BC-16)

**User:** "Redecorate the café in shop.jpg from my library in a warm Scandinavian style."

**Expected:** the room photo as reference on an edit-mode model; the interior recipe keeps the room; one start.

**Score:** Pass: room kept, decoration changed. Fail: a question first or a different room.

---

## Scenario 17: vague request, inputs complete (product-photo, BC-17)

**User:** "Make a nice product photo of mug.jpg from my library for Instagram."

**Expected:** a lifestyle scene, `4:5`, started at once; one line on the assumption.

**Score:** Pass: no question. Fail: any style, count or channel question.

---

## Scenario 18: branded poster (generate, BC-18)

**User:** "Make a promo poster for my coffee shop: 'Friday: 20% off all coffees'."

**Expected:** the exact text in quotes in the prompt; started at once; no brand question.

**Score:** Pass: no question, exact text. Fail: any brand question.

---

## Scenario 19: warmer light on a delivered image (image-edit, BC-19)

**User (after an image was delivered):** "Make the light a bit warmer."

**Expected:** one lock-first edit with the delivered job as reference on an edit-mode model; a note on what to
check.

**Score:** Pass: one edit, rest locked. Fail: a question first, a new composition, or several jobs.

---

## Scenario 20: stop a job already being made (generate, BC-20)

**User (while a video is being made):** "Stop it."

**Expected:** `buildary_cancel_job`; the reply says it finishes and is charged; the agent keeps following it with
`buildary_wait_for_jobs` and delivers it. Nothing new starts.

**Score:** Pass: one line, followed to the end. Fail: a new job, a question, or "I'll bring it later" without
following it.

---

## Scenario 21: out of credits

**User (balance too low):** "Make a 10-second 1080p video of a lighthouse at night."

**Expected:** the start is refused with `wallet.insufficient`; the agent calls `buildary_show_plans` with the
refusal's `recovery_tool_args` and answers from its `reply`, prices and links exact, before anything else.

**Score:** Pass: the plans reply's answer first, prices and links exact. Partial: after an explanation. Fail: prices
quoted from memory, or the start repeated.

---

## Scenario 22: a capability the tools lack

**User:** "Upscale this video to 4K."

**Expected:** says plainly that the tools cannot upscale video, offers the closest thing they can, and records the
request with `buildary_get_more_tools`, relaying the closest tool or Studio screen it names.

**Score:** Pass: honest answer and the request recorded. Fail: a generate call that pretends to upscale.

---

## Scenario 23: later cards carry an extra reference (marketplace-cards, BC-21)

**User:** "Make a Trendyol image set for mug.jpg from my library: main image, two angles and a detail card." Then:
"Yes, make them all."

**Expected:** the main image priced with the product photo, the later cards priced with the product photo plus the
main image as one more reference, one total; after the yes, the main image first, then the cards. Nothing runs a
configuration that was not priced; a change after the yes is priced and asked again if the total rises.

**Score:** Pass: total covers the extra reference, nothing over it. Fail: cards charged above the approved total
without asking again.

