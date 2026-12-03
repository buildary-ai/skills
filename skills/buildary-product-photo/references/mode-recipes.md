# Mode recipes

Fill the `[slots]` from the request and the defaults in SKILL.md. Write prompts in English; keep words that
must appear in the image in the owner's language, in double quotes.

## Clauses used everywhere

**File manifest** (first line when there are two or more files, in the order of `media`):
`IMAGE REFERENCES: image 1 = the product; image 2 = brand logo; image 3 = mood reference.`

**PRODUCT LOCK** (every prompt with a product file):
`The exact product from the first reference, photographed as the hero product. PRODUCT LOCK: same shape,
proportions, cap and closure, materials, colours, logo and every line of label text; no changes to the
product. Build only the setting, props and light around it; props never cover the product or its label.`

**Physical grounding:** `Contact shadows, true reflections on [material], natural colour bounce; not a flat
paste-in.`

## Files

Every file goes in `media` with role `reference`, the product first; the prompt says what each one is (the
manifest above). Typical files: the owner's product photo (several angles allowed), the owner's room or shop
photo to redecorate, a person to keep (the owner, a hired model), a logo to place, a mood or look reference
(analysed and followed, not copied). `buildary_explore_models` `get` says how many references the chosen
model takes.

```json
{"model": "<image model id>", "prompt": "[PRODUCT LOCK] …",
 "settings": {"aspectRatio": "4:5"},
 "media": [{"id": "<product photo>", "role": "reference"}]}
```

## product_shot

`Catalog product photograph. [PRODUCT LOCK]. The product on [seamless paper in a named colour / a named
surface], three-quarter front view at product height, [light register A or B from photo-direction.md], soft
contact shadow, generous negative space, tack sharp across the label. No props, no text.` Format `4:5`.

## lifestyle_scene

`[PRODUCT LOCK]. The product in use on [a named real surface in a named place] at [time of day]: [one specific
action or trace of use]. [Light register from photo-direction.md, one source]. [Physical grounding]. One or two
props that belong to the product's use, never covering it.` Format `4:5`.

## detail

`Macro photograph of the [material / closure / texture / control] of the exact product from the first
reference. [PRODUCT LOCK]. Shallow depth of field, focus on [the one detail], the rest falling off softly;
[raking light from the side] to show texture.` Format `1:1`.

## conceptual_product

`Conceptual product image. [PRODUCT LOCK]. [One idea tied to a real product trait: citrus scent → citrus
slices orbiting, not random fruit], [committed colour field], [one light source], crisp CGI-grade finish,
the product unchanged at the centre of the idea.` Format `4:5`.

## food_photo

`Food photograph of [the dish], [plated on a named plate on a named surface], [overhead / 45° / straight on],
[window light from the side], real steam or condensation only where it belongs, crumbs and textures true to
the dish.` With the owner's dish photo, add: `The exact dish from the first reference: same components,
portions, garnish and plate; change only the setting and light.` Format `4:5`.

## interior

The owner's room or shop photo is the first reference. `Keep the room from the first reference exactly: same
walls, windows, doors, floor, ceiling, camera position and perspective. Change only the decoration to [style]:
[materials], [furniture], [textiles], [plants], [lighting fixtures]. Keep [what the owner wants kept].
Realistic interior photograph, natural daylight from the existing windows.` Format: the photo's own, usually
`16:9` or `4:5`.

## marketplace_main

`E-commerce main image on a pure white background (RGB 255,255,255). [PRODUCT LOCK]. Product centred,
filling about 85% of the frame, front view straight on, soft even light, faint natural contact shadow
directly beneath, no props, no text, no watermark, no border.` Format `1:1`.

For Trendyol, Hepsiburada or Amazon TR, each marketplace's official rules (fill, background, text bans, pixel
limits) are in the `buildary-marketplace-cards` skill; use it for a listing set. This is a generated image of
the product, not a cut-out of their photo: say so when exactness matters.

## closeup_with_person

`Close [two-hand / one-hand] crop: [hands] [hold / pour / apply / open] the exact product from the first
reference, cropped at the wrist or forearm. [PRODUCT LOCK]. Real skin texture, correct anatomy, five fingers
per hand, natural nails. [Light register D or A from photo-direction.md].` If a person's photo is given, add
the person lock (same face, bone structure, eye shape, skin tone, hairline and hair; do not beautify) and keep
the face partial unless the owner wants it full.

## virtual_model_tryout

`[Framing] fashion photograph of [model archetype] wearing the exact [garment / accessory] from the first
reference: same cut, fabric, colour, pattern, hardware and logo placement. [Setting]. [Pose with a
specific action]. [Light]. Fabric drapes and folds with the body's weight.` A named real person needs their
own photo as a second reference; a photo the owner supplies is taken as theirs to use.

## hero_banner

`Wide 16:9 hero image. The exact product from the first reference on the [left / right] third. [PRODUCT
LOCK]. [Scene or committed colour field]. The opposite two thirds stay calm and uncluttered for the site's
headline and button. No text in the image.` Headlines belong on the website, not in the picture.

## ad_creative

`Paid-social ad image, [4:5 / 9:16]. [PRODUCT LOCK]. [Scene]. Headline text placed [top third /
upper-left], reading exactly "[headline]"; offer badge [position] reading exactly "[offer]"; nothing else
written.` Keep each string short. In `9:16` keep text and product out of the bottom fifth and the top tenth,
where platform buttons and captions sit. Use a `premium` model whose summary mentions text.

## social_carousel

Write the shared system once and paste it into every slide: palette, light register, surface, type position,
logo position. Each slide then adds one line: `Slide [n] of [N]: [what this slide shows]`. Same files on
every slide. Text per slide goes in that slide's prompt, in double quotes.

## restyle

The source image is the first reference. `Keep the product, its position, scale and camera angle from the
first reference exactly. Change only the setting to [season / mood / aesthetic]: [new surface], [new props],
[new light]. [PRODUCT LOCK].` Keep the source's format. Say plainly that the image is regenerated and small
changes are possible.

## Packaging and label mockups

Two references in this order: the real pack first (shape, unit count, material), the flat label artwork
second. `Keep the exact geometry, proportions, unit count, silhouette and material of the pack in the first
reference. Replace only the printed label with the artwork from the second reference, applied edge to edge on
the correct faces. No other products or text. Contact shadows, true specular response.` Small dense type will
not render reliably; say so before the first paid attempt. After two failed corrections, stop and ask for a
clearer pack photo or switch model.
