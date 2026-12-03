# Changelog

Each release changes `VERSION` and the `version` in every plugin manifest and skill (`scripts/bump_version.py`
writes them all). Claude Code and Codex update an installed plugin only when that number changes.

## 0.3.0

- The Buildary MCP moved to `https://mcp.buildary.dev/mcp` with 19 `buildary_*` tools. Every skill, the
  install guides, the plugin manifests and the MCP configs point at the new address and use the new tools:
  `buildary_explore_models` for models (no model ids in the skills any more), `media` with roles `reference`,
  `first_frame` and `last_frame`, `buildary_create_upload` / `buildary_confirm_upload`, and
  `buildary_wait_for_jobs` or the result card to follow jobs.
- Spending rule for a server with no confirmation step: a single job starts directly; a price the user asks for
  and every set are estimated with `buildary_estimate_cost` and approved once; a generate call is never repeated
  to check on a job; after a call that got no answer the agent never starts another one on its own: it looks in
  `buildary_list_jobs` twice and, if the job is not there, tells the user the first request may still be charged
  and starts a new one only on their go; credit and plan refusals relay `buildary_show_plans`.
- `buildary-generate` adds voice-overs, music and sound effects (`buildary_generate_audio`,
  `buildary_list_voices`) and records missing capabilities with `buildary_get_more_tools`.
- Removed: `buildary-website` (no site tools on the new server) and the Remake reference (no Remake tool yet).
  Brand kits, ready-made image workflows, multi-scene films, in-place revisions and link import are gone from
  the skills: their tools do not exist on the new server. `buildary-product-link-ad` uploads the page's photos
  from a coding agent instead of importing a link.
- From the first behavioural eval: every skill estimates exactly the configuration it runs (extra references
  included) and asks again before exceeding an approved total; `affordable` false sends to the plans only with a
  `credits` number (a closure takes the named alternative); a cancel that is too late is followed to the end;
  quoted scripts are drafts unless the user says "exactly"; built-in voices filter by style or pitch only;
  `buildary_list_media` is paged until the title matches; an attachment without a readable path is never searched
  for on disk; setup checks call `buildary_get_account` and `buildary_explore_models`; chat hosts make hook variants
  at full length.
- Evals: quoted spans are not questions; BC-04 passes a stop-and-ask ending and allows a new job only on the
  explicit go; BC-05 is chat-host only; BC-14's follow-up approves the whole set; new BC-21 for an extra reference
  added after the price was approved (`estimate_matches_start`). English runs answer with `followups_en`, which
  the BC-04 grader accepts as the explicit go.
- `buildary-generate` also loads for setup requests ("set up / test Buildary", "install the Buildary skills",
  "Buildary'yi kur"), so the setup check runs instead of a host's own skill installer.
- Release-50 server: every skill follows running jobs with `buildary_wait_for_jobs` until they are final on every
  host (no ending the turn on a card); generate calls carry a new `idempotency_key` and a timed-out call is
  repeated exactly with the same key (`replayed: true`: the original job, nothing charged again; no `replayed`:
  that call started the job, its one charge); a call after an approval carries the
  approved price as `max_credits`; `requires_plan` on an estimate, or `affordable` false with `credits`, leads to
  `buildary_show_plans` (with `plan`), whose reply is used to answer with prices and links exact; an estimate
  without `credits` is a closure; `buildary_list_media` takes `query`; voice filters and `voice_choice` false come
  from the server; `generation.failed` offers one retry or another model of the same kind. The contract is
  regenerated (`max_credits`, `idempotency_key`, `replayed`, `requires_plan`, `plan`, `asked_plan`, `query`,
  `voice_choice`, `message`). Evals: an exact replay after a timeout (same tool, identical arguments, same key) passes BC-04; any other
  generate in that turn fails.
- No API keys: sign-in is always the browser (OAuth); the key routes are gone from the guides.
- `contracts/buildary-tools.json` is generated from Buildary's tool definitions (input and output schemas);
  `scripts/snapshot_tools.py` is removed. `check_skills.py` checks result fields too and fails on retired tool
  names and model ids.
- Evals: price flows `direct`, `estimate_first`, `set` and `none`, `one_job` and `timeout_checks_jobs` in
  `grade.py`; cases BC-01 to BC-20 and scenarios 1-22 rewritten for the new tools.

## 0.2.3

- Swapping a real person in a video goes to Remake; a Seedance job that fails with input rejected is not retried with the same files.

## 0.2.2

- Skills: product-link-ad writes the pre-publish checks as statements; ad-video reads the live workflow list
  even when the owner's words match an example; generate follows a job whose stop was refused until it is
  delivered and names logo animation; image-edit says why a library photo or logo is edited with a lock-first
  prompt; the website description asks to load the skill before publishing.
- Evals: BC-15/BC-16 no longer require list_files before list_workflows; BC-24 says the owner saw the preview.

## 0.2.1

- Repository housekeeping.

## 0.2.0

- New skill `buildary-website`: build, change and publish the owner's Buildary websites with `list_sites`,
  `get_site`, `start_site`, `revise_site` and `publish_site`. Site work is charged by use with no price, so
  every build and change is sent first without `pricingVersion`, the server's `site_confirmation_required`
  sentence is relayed once with the balance, and the call is resent with the same `requestId` after the
  owner's yes. Publishing only on the owner's explicit request after the preview, with `confirmedDraft`; a
  refused publish is relayed with its reason and fix link. No invented business facts, prices or reviews.
- `list_files {"kind": "material"}` finds the site's own files (images, a PDF menu, texts) for `files` roles.
- Tool contract refreshed from the live server: 23 tools (was 18), `list_files` kind `material`.
- `buildary-generate` and `buildary-product-photo` route website requests to `buildary-website`; the plugin
  descriptions and the README mention websites; agent setup also stays away from site tools.
- Evals: a `site` price flow and `publish_turn` in `evals/grade.py`, cases BC-21 to BC-25 (build with a menu
  PDF, change, publish on request, publish refused with a link, "build and publish" waits for the preview) and
  scenarios 24-28.

## 0.1.0

- First release: the Buildary plugin for Claude Code, Codex and Cursor, Agent Plugins manifests, and eight
  skills: `buildary-generate`, `buildary-thumbnail`, `buildary-product-photo`, `buildary-image-edit`,
  `buildary-ugc-ad`, `buildary-ad-video`, `buildary-product-link-ad`, `buildary-marketplace-cards`.
- Spending rule in every skill: a single job starts directly; the server starts it at or under 20 credits
  and answers a larger one with `quote_required`, whose price the owner approves once before a resend with
  the same `requestId`; several jobs for one request are quoted and approved as one total first.
- Buildary's ready-made image workflows (`list_workflows`, `workflow`, `look`, `light`, `lens`, role `source`),
  multi-scene films (`generate_film`), the owner's brand (`get_brand`) and job history (`list_jobs`), result cards (`show_results`), revisions (`revise_job`) and stopping a queued job (`cancel_job`).
- CI: frontmatter, line limit, version sync, references, self-containment, attribution, the live tool
  contract, manifests and eval cases.
