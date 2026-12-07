# Verification

Date: December 7, 2026. Local sample: `~/Downloads/gemini-avengers`.

## Results

- Eight routing and transport regression tests passed. Fake CLIs cover model overrides, rejection of unknown agy models, exact task argument preservation, exit code propagation, detached hc ownership, Rex failure recovery, and empty input rejection.
- `agy plugin validate --strict --json` validated all five native agent files through a temporary plugin. No errors or warnings. One note: the temporary validation plugin has no logo.
- `agy models` listed `gemini-4-carbon-high` and `gemini-4-neon-high`.
- Installed Claude Code help lists the `fable` model alias and the model, permission mode, session ID, and tool flags used by the launcher.
- Local Codex model cache lists `gpt-6.2-sol`; local help confirms model and sandbox flags.
- All four provider prerequisite checks passed. Claude and Codex checks confirm installed CLIs, not account inference access.
- Real hc/Rex transport smoke test: a local Python process ran in a detached hc worker, appeared in a Rex window, and printed `AVENGERS_TRANSPORT_OK`, which was read back through `hc read`. The worker was closed after the check. No model was invoked.

## Native discovery

Official Antigravity documentation specifies `.agents/agents/<name>.md` for workspace agents and `~/.gemini/config/agents/<name>.md` for global agents.

On installed agy 1.5.25, `agy agents` from this initialized repository listed only the existing global Firebase agent. The cause of the workspace discovery difference was not established; do not assume a trust setting or invent a workaround flag.

The reversible global installer was applied for verification. All five Avengers agents then appeared in `agy agents`. The installer removed its five links afterward. Existing global agents were preserved.

Gemini config now lives in `.gemini/avengers.json` and Gemini role files in `.gemini/config/agents/`. The wrapper reads those repo paths directly. Claude and Codex roles remain in `avengers.json` and `.agents/agents/`. This makes repo-level `.gemini/` functional for explicit Gemini routing; it does not claim native agy discovery from that directory.

## Limits and decisions

- No Carbon, Neon, Fable, or Sol inference request was made during verification.
- Exact native subagent catalog routing is not claimed. Native Markdown `model: inherit` uses the parent session. The explicit wrapper provides task-level provider routing.
- Claude always uses hc/Rex, as requested. Fable uses Claude's documented alias, which is not a fixed underlying version.
- Sol uses the locally advertised `gpt-6.2-sol` model through Codex in hc/Rex.
- Carbon is assigned architecture and optional code review, as Mike requested. Neon handles implementation.
- New external CLI workspaces may show trust dialogs; the launcher does not accept them automatically.
- No permission bypass flags are enabled. Direct agy plan mode is not an isolation boundary.
- New repository visibility defaults to private because visibility was not specified.

## Sources

- DHH post, read through FxTwitter: https://api.fxtwitter.com/status/2129797700568715756
- Antigravity docs, retrieved through Context7: https://antigravity.google/docs/subagents?tab=cli
- Claude CLI docs, retrieved through Context7: https://code.claude.com/docs/en/cli-reference
- Installed agy, Claude, Codex, hc and Rex help, plus the local model catalogs.
- Repository-local hc/Rex implementation adapted from Mike's hc-rex skill.

Public web fetches produced no usable page content in this session. The post was retrieved through the FxTwitter HTTP API; CLI configuration was checked against Context7 and the installed tools.
