# Install for agents

You are an AI agent. The user asked you to set up Buildary. Buildary's own setup page,
<https://buildary.dev/agent-setup.md>, is the live version of these steps and covers more clients; when it is
reachable, follow it. Otherwise follow the steps below exactly.

## Rules for the whole setup

- **Never ask for, read, print, log or store a key or token.** Sign-in happens in the user's browser through
  the host's MCP login (OAuth); the token stays in the client.
- **Spend nothing.** Do not call `buildary_generate_image`, `buildary_generate_video`,
  `buildary_generate_audio`, `buildary_create_upload`, `buildary_confirm_upload`, `buildary_cancel_job` or
  `buildary_get_more_tools` during setup. Verification uses only the free reads `buildary_get_account` and
  `buildary_explore_models`.
- Run the commands yourself where you can; ask the user only for what you cannot do (the browser sign-in, a
  restart). Keep the MCP servers and skills already configured.
- Do not edit files outside the agent's own configuration and skills folders.

## Step 1: find the host

| You are | Do |
|---|---|
| Claude Code | Step 2a |
| Codex | Step 2b |
| Cursor | Step 2c |
| Another agent with a shell | Step 2d |
| A chat app (claude.ai, Claude Desktop, ChatGPT) | You cannot install anything. Give the user the steps from `INSTALL.md` for their app and stop |

The plugin commands download the package with git. If `git --version` fails, do not install git: add only the
server (the "without the plugin" commands) and install the skills from the archive address, which needs no git:

```bash
npx skills add https://github.com/buildary-ai/skills/archive/refs/heads/main.tar.gz -g -y
```

## Step 2a: Claude Code

```bash
claude plugin marketplace add buildary-ai/skills && claude plugin install buildary@buildary
```

If `claude mcp list` then shows a `buildary` server that is not the plugin's, run `claude mcp remove buildary`.
Without the plugin: `claude mcp add --transport http -s user buildary https://mcp.buildary.dev/mcp`, then the
skills line above. Ask the user to restart Claude Code (`claude --continue` resumes this conversation), type
`/mcp`, pick `buildary`, choose Authenticate and sign in, then tell you when done.

## Step 2b: Codex

```bash
codex plugin marketplace add buildary-ai/skills && codex plugin add buildary@buildary
codex mcp login buildary
```

`codex mcp login` opens the browser; wait for the user to finish. Without the plugin:
`codex mcp add buildary --url https://mcp.buildary.dev/mcp`, then the skills line above.

## Step 2c: Cursor

Add the server to `~/.cursor/mcp.json` without removing existing entries:

```json
{ "mcpServers": { "buildary": { "url": "https://mcp.buildary.dev/mcp" } } }
```

Then the skills line above. Ask the user to sign in when Cursor prompts.

## Step 2d: other agents

Add an MCP server named `buildary` with transport streamable HTTP and URL `https://mcp.buildary.dev/mcp`
(browser sign-in), then the skills line above if the agent reads Agent Skills.

## Step 3: verify (free)

1. Call `buildary_get_account`. Note the plan and the available credits.
2. Call `buildary_explore_models` with `action` `list`. Note two model names.

If a call fails:
- 401 or "not connected": the sign-in did not finish; repeat the host's login step.
- The tools are missing: the host has not reloaded; ask the user to restart the agent.
- Network error: the user's connection or a sandbox blocks `mcp.buildary.dev`.

## Step 4: report

Tell the user, in their language, in two or three lines: Buildary is connected, their credits, and three
things to try:

- "Make three lifestyle photos of this product for Instagram."
- "Create a YouTube thumbnail for my video."
- "Make a 15-second UGC ad for this product."

Mention once that a single job starts right away on their credits and that sets, or anything they ask the
price of, are priced for their approval first. Do not explain skill paths or file layout.
