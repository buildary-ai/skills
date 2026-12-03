# Plan, prompt and price

## Write the prompt and the Script Plan as one version

Write the full model prompt and derive the readable plan from it, so both are one version. The plan is not
shown for approval; it goes into the price message when one is needed, and the owner can ask to see it.

### The prompt contains

1. The attached files and their roles, named by their order in `media`: "the creator in the second image
   holds the serum from the first image".
   Creator, product and wardrobe locks.
2. The everyday setting, the available light and its direction, the phone position, the crop, and who holds
   the camera.
3. Ordered action beats and product states, with which hand does what.
4. Exact dialogue in quotes, in the ad's language, separate from acting notes ("she says, amused: \"…\"").
5. Intention, natural pauses, gaze changes, pace, and a complete ending.
6. Sound: native speech, room tone, product sounds, and light background music unless the format or owner
   wants none.
7. Captions or on-screen text only if the brief asks: exact words, position, rough timing.

Use clear sentences, not fragments. Prompt in English; dialogue and on-screen words in the ad's language.
Default positive direction: no blanket bans on camera motion, cuts or handling unless the owner asked.

Example structure: a phone rests against the kitchen backsplash; the creator from the second image picks up the
bottle from the first image, turns it so the label faces the lens, opens the cap and says "…", sets it down, then reacts.

### The Script Plan shows

A short table or timed beats:

| Time | What we see | What she says | Text on screen |
|---|---|---|---|
| 0-3 s | … | "…" | none |

Plus: concept in one line, creator and setting, sound (music or none), length, format, model and number of
videos; for several videos, the quoted total. Show every word that will be spoken or written; hide technical
syntax only.

## Using your improved script

Use the improved version without asking. Keep the owner's required facts, exact phrases and offer. If the owner
said "exactly my text" (or "aynen benim metnim"), keep every word and the order. After the job starts, say in
one short sentence what you changed, for example:

"I kept the touch-dimming feature and the 299 TL price, and turned the three feature lines into a question, a
demonstration and a reaction."

## Price

- One video: no estimate. Start directly and say so in one line.
- The owner asks the price first: `buildary_estimate_cost` with the exact settings, and tell them once, with a
  one-line summary, for example:
  "A 15-second vertical video: a woman at her kitchen counter shows the serum and says why she likes it. It
  costs 31 credits; you have 240. Shall I start it?"
- Several videos: `buildary_estimate_cost` each distinct setting and put the total in one message, once.
- A cheap `fast`-tier preview only when the owner asks for one; say that the final is a new render, so preview
  + final costs more. Preview plus final is two jobs: estimate both and state the total.

After a yes, generate exactly the summarised version and settings.

## Settings checklist before the start

Prompt and plan are the same version; model, and in `settings` the aspect ratio, resolution, duration (a listed
value) and sound, exactly as `buildary_explore_models` `get` names them; media and their order; number of videos;
for several videos, a fresh estimate if anything changed. Each call is one new paid video unless it repeats an
`idempotency_key`: give each call a new key and, after a timeout or a lost reply, repeat the exact call with the
same key (same tool, arguments and key: `replayed: true` is the original job with nothing charged again; no
`replayed` means this call started the job, its one charge; follow it either way). Never start a call with a new
key on your own; without a key, look in `buildary_list_jobs` twice and, if nothing appeared, tell the user the
first request may still have started and be charged, and start a new one only when they say so. Pass the approved
price as `max_credits`.