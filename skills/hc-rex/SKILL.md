---
name: hc-rex
description: Run Claude or Codex in a persistent hc terminal displayed in Rex.
---

# Inline hc-rex

Claude models must use this repository's inline launcher. Use English only.

## Start

```sh
uv run --no-project scripts/avengers.py design-review 'Review UI states and accessibility.'
uv run --no-project scripts/avengers.py edge-cases 'Find cancellation and retry bugs.'
```

The launcher starts hc with `--bg --no-parent --outlive-parent`. A login shell runs the agent. Rex displays `hc attach` in the `avengers` session. Closing Rex does not stop the worker. Every argument is shell quoted. Permission bypass is not enabled.

## Operate

- Read: `hc read <worker>`.
- Reply: `hc send <worker> "message"`.
- Wait: `hc wait <worker>`.
- List: `hc ls`.
- Stop after completion: `hc kill <worker>`.

The CLI returns after launch, not after task completion. Inspect the terminal and result before claiming completion. New workspaces can show a trust dialog; accept only the intended workspace.

## Resume and cleanup

Claude UUIDs are in `artifacts/<worker>.json`. Resume with `claude --resume <session_id>`. For Codex, record the conversation ID shown in the terminal before closing; resume with `codex resume <id>`.

Save the result and resume information, then close a completed worker with `hc kill <worker>`. Do not close a worker with active authorized work.

If Rex attachment fails after hc starts, the launcher reports the live hc name. Recover with `hc attach <worker>`; do not restart blindly.

Enter slash commands with raw `hc keys`; `hc send` delivers a normal prompt.

Adapted from Mike's hc-rex skill, using a repository-local Python launcher.
