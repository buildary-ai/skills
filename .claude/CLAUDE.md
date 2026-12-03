# CLAUDE.md: Buildary skills

Maintainer contract for this repository. It lives in `.claude/` because a `CLAUDE.md` at the plugin root fails
`claude plugin validate --strict` (hosts never load it as context); Claude Code still reads it here when you work
in this repository.

## What this is

Skills that drive the Buildary MCP server (`https://mcp.buildary.dev/mcp`, 19 `buildary_*` tools), packaged as
one plugin for Claude Code, Codex, Cursor and Agent Plugins hosts, and installable one by one with
`npx skills add`.

```
buildary-generate          core: models, prompts, files, uploads, image/video/audio, jobs, spending
buildary-thumbnail         self-contained; 4K buildary_generate_image with face and logo references, edit tweaks
buildary-product-photo     self-contained; mode recipes on buildary_generate_image with the product as reference
buildary-image-edit        self-contained; lock-first edits on an edit-mode image model
buildary-ugc-ad            self-contained; one complete buildary_generate_video with native speech
buildary-ad-video          self-contained; directed buildary_generate_video spots and hook variants
buildary-product-link-ad   self-contained; the agent reads the page, uploads the photos, then image or video
buildary-marketplace-cards self-contained; listing sets under sourced Trendyol, Hepsiburada, Amazon TR rules
```

## The server is the contract

- Use only tools, input fields, enum values and result fields the server publishes.
  `contracts/buildary-tools.json` is generated from the server's tool definitions (Buildary's
  `scripts/mcp/skills-contract.ts`, whose test fails when the definitions drift from the copy it emits);
  `scripts/check_skills.py` fails on anything a skill mentions that the contract lacks, and on any retired
  tool name.
- After a server change, regenerate the contract from the Buildary repository and fix the skills in the same
  change. The same script's `--scan <this checkout>` fails on an unknown or retired tool name, the retired
  endpoint, or a supplier or rival name.
- The server never renames or removes a tool, field or enum value (clients cache tool lists). A name missing from
  the contract is a skill bug.
- Never write a skill against a tool that does not exist yet. A capability the tools lack is said plainly and
  recorded with `buildary_get_more_tools`.
- Skills name no model ids: the catalog differs per account and changes. They find models with
  `buildary_explore_models` filters (`kind`, `mode`, `audio`, `resolution`, `tier`) and pass setting names as
  its `get` lists them.

## Money rules every skill carries

Each skill states them itself (skills install alone), in its own words but with the same meaning:

1. One generate call starts one paid job; the server has no confirmation step. A repeat with the same
   `idempotency_key` (same tool and arguments) returns the original job with `replayed: true` and charges
   nothing again, or, if the first attempt never started, starts it once (no `replayed`); every new call gets a new key.
2. A single job the user asked for starts directly: no estimate first, no question.
3. When the user asks the price, or the request is several jobs: `buildary_estimate_cost` each (free), tell the
   total and the balance once, start after a yes; ask again only if the total would rise. A call that follows
   an approval carries the approved price as `max_credits`.
4. Never call a generate tool to check on a job; follow it with `buildary_wait_for_jobs` until it is final, on
   every host (cards may update too; never end the turn on one while a job runs).
5. A call that timed out or got no answer may still have started and be charged: repeat it with the same key. Never
   start a call with a new key on your own; without a key, `buildary_list_jobs` twice, and if it is still not
   there, tell the user so and start a new one only when they say so.
6. A refusal whose `recovery_tool` is `buildary_show_plans`, an estimate with `requires_plan`, or `affordable`
   false with `credits`: call `buildary_show_plans` (`plan` = `requires_plan` when set) and answer from its
   `reply`, keeping prices, dates and links exact. Never quote prices from memory. No `credits`: a closure, use
   its alternative.
7. Report the credits the job shows (`credits.charged`); a failed job's credits come back. `generation.failed`
   (no reason): offer one retry or another model of the same kind.
8. Never put a link in a prompt; files go in `media`.
9. The host's per-call permission prompt is its own safety net, not the price approval.

Changing any of these needs the founder's decision. Marketplace rules in `buildary-marketplace-cards` come only
from the marketplaces' own seller documentation, each with its source.

## Produce first: rules every skill carries

1. Make it by default: the agent chooses model, format, length and direction and starts. No menus.
2. At most one question, only for (a) a missing required input or (b) a price approval (a set's total, or a
   price the user asked for, in one message).
3. Brand: never asked; a brand name, colours or logo only when the user gave them.
4. Improved prompts and scripts are used without approval; "exactly my text" keeps it untouched; one sentence
   after the start says what changed.
5. After delivery, one plain line naming 2-3 possible changes, as a statement, without tool or setting names.

`evals/grade.py` fails an unneeded question or any brand question.

## Line limit

Each `SKILL.md` stays under **300 lines** (CI enforces it). Skill files load into the agent's context whenever
the skill triggers; every line costs latency and tokens.

The test: if removing a section from `SKILL.md` would NOT break the agent's ability to decide what to do next,
it belongs in `references/`.

- **Stays in SKILL.md:** frontmatter, the stage flow, decision tables (model filters, mode, form), the money
  rules, UX rules that apply on every turn, short pointers to `references/`.
- **Moves to references/:** prompt galleries, long checklists, error tables, anything needed once after the path
  is chosen.

## Frontmatter

Agent Skills spec keys only: `name` (= folder name), `description`, `license`, `metadata.version`. The
description is at most 1024 characters and contains:

- what the skill does, in one or two sentences;
- `Use when:` with English **and Turkish** trigger phrases (agents reply in the user's language);
- `NOT for:` with the neighbouring skills to use instead.

Each skill also has `agents/openai.yaml` (Codex display name, short description, `$skill-name` starter prompt).

## Self-contained skills

Each skill folder is independent: no `../` paths, every `references/*.md` file is linked from its `SKILL.md`,
and shared rules are copied, not linked. Drift between copies is acceptable as long as each skill is internally
consistent. Skills chain only through results the user can see: a job id or link from one skill becomes an
input of the next.

## Versions

`VERSION` is the source of truth. It must match every plugin manifest, the Claude marketplace entry and each
skill's `metadata.version`. Bump with `python3 scripts/bump_version.py <patch|minor|major> "<changelog line>"`;
never by hand. Hosts update an installed plugin only when the version changes.

## Checks

Run before every commit; CI runs the same:

```bash
uv run scripts/check_skills.py        # or: pip install pyyaml && python3 scripts/check_skills.py
for s in skills/*/; do uvx --from skills-ref==0.1.1 agentskills validate "$s"; done
python3 scripts/check_manifests.py
python3 evals/grade.py --lint && python3 evals/grade.py --selftest
claude plugin validate --strict .
npx skills add . --list
```

From the Buildary repository, also:
`bun --no-env-file --conditions react-server scripts/mcp/skills-contract.ts --scan <this checkout>`.

## Adding a skill

New folder `skills/buildary-<name>/` with `SKILL.md`, `agents/openai.yaml` and `references/` as needed. Add it to
the README tables (English and Turkish), add at least one eval case, run the checks.

## Eval discipline

> **Key Decisions (Do Not Revisit Without Data)**
>
> None yet. Each entry must be a defended choice: "X over Y because Z% on metric M across N runs".

Until then, every default (model choice, mode choice, question count) is conventional, not measured.
