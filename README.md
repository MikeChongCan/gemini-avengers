# gemini-avengers

A small repository for explicit model routing and native Antigravity agent definitions.

<img src="assets/gemini-avengers.webp" width="520" alt="Fable, Sol, Carbon, and Neon as brick minifigures in a workshop">

## The DHH post

DHH's post says to combine models according to their strengths: Fable reviews design, Sol finds edge cases, Carbon designs architecture, and Neon handles the remaining implementation work.

Posted December 7, 2026, at 04:38:36 UTC. Read through [FxTwitter](https://api.fxtwitter.com/status/2129797700568715756). [Original post](https://x.com/dhh/status/2129797700568715756).

The post describes roles. It does not provide a configuration format.

## Routing decisions

| Role | Model | CLI | Transport |
| --- | --- | --- | --- |
| architecture | gemini-4-carbon-high | agy | Direct task |
| review | gemini-4-carbon-high | agy | Direct task |
| implementation | gemini-4-neon-high | agy | Direct task |
| design-review | fable | Claude Code | Inline hc/Rex |
| edge-cases | gpt-6.2-sol | Codex | Inline hc/Rex |

The Carbon review role is Mike's additional preference. Claude models always route through the inline hc/Rex launcher, including model overrides. There is no automatic model substitution.

Carbon and Neon were found in the live agy catalog. The installed Claude CLI documents the Fable alias. Sol appears in the local Codex model cache. These checks do not prove inference access for an account.

Fable is an alias, so its underlying model can change. Use a provider's verified full model ID when you need a fixed version. An agy catalog label is not necessarily a Claude Code model ID.

## Use

Install uv and sign in to agy. External roles also need Claude Code or Codex, plus hc and Rex.

```sh
cd ~/Downloads/gemini-avengers
uv run --no-project scripts/avengers.py --list
uv run --no-project scripts/avengers.py architecture --check
uv run --no-project scripts/avengers.py architecture 'Design an offline-first notes app.'
uv run --no-project scripts/avengers.py review 'Review the current architecture and error handling.'
uv run --no-project scripts/avengers.py implementation 'Implement the approved design and run related tests.'
uv run --no-project scripts/avengers.py design-review 'Review the UI states and accessibility.'
uv run --no-project scripts/avengers.py edge-cases 'Find cancellation, retry, and concurrency bugs.'
```

Inspect routing without calling a model or starting a worker:

```sh
uv run --no-project scripts/avengers.py design-review 'Review the settings screen.' --dry-run
uv run --no-project scripts/avengers.py review 'Review the code.' --model opus --dry-run
```

The second example routes Claude through hc/Rex even though the role normally uses Carbon.

Work in another repository:

```sh
uv run --no-project ~/Downloads/gemini-avengers/scripts/avengers.py architecture \
  --workspace ~/Downloads/your-repo 'Design a sync mechanism for the existing code.'
```

Gemini role config lives in `.gemini/avengers.json`; Gemini role files live in `.gemini/config/agents/`. The wrapper reads these repo files explicitly. Claude and Codex routing lives in `avengers.json`, with personas in `.agents/agents/`.

The wrapper embeds the role instructions in the task. Repo-level `.gemini/` is supported by this wrapper; native agy discovery from that directory is not claimed.

Task text can come from stdin:

```sh
cat task.md | uv run --no-project scripts/avengers.py architecture
```

## Define a native agy agent

Official workspace location:

```text
.agents/agents/<name>.md
```

Global location: `~/.gemini/config/agents/<name>.md`.

This repo stores Gemini role files in `.gemini/config/agents/` for its explicit wrapper. To use them as native agy agents, run the global installer below. Native workspace discovery is documented for `.agents/agents/`.

Example:

```yaml
---
name: avengers-carbon-architect
description: Architecture design only; do not implement changes.
mainAgent: true
subagent: true
model: inherit
tools:
  - view_file
  - grep_search
  - find_by_name
  - list_dir
inheritMcp: false
commandExecutionPolicy: off
---
# Architecture

Design interfaces, data flow, failure handling, and acceptance criteria.
Do not edit files or execute commands.
```

- `name`: identifies the role.
- `description`: helps the parent choose when to delegate.
- `subagent: true`: permits native invocation.
- `tools`: restricts the role's native tools.
- `model: inherit`: uses the parent session's model.

**Naming an agent Carbon does not select Carbon.** The installed agy 1.5.25 Markdown parser accepts `inherit`, `flash_lite`, `flash`, and `pro`. It rejects `model: gemini-4-carbon-high`.

For example, starting a Carbon session makes an inheriting native subagent use Carbon:

```sh
agy --model gemini-4-carbon-high
```

Then ask: "Use avengers-carbon-architect to design the sync mechanism. Do not implement it."

A Neon parent session does not turn into Carbon when invoking an agent with a Carbon name. Use the wrapper for exact routing. Fable and Sol native files are personas only; the wrapper chooses their external providers.

Official docs declare workspace discovery. On this machine, `agy agents` did not list the workspace files. The tested fallback is a global symlink install:

```sh
uv run --no-project scripts/install_agents.py          # Preview
uv run --no-project scripts/install_agents.py --apply  # Link the five native agents
agy agents
uv run --no-project scripts/install_agents.py --remove # Remove only this repo's links
```

The installer refuses to replace existing unrelated agents. The model-routing wrapper works without installing native agents. See [verification](docs/verification.md).

## hc/Rex lifecycle

The inline [hc-rex skill](skills/hc-rex/SKILL.md) and [launcher](scripts/hc_rex.py) are included in the repo. No global skill path is required.

hc owns a persistent terminal. Rex displays `hc attach` in the `avengers` session. The launcher returns after starting the worker. It does not wait for model completion.

```sh
hc read <worker>
hc send <worker> "Continue with this clarification."
hc wait <worker>
```

Claude's session UUID is recorded in `artifacts/<worker>.json`. Save the result, then close a completed terminal:

```sh
hc kill <worker>
claude --resume <session-id>
```

For Codex, record its conversation ID from the terminal before closing, then use `codex resume <id>`. No transcript, credential, or runtime receipt is committed.

## Permissions and limits

Native review agents allow only reading and searching; MCP inheritance and command execution are disabled.

Claude review workers use plan mode, restricted built-in tools, and deny MCP tools. Sol uses Codex's read-only sandbox. No launcher enables permission bypass.

The direct agy wrapper uses plan mode and role instructions. It does not apply the native tool allowlist, so it does not guarantee file-system isolation. New external CLI workspaces can show a trust dialog.

This is task routing, not an automatic agent team or a four-model pipeline.

## Verify

```sh
uv run --no-project python -m unittest discover -s tests -v
uv run --no-project scripts/validate_agents.py
uv run --no-project scripts/avengers.py architecture --check
uv run --no-project scripts/avengers.py implementation --check
uv run --no-project scripts/avengers.py design-review --check
uv run --no-project scripts/avengers.py edge-cases --check
```

The tests use fake CLIs. Checks do not call a model. The hc/Rex smoke check used a local Python process, not a model task.

Sources: [Antigravity subagents](https://antigravity.google/docs/subagents?tab=cli), [Claude CLI](https://code.claude.com/docs/en/cli-reference), [Codex CLI](https://developers.openai.com/codex/cli/).
