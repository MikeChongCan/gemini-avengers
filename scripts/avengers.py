#!/usr/bin/env python3
"""Explicit routing. Claude always uses the inline hc/Rex launcher."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
from hc_rex import launch

ROOT = Path(__file__).resolve().parent.parent


def resolve_provider(role, model, override=None):
    if model in {"fable", "opus", "sonnet", "haiku"} or model.startswith("claude-"):
        if override and override != "claude":
            raise ValueError("Claude models must use Claude Code through hc/Rex.")
        return "claude"
    return override or role["provider"]


def command_for(provider, model, mode, prompt, session_id):
    if provider == "agy":
        return [os.environ.get("AVENGERS_AGY_BIN", "agy"),
                "--model", model, "--mode", mode, "--print", prompt]
    if provider == "claude":
        command = ["claude", "--model", model, "--session-id", session_id,
                   "--permission-mode", "plan" if mode == "plan" else "acceptEdits"]
        if mode == "plan":
            command += ["--tools", "Read,Grep,Glob", "--disallowedTools", "mcp__*"]
        return command + ["--", prompt]
    return ["codex", "--model", model, "--sandbox",
            "read-only" if mode == "plan" else "workspace-write", "--", prompt]


def main():
    parser = argparse.ArgumentParser(description="Route one Avengers task to a selected model.")
    parser.add_argument("role", nargs="?")
    parser.add_argument("prompt", nargs="?", help="Task text; stdin is used when omitted.")
    parser.add_argument("--workspace", type=Path, default=ROOT)
    parser.add_argument("--provider", choices=["agy", "claude", "codex"])
    parser.add_argument("--model", help="Explicit provider model ID or supported alias.")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Print routing without a worker.")
    parser.add_argument("--check", action="store_true", help="Check prerequisites; no inference.")
    args = parser.parse_args()
    roles = {}
    for config, agent_dir in [(ROOT / ".gemini/avengers.json", ROOT / ".gemini/config/agents"),
                              (ROOT / "avengers.json", ROOT / ".agents/agents")]:
        for name, role in json.loads(config.read_text())["roles"].items():
            roles[name] = dict(role, agent_dir=agent_dir)
    if args.list:
        for name, role in roles.items():
            print(name + "\t" + role["provider"] + "\t" + role["model"])
        return 0
    if args.role not in roles:
        parser.error("Choose a valid role; use --list.")
    role = roles[args.role]
    model = args.model or role["model"]
    try:
        provider = resolve_provider(role, model, args.provider)
    except ValueError as error:
        parser.error(str(error))
    workspace = args.workspace.expanduser().resolve()
    if not workspace.is_dir():
        parser.error("--workspace must be an existing directory.")
    persona = (role["agent_dir"] / (role["agent"] + ".md")).read_text()
    sections = persona.split("---", 2)
    if len(sections) != 3:
        parser.error("Agent file is missing YAML frontmatter.")
    prompt = args.prompt
    if not args.check and prompt is None:
        if sys.stdin.isatty():
            parser.error("Provide a task or pipe it through stdin.")
        prompt = sys.stdin.read()
    if not args.check and not prompt.strip():
        parser.error("Task must not be empty.")
    session_id = str(uuid.uuid4())
    command = command_for(provider, model, role["mode"],
                          sections[2].strip() + "\n\n# User task\n" + (prompt or "").strip(),
                          session_id)
    name = "avengers-" + args.role[:12] + "-" + uuid.uuid4().hex[:6]
    if args.dry_run:
        print(json.dumps({"provider": provider, "model": model,
                          "workspace": str(workspace),
                          "transport": "direct" if provider == "agy" else "hc-rex",
                          "worker": None if provider == "agy" else name,
                          "argv": command}, indent=2))
        return 0
    if provider == "agy":
        try:
            catalog = subprocess.run([command[0], "models"], cwd=workspace, text=True,
                                     capture_output=True, check=True, timeout=30)
        except (OSError, subprocess.SubprocessError) as error:
            print("Cannot read agy models: " + str(error), file=sys.stderr)
            return 2
        available = {line.split("\t", 1)[0].strip() for line in catalog.stdout.splitlines()}
        if model not in available:
            print("Model is absent from the current agy catalog: " + model, file=sys.stderr)
            return 2
    else:
        for tool in (provider, "hc", "rex"):
            if not shutil.which(tool):
                print("Required CLI is missing: " + tool, file=sys.stderr)
                return 2
    if args.check:
        detail = "catalog model found" if provider == "agy" else "CLIs found; model access untested"
        print(args.role + ": " + provider + " / " + model + " (" + detail + ")")
        return 0
    if provider == "agy":
        try:
            return subprocess.run(command, cwd=workspace).returncode
        except OSError as error:
            print("Cannot start agy: " + str(error), file=sys.stderr)
            return 2
    receipt = {"role": args.role, "provider": provider, "model": model,
               "worker": name, "workspace": str(workspace),
               "session_id": session_id if provider == "claude" else None,
               "status": "starting"}
    artifacts = ROOT / "artifacts"
    artifacts.mkdir(exist_ok=True)
    receipt_path = artifacts / (name + ".json")
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    try:
        launch(name, workspace, command)
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        receipt["status"] = "launch_error"
        receipt["error"] = str(error)
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
        print(str(error), file=sys.stderr)
        return 2
    receipt["status"] = "started"
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))
    print("Read: hc read " + name + "\nWait: hc wait " + name + "\nStop after completion: hc kill " + name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
