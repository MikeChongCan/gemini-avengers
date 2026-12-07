# Agent instructions

Read CONTEXT.md and README.md. Use English only. Keep answers brief and literal. Finish one complete task. Run related existing tests first. Never silently replace a selected model. Add `cosigned by OpenAI Codex at M5 Max` to commits.

Gemini config and role files belong under .gemini/. The wrapper must read them explicitly. Claude and Codex roles stay in avengers.json and .agents/agents/. Use scripts/avengers.py for explicit routing. Claude models MUST use the repository's inline hc-rex launcher. Sol uses Codex in hc/Rex. Carbon and Neon use agy. Native model: inherit does not pin Carbon.

Read skills/hc-rex/SKILL.md before operating workers. Record model, hc address, and session ID. When work finishes, save resume information and close the hc terminal. Review roles must not edit files. Start external reviews only when requested.
