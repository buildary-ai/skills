# Install

Two parts: the **Buildary MCP connection** (the tools; you sign in with your Buildary account in the browser,
no key) and the **skills** (the know-how). The plugin installs both. Pick your agent below; the same steps,
with buttons, are on <https://buildary.dev/mcp>.

MCP address: `https://mcp.buildary.dev/mcp`

## Claude Code

Plugin (MCP + skills, updates with the plugin version):

```bash
claude plugin marketplace add buildary-ai/skills
claude plugin install buildary@buildary
```

Restart Claude Code, run `/mcp`, choose `buildary`, choose Authenticate and sign in. Skills are then available
as `/buildary:buildary-generate`, `/buildary:buildary-thumbnail` and so on, and load on their own when a
request matches. If you added Buildary earlier with `claude mcp add`, remove that one with
`claude mcp remove buildary` so the plugin's connection is the only one.

Without the plugin:

```bash
claude mcp add --transport http -s user buildary https://mcp.buildary.dev/mcp
claude mcp login buildary
npx skills add https://github.com/buildary-ai/skills/archive/refs/heads/main.tar.gz -g -y
```

## Codex

```bash
codex plugin marketplace add buildary-ai/skills && codex plugin add buildary@buildary
codex mcp login buildary
```

Without the plugin: `codex mcp add buildary --url https://mcp.buildary.dev/mcp`, then the skills with the
`npx skills add` line above.

## Cursor

From the install link on <https://buildary.dev/mcp>, or by hand: add to `~/.cursor/mcp.json`

```json
{ "mcpServers": { "buildary": { "url": "https://mcp.buildary.dev/mcp" } } }
```

then add the skills with the `npx skills add` line above and sign in when Cursor asks.

## VS Code

```bash
code --add-mcp '{"name":"buildary","type":"http","url":"https://mcp.buildary.dev/mcp"}'
```

Press **Authenticate** when VS Code asks and sign in; then add the skills with the `npx skills add` line above.

## Any agent that reads Agent Skills (skills.sh)

```bash
npx skills add https://github.com/buildary-ai/skills/archive/refs/heads/main.tar.gz -g -y   # all skills
npx skills add buildary-ai/skills --skill buildary-thumbnail                              # one skill (needs git)
```

The archive address needs no git. Without npx (no Node.js), curl and tar come with Windows 10 and later, macOS
and Linux; run the two lines one after the other, then copy each folder in `skills-main/skills/` into the
agent's skills folder (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`, Cursor `~/.cursor/skills/`):

```bash
curl -fsSL -o buildary-skills.tar.gz https://github.com/buildary-ai/skills/archive/refs/heads/main.tar.gz
tar -xzf buildary-skills.tar.gz
```

The skills need the Buildary MCP connected in the same agent.

## claude.ai, Claude Desktop

Open <https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Buildary&connectorUrl=https%3A%2F%2Fmcp.buildary.dev%2Fmcp>,
press **Add**, then **Connect**, and sign in. By hand: **Customize › Connectors › + Add › Add custom
connector**, address `https://mcp.buildary.dev/mcp`. Every plan works; Free plans can add one custom
connector; on Team and Enterprise an organization owner adds it. A file attached to the conversation cannot be
passed to Buildary: put it in your Buildary library first.

## ChatGPT

Custom MCP servers are available on ChatGPT Business, Enterprise and Edu, on the web: open
<https://chatgpt.com/plugins>, press **+**, choose **Add custom MCP server**, name it Buildary, paste the MCP
address, choose OAuth, create the plugin and sign in. The skills are not loaded in ChatGPT; the Buildary
server's own instructions apply.

## Check the connection (free)

Ask your agent: "What is my Buildary balance, and which video models can I use?" It should call
`buildary_get_account` and `buildary_explore_models`; neither charges anything.

## Update

Claude Code and Codex update an installed plugin when its `version` changes. `npx skills add` again
refreshes copied skills.
