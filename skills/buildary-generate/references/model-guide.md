# Model guide

`buildary_explore_models` is the source of truth: it lists exactly the models the Buildary Studio offers this
account now, with their modes, media roles, settings, defaults, prices and closures. This page maps intent to
the filters that find a model; it names no model, because the catalog changes and differs per plan. A model
the user names always wins.

## Finding a model

| Need | Call |
|---|---|
| Everything, by kind, with the default marked | `{"action": "list"}` |
| Videos that animate a photo | `{"action": "search", "kind": "video", "mode": "firstFrame"}` |
| Videos that end on a given frame too | `{"action": "search", "kind": "video", "mode": "firstLastFrame"}` |
| Videos guided by reference images or clips | `{"action": "search", "kind": "video", "mode": "references"}` |
| Videos with sound (speech, music, effects) | `{"action": "search", "kind": "video", "audio": true}` |
| A given length or format | add `"duration": 10` or `"aspect_ratio": "9:16"` |
| A given resolution | add `"resolution": "1080p"` (video) or `"resolution": "4K"` (image) |
| Images that edit or follow a reference image | `{"action": "search", "kind": "image", "mode": "edit"}` |
| A voice-over, music or a sound effect | `{"action": "list", "kind": "voice"}` (or `music`, `sound_effects`) |
| One model in full before its first use | `{"action": "get", "model": "<id>"}` |

`get` returns, per mode, the roles it takes in `media` (how many images, clips or audio files), every setting
with its allowed values and default, the credits one output costs at common settings on this account, the
most outputs one request may ask for, a typical wait, and every closed model or setting with the reason and
what to use instead. Pass setting names and values exactly as listed, in `settings`; omitted settings take the
model's defaults. The mode is not a setting: the media roles you send decide it.

## Choosing

- **Leave `model` out** when the user names none and nothing special is needed: the account's default for the
  kind is the Studio's own choice.
- **`tier`** says `premium`, `standard` or `fast`. Use `fast` for cheap drafts and many options, `premium` for a
  hero image or a client-final video. A draft is a separate job; the final is a new render, not an upgrade.
- **`requires_plan`** names the plan a model needs, here and in `buildary_estimate_cost` (which still gives the
  `credits` it will cost). Prefer an open model unless the user asked for that one; then call
  `buildary_show_plans` with `plan` set to `requires_plan`.
- **Closures** in `get` or in `buildary_estimate_cost` name what is closed and the alternative to use. Use the
  alternative and say so in one line.
- **Resolution:** 720p covers most social video; 1080p and above cost more and are for hero or client-final
  masters. Images: the model's default unless print, 4K or a large banner is asked.
- **Format:** 9:16 for Reels, TikTok and Shorts; 16:9 for YouTube and the web; 1:1 for feed squares; 4:5 only
  where the model lists it (say which format you used when it does not).
- **People:** some video models refuse inputs that show a real person's face. When a job fails for that
  reason, do not retry the same files on the same model: search for another model that takes references.

## Per kind

- **Image** (`buildary_generate_image`): `count` makes several outputs of one prompt in one job, up to the
  model's and plan's maximum. Words that must be spelled exactly go in quotes in the prompt; check them in the
  result.
- **Video** (`buildary_generate_video`): videos take minutes. Longer and higher-resolution videos cost more;
  the estimate shows how much. Audio-capable models make speech and sound from the prompt.
- **Voice** (`buildary_generate_audio`, `type` `voice` or a voice model): the prompt is the exact text to speak.
  `buildary_list_voices` finds the voice; pass its id as `settings.voice`. Built-in voices (the default voice
  model) filter by `style` and `pitch` and often have a `preview_url`; catalog voice models also filter by
  `language`, `gender`, `age` and `accent`; `search` matches names and labels in both. A filter the voices lack is
  refused naming the ones they take. `voice_choice` false means no voice can be chosen now (the model speaks in
  its own voice, or its catalog is closed): its `message` says why; generate without `settings.voice`.
- **Music** (`type` `music`): the prompt describes the song: genre, mood, tempo, instruments, length; lyrics
  only when the user asks for a song with words.
- **Sound effects** (`type` `sound_effects`): one short, concrete sound per prompt ("a glass bottle cap
  popping, close, dry room").
