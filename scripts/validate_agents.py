#!/usr/bin/env python3
"""Validate native agent files with agy's actual plugin loader."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent


def main():
    with tempfile.TemporaryDirectory(prefix="gemini-avengers-validate-") as directory:
        plugin = Path(directory)
        (plugin / "plugin.json").write_text(json.dumps({
            "name": "gemini-avengers",
            "displayName": "Gemini Avengers",
            "version": "0.1.0",
            "description": "Explicit model routing and agent personas.",
        }))
        shutil.copytree(ROOT / ".agents" / "agents", plugin / "agents")
        return subprocess.run(["agy", "plugin", "validate", str(plugin), "--strict", "--json"]).returncode


if __name__ == "__main__":
    raise SystemExit(main())
