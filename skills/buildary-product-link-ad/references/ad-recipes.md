# Ad recipes

Fill the `[slots]` from the fact sheet. Write prompts in English; ad copy goes in double quotes in the prompt
(images) or in quoted spoken lines (video), in the market's language. No link ever goes into a prompt.

## Clauses

**PRODUCT LOCK:** `The exact product from the first reference: same shape, proportions, cap and closure,
materials, colours, logo and every line of label text; no changes to the product. Props never cover the
product or its label.`

**Copy rule:** only words from the fact sheet or approved by the owner. Short: a headline of 2-6 words, at
most one supporting line, optionally a price the owner confirmed. Every string the image must show is in the
prompt in double quotes, with where it sits.

## Feed or story image (`buildary_generate_image`)

```json
{"model": "<premium image model that renders text>",
 "prompt": "Paid-social ad image. [PRODUCT LOCK] [Scene that shows the main feature in use]. Headline placed in the top third, reading exactly \"<headline>\"; one supporting line under it reading exactly \"<supporting line>\"; nothing else written. [Light], [palette from the product's own colours].",
 "settings": {"aspectRatio": "4:5"},
 "media": [{"id": "<uploaded product photo>", "role": "reference"}]}
```

- Story or Reels cover: aspect ratio `9:16`; keep text and product out of the bottom fifth and the top tenth,
  where platform buttons sit.
- Website banner: `16:9`, product on one third, no text in the image (the site sets it).
- Without copy, use a `premium` model with the `edit` mode and no quoted text: it keeps the product closest.

## Video ad (`buildary_generate_video`)

```json
{"model": "<video model with sound that takes reference images>",
 "prompt": "Vertical 12-second product ad, bright natural light. The product in the first image is the hero; keep its shape, label and colours exactly as in the first image in every shot. 0-3s: [hook: the product already in use, showing the key feature]. 3-8s: [the second feature, a close detail]. 8-12s: [the product on a surface, slow push in, clean space in the upper third]. Light upbeat music, product sounds.",
 "settings": {"aspectRatio": "9:16", "resolution": "720p", "duration": 12, "audio": true},
 "media": [{"id": "<uploaded product photo>", "role": "reference"}]}
```

- Setting names and values exactly as `buildary_explore_models` `get` lists them for the chosen model.
- Product shown by a real person from a photo: a model whose roles take a person reference; switch model
  rather than retrying the same files if a job fails on a real face.
- Spoken lines: quote them, name the speaker, about 2.5 words per second.
- Most control: first make a still with the feed-image recipe (no text), then animate it with its job id as
  `first_frame` and a motion-only prompt. That is two jobs: estimate both and ask once.

## Checks before the start

No link in any prompt; `media` points at uploaded photos; the copy is on the fact sheet; the aspect ratio and
duration are ones the model lists.
