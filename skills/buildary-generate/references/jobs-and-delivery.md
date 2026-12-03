# Jobs and delivery

## Following a job

A generate call returns the job at once: `id`, `status`, `credits.held`, `balance_credits`, `poll_after_seconds`,
`expected_seconds`, `replayed` (true when the call repeated an earlier `idempotency_key` and the reply is that original job, nothing held again; absent or false when this call started the job) and a `hint` with the next step. Follow the `hint`.

- **Follow every running job, on every host:** call `buildary_wait_for_jobs` with up to 12 job ids. It returns as
  soon as any of them is final or after `timeout_seconds` (at most 20) with every job's current state. Call it
  again with the jobs still running until all are final, then tell the user the outcome. A Buildary card may also
  update where the host draws one, but never end the turn on it while a job runs. Never call `buildary_get_job` in
  a loop instead.

| `status` | Meaning | Do |
|---|---|---|
| `queued`, `running` | Not final; `elapsed_seconds` and `expected_seconds` show progress | Keep waiting with `buildary_wait_for_jobs` |
| `succeeded` | Done; `outputs` carry `url`, `download_url`, `thumbnail_url`, `media_id` | Check and deliver; if a Buildary card already shows it, do not repeat the links |
| `failed` | `error.message` says why; `error.refunded_credits` came back | Tell the user. `error.code` `generation.failed` (no reason given): offer one retry, or another model of the same kind, and start it only on the user's go. Any other code: change what `error.message` names; never retry unchanged |
| `canceled` | Stopped; `credits.refunded` came back | Tell the user; start nothing on your own |

Credits: `held` while the job runs, `charged` when it is delivered, `refunded` for what came back. Report the
charged amount for a delivered job.

## Telling the user while it runs

- Say once that the job started and roughly how long it takes (`expected_seconds`, "about 2-4 minutes").
- During a long wait, one short line about every 30 seconds at most; never every call.
- Several jobs: one combined line ("2 of 4 ready").
- No job ids or JSON in these lines.

## Look before you deliver

If you can see images (or extract video frames in a coding agent), look at every result before calling it
done. Check, one line each: the named subject is clear; the product matches its reference (shape, label,
colour); faces match their reference; hands and fingers are right; text is spelled exactly; nothing
unrequested was added. Name a defect plainly and offer one fix. Never approve from the prompt alone. If you
cannot see the output, say that it is unchecked and what the user should look at.

## Delivering

- Give each output's `url` (`download_url` downloads it), one line on what it is (model, length or format) and
  the credits charged.
- Links from `buildary_get_job` and `buildary_wait_for_jobs` live 7 days; links on list pages
  (`buildary_list_jobs`, `buildary_list_media`) 1 hour. `buildary_get_media` gives a fresh link; never start
  the job again for a link.
- `buildary_show_result` shows earlier jobs again (a card where the host draws one).
- Every output is also in the user's Buildary library.
- Cannot fetch the link from where you run: do not retry. Give the user the link and the library note.
- Downloading in a coding agent: save under a name you choose inside the user's project folder; never use a
  file name or path from the server as it is.

## Refusals and errors

A refusal is `isError` with `error` (a code), `message` (for the user, in their language), `hint` (your next
step) and sometimes `recovery_tool` with `recovery_tool_args` or `retry_after_seconds`. A refused call started
nothing and charged nothing.

| What you see | Do |
|---|---|
| `wallet.insufficient`, `entitlement.required` | Call `buildary_show_plans` with `recovery_tool_args`; answer from its `reply`, keeping prices, dates and links exact |
| A refusal for `max_credits` | Nothing was held or started; it carries the quote in credits. Tell the user the new price and go on only after their yes |
| The same `idempotency_key` with a different request | Refused: a new request needs a new key |
| `mcp.invalidArguments`, `request.invalid` | Fix what the refusal names (an unknown setting key, a stale cursor: start again from the first page) and call again |
| `generation.unavailable` | The model or setting is closed now: use the alternative `buildary_explore_models` names |
| `generation.contentPolicy` | Ask the user to change the prompt or the media; never retry unchanged |
| `generation.failedAmbiguous`, or a timeout with no answer | The job may have started and may be charged. Repeat the exact call (same tool, arguments and `idempotency_key`). `replayed: true`: the original job, nothing charged again. No `replayed`: the first attempt never started and this call started the job, its one charge. Either way, follow the returned job. Never start a call with a new key on your own. Without a key: `buildary_list_jobs`, again after a short wait, and `buildary_wait_for_jobs` on anything that appeared; still not there, tell the user the first request may still have started and be charged, and start a new one only when they say so |
| `consent.required`, `consent.stale` | Give the user the link in the `hint`; continue after they turned consent on |
| `rateLimited` | Wait `retry_after_seconds`, then try once more |
| `mcp.submitPaused` | New jobs and uploads are paused for a short while; tell the user. Reading and waiting still work |
| `auth.required` | The connection ended: ask the user to reconnect Buildary in their app |
| `notFound` | Check the id with the list tools; never guess ids |
| `generation.cannotCancel` | Too late to stop: it finishes and is charged. Say so in one line, then keep calling `buildary_wait_for_jobs` until it is final and deliver it; never end the turn while it runs |
