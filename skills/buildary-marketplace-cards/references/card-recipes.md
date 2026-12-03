# Card recipes

Write prompts in English. Every visible word is Turkish (or the listing's language) and goes in the prompt in
double quotes, spelled exactly, including ç, ğ, ı, İ, ö, ş, ü. Check each card against `marketplace-rules.md` before you
start it.

## Clauses

**PRODUCT LOCK:** `The exact product from the first reference: same shape, proportions, cap and closure,
materials, colours, logo and every line of label text; no changes to the product, no extra units.`

**Photo realism:** `A real studio photograph, natural materials and true reflections, no illustration, no
CGI look, no heavy retouching.` Trendyol rejects images that look artificial; Hepsiburada rejects graphic
drawings.

## Files

Every file goes in `media` with role `reference`, in this order, and the prompt names each one: the owner's
product photos (several angles welcome), front view first; the product's own brand logo, only on cards whose
marketplace allows a logo (never on Hepsiburada). For cards after the main image, also pass the approved main
image's job id as a further reference ("the third image is the approved main image of the same product") so
the set stays consistent.

## Main image (`main_image`)

`Square e-commerce main image of the product on a pure white background (RGB 255, 255, 255). [PRODUCT LOCK]
Front view, straight on, out of its packaging, centred, filling about [85 for Amazon / 80 for Hepsiburada /
most of the frame for Trendyol] percent of the frame, entirely inside it, one unit only. Soft even light, a
faint natural contact shadow. No text, no logo overlay, no props, no frame, no watermark. [Photo realism]`

A `premium` model with the `edit` mode, aspect ratio `1:1`. No text.

## Multi-angle (`multi_angle`)

One angle per card: `[side / back / top / three-quarter] view of the same product, white background,
[PRODUCT LOCK], filling most of the frame, no text.` Use a real photo of that angle as the first file when the
owner has one; a generated angle the owner has no photo of must be compared with the product before listing.

## Detail (`detail_shot`)

`Close-up of the product's [material / closure / texture / control], filling the frame, white or light
background, sharp focus on [detail], [PRODUCT LOCK].`

## Package contents (`whats_in_box`)

`Flat lay on a white background of exactly these items: [list from the owner]. [PRODUCT LOCK] Items evenly
spaced, nothing else in frame.` Only items the owner confirms are in the box. On Trendyol, anything shown for
clarity but not included must be labelled as not included (quoted in the prompt, for example
"Pakete dahil değildir").

## Size card (`size_card`)

`The product on a white background with thin dimension lines and the measurements written exactly as given.`
Quote the measurements in the prompt (for example "24 cm", "12 cm"). Not for Hepsiburada (no text allowed).

## Lifestyle (`lifestyle`)

`The exact product from the first reference in use in [a real, tidy setting matching its buyer], light
[natural / soft window]. [PRODUCT LOCK] No text.` Allowed as an additional image on all three; never as the
main image here.

## Feature card (`infographic`)

`Clean product card: the product on the [left / right] half on a light background; on the other half up to
three short feature lines, each with a simple line icon, written exactly as given. [PRODUCT LOCK]` A `premium`
model whose summary mentions text; the features quoted in the prompt, each line short and taken from the
owner's facts.
Trendyol: short text only, never price, discount, campaign, shipping or gift lines. Amazon TR: no claims,
ratings or seller information. Hepsiburada: do not make this card.

## Set workflow

1. Before any start, `buildary_estimate_cost` one card per distinct configuration (the main image with the product
   photos; a later card with the product photos plus the main image as one more reference) and tell the owner the
   set, its total and the balance once (with the facts question, if a requested text card lacks them, in the same
   message). Wait for the yes.
2. Make the main image first, wait until it is final, then the other cards without stopping; each references
   the product photos and the main image so the set stays consistent. Each card is one
   `buildary_generate_image` call.

## Reject and retake

- **Recolored logo:** the product collapsed into a tinted, flat, logo-like graphic instead of a photographed
  product.
- **Prompt-text override:** the output follows product words in the prompt instead of the attached photo
  (wrong colour, invented label).
- Invented claims, certifications, ratings, badges or marketplace logos.
- Misspelled or extra text; text on a card whose marketplace forbids it.

Retake with a shorter, scene-only prompt that leans on the reference; change one thing per paid retry.
