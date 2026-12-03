# Buildary skills and plugin

Skills and a plugin that let AI agents make images, videos, voice-overs, music and ads with
[Buildary](https://buildary.dev) through the Buildary MCP server (`https://mcp.buildary.dev/mcp`). One
repository installs into Claude Code, Codex, Cursor and any agent that reads [Agent Skills](https://agentskills.io).

The MCP server gives the agent the tools; these skills give it the craft: which model to pick, how to write
the prompt, how to keep a real product exact, how to plan an ad, and how to spend the user's credits safely.

## Skills

| Skill | What it does |
|---|---|
| [`buildary-generate`](skills/buildary-generate/SKILL.md) | Core: images, videos, voice-overs, music and sound effects; model choice from the live catalog, prompts, files and uploads, following jobs, the spending rule |
| [`buildary-thumbnail`](skills/buildary-thumbnail/SKILL.md) | Truthful, high-click YouTube thumbnails and vertical covers; face and logo references, variants, text overlay |
| [`buildary-product-photo`](skills/buildary-product-photo/SKILL.md) | Product photos from the owner's real product: studio, marketplace, lifestyle, model, conceptual, food, interior, banners, ad sets |
| [`buildary-image-edit`](skills/buildary-image-edit/SKILL.md) | Change one thing in an existing image and keep the rest, with lock-first prompts on an edit model |
| [`buildary-ugc-ad`](skills/buildary-ugc-ad/SKILL.md) | Creator-style UGC ad videos with a real recommendation script and native speech |
| [`buildary-ad-video`](skills/buildary-ad-video/SKILL.md) | Product films, paid-social feed ads and hook variants |
| [`buildary-product-link-ad`](skills/buildary-product-link-ad/SKILL.md) | Ad images or a video from a product page link: the agent reads the page and uploads the product photos |
| [`buildary-marketplace-cards`](skills/buildary-marketplace-cards/SKILL.md) | Trendyol, Hepsiburada and Amazon TR listing image sets under each marketplace's official image rules |

## How spending works

Every Buildary job runs on the user's credits. One call to `buildary_generate_image`, `buildary_generate_video`
or `buildary_generate_audio` prices the request, holds the credits and starts the job; the server has no
confirmation step, so every skill carries the same rule:

- **A single job starts directly.** The agent sends it without pricing it first.
- **When the user asks the price, or the request is several jobs** (variants, sets, a still plus a video), the
  agent prices each with the free `buildary_estimate_cost`, tells the total and the balance once, and starts
  after a yes.
- **A generate call is never repeated to check on a job:** a call with a new key is a new charge. Jobs are
  followed with `buildary_wait_for_jobs` until they are final, on every host.
- **Every generate call carries a new `idempotency_key`:** after a timeout the agent repeats the exact call with
  the same key: `replayed: true` is the original job with nothing charged again, and no `replayed` means
  that call started the job (its one charge). It never starts a call with a new key on its
  own; without a key it looks in `buildary_list_jobs` twice and, if the job is not there, tells the user the first
  request may still be charged and starts a new one only when they say so.
- **`max_credits`:** a call that follows an approved price carries it as its cap; above it nothing starts.
- When the credits or the plan do not cover a request (a refusal, `requires_plan` or `affordable` false with
  `credits`), the agent calls `buildary_show_plans` and answers from its reply, prices and links exact.
- The amount reported is the one the job shows (`credits.charged`); a failed job's credits come back.

Hosts such as Claude and ChatGPT may also ask before each paid tool call; that is their own safety prompt.

## Install

Quick start for Claude Code:

```bash
claude plugin marketplace add buildary-ai/skills
claude plugin install buildary@buildary
```

Then restart Claude Code, run `/mcp`, choose `buildary` and sign in. Other agents (Codex, Cursor, VS Code,
skills.sh, claude.ai, ChatGPT) and manual setups: [INSTALL.md](INSTALL.md). To let your agent do the setup,
send it this line:

> Fetch and follow https://buildary.dev/agent-setup.md to connect me to Buildary and install the Buildary skills.

Try:

- "Make three lifestyle photos of this product for Instagram."
- "Create a YouTube thumbnail for my video about learning to swim in 30 days."
- "Make a 15-second TikTok UGC ad for this serum."
- "Change only the background of this photo to a sunny café."
- "Read this script aloud in a warm Turkish voice."

## The tools the skills use

The Buildary MCP has 19 tools; the skills use them as follows.

- **Account and models:** `buildary_get_account`, `buildary_get_balance`, `buildary_explore_models` (list,
  search and one model in full, with settings, prices and closures), `buildary_list_voices`.
- **Price and generate:** `buildary_estimate_cost` (free), `buildary_generate_image`, `buildary_generate_video`,
  `buildary_generate_audio`.
- **Jobs:** `buildary_wait_for_jobs`, `buildary_get_job`, `buildary_list_jobs`, `buildary_cancel_job`,
  `buildary_show_result` (a result card in Claude and ChatGPT).
- **Files:** `buildary_create_upload` and `buildary_confirm_upload` (a file the agent can read),
  `buildary_list_media`, `buildary_get_media`. A file attached to a chat app cannot be passed to a tool; the
  user adds it to their Buildary library.
- **Plans and gaps:** `buildary_show_plans`, `buildary_get_more_tools` (records a capability the tools lack).

The "/" commands come from the skills in this package; the server has no MCP prompts.

## What is in this repository

```
.claude-plugin/        Claude Code plugin + marketplace
.codex-plugin/         Codex plugin
.agents/plugins/       Codex marketplace
.cursor-plugin/        Cursor plugin + MCP config
plugin.json, mcp.json  Agent Plugins (portable format)
.mcp.json              MCP config for Claude Code and Codex
skills/                the skills; each folder installs on its own
evals/                 test scenarios and machine-checked eval cases (not shipped to users)
scripts/               validators and the version bump
contracts/             the Buildary tool contract the skills are checked against
```

Maintainers: read [.claude/CLAUDE.md](.claude/CLAUDE.md) before changing a skill.

## Licence

MIT, see [LICENSE](LICENSE).

## Türkçe

Bu depo, yapay zekâ ajanlarının Buildary ile görsel, video, seslendirme, müzik ve reklam üretmesini sağlayan
skill'leri ve eklentiyi içerir. Claude Code, Codex, Cursor ve Agent Skills okuyan her ajana tek depodan kurulur.
MCP sunucusu (`https://mcp.buildary.dev/mcp`) araçları verir; skill'ler ise işin ustalığını verir: hangi model,
nasıl prompt, ürün nasıl birebir korunur, reklam nasıl planlanır, kredi nasıl güvenle harcanır.

**Skill'ler:** `buildary-generate` (temel: görsel, video, seslendirme, müzik, ses efekti, model seçimi, dosya
yükleme, iş takibi, harcama kuralı), `buildary-thumbnail` (YouTube kapağı ve dikey kapak),
`buildary-product-photo` (gerçek üründen ürün fotoğrafı: stüdyo, beyaz fon, yaşam içinde, manken, yemek,
mekân, kampanya), `buildary-image-edit` (görselde tek şeyi değiştir, gerisi aynı kalsın), `buildary-ugc-ad`
(içerik üreticisi tarzı UGC reklam videosu), `buildary-ad-video` (ürün filmi, Reels/TikTok reklamı, farklı
açılış varyantları), `buildary-product-link-ad` (ürün sayfası linkinden reklam görseli ya da videosu; sayfayı
ajan okur, fotoğrafları yükler), `buildary-marketplace-cards` (Trendyol, Hepsiburada ve Amazon TR için resmî
görsel kurallarına uygun ilan görselleri).

**Harcama kuralı:** Üretim aracına yapılan her çağrı fiyatı hesaplar, krediyi ayırır ve işi başlatır; sunucuda
onay adımı yoktur. Tek iş doğrudan başlatılır. Kullanıcı fiyatı sorduğunda ya da istek birden çok iş olduğunda
(varyant, set) ajan ücretsiz `buildary_estimate_cost` ile fiyatlar, toplamı ve bakiyeyi bir kez söyler, onay
gelince başlatır. Bir işi kontrol etmek için üretim aracı asla yeniden çağrılmaz; yeni anahtarlı her çağrı yeni bir ücrettir.
Her üretim çağrısı yeni bir `idempotency_key` taşır: zaman aşımında ajan aynı çağrıyı aynı anahtarla tekrarlar ve
ilk işi geri alır, ikinci kez kredi ayrılmaz. Kendi başına yeni anahtarla iş başlatmaz; anahtarsız çağrıda
`buildary_list_jobs` ile iki kez bakar, iş görünmüyorsa ilk isteğin ücretlenmiş olabileceğini söyler ve yeni işi
yalnız kullanıcı isterse başlatır. Onaylanan fiyat `max_credits` olarak verilir. Kredi ya da plan yetmezse
`buildary_show_plans` çağrılır ve yanıtı fiyat ve bağlantılar aynen korunarak aktarılır. Başarısız işin kredisi
iade edilir.

**Kurulum (Claude Code):** `claude plugin marketplace add buildary-ai/skills`, ardından
`claude plugin install buildary@buildary`, sonra Claude Code içinde `/mcp` ile Buildary hesabına giriş. Diğer
ajanlar için [INSTALL.md](INSTALL.md). Kurulumu ajana yaptırmak için şu mesajı gönder: "https://buildary.dev/agent-setup.md
sayfasını oku ve adımlarını izleyerek beni Buildary'ye bağla, Buildary becerilerini de kur."

Ajanlar kullanıcıya her zaman kendi dilinde (Türkçe ya da İngilizce) yanıt verir.
