#!/usr/bin/env python3
"""Inline hc-rex: hc owns the process; Rex displays hc attach."""
import re
import shlex
import shutil
import subprocess


def launch(name, workspace, command, session="avengers"):
    if not re.fullmatch(r"[a-z0-9_-]{1,32}", name):
        raise ValueError("Worker names need 1-32 lowercase letters, digits, _ or -.")
    for tool in ("hc", "rex"):
        if not shutil.which(tool):
            raise RuntimeError("Required CLI is missing: " + tool)
    existing = subprocess.run(["hc", "ls"], capture_output=True, text=True, check=True)
    if re.search(r'(?<![a-z0-9_-])' + re.escape(name) + r'(?![a-z0-9_-])', existing.stdout):
        raise RuntimeError("Worker already exists: " + name)
    shell = shutil.which("zsh") or shutil.which("bash")
    if not shell:
        raise RuntimeError("A login shell is required.")
    subprocess.run(
        ["hc", "run", "--bg", "--no-parent", "--outlive-parent",
         "--name", name, "--cwd", str(workspace), "--", shell, "-lic", shlex.join(command)],
        check=True, stdout=subprocess.DEVNULL,
    )
    try:
        listing = subprocess.run(["rex", "ls"], capture_output=True, text=True, check=True)
        sessions = {line.split()[0] for line in listing.stdout.splitlines() if line.split()}
        if session in sessions:
            rex = ["rex", "window", "new", "-s", session, name,
                   "--focus=false", "--keep-open", "--", "hc", "attach", name]
        else:
            rex = ["rex", "new", session, "--window", name,
                   "--keep-open", "--", "hc", "attach", name]
        subprocess.run(rex, check=True, stdout=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError) as error:
        raise RuntimeError(
            "hc worker is running but Rex attachment failed. Recover with: hc attach "
            + name + "; stop with: hc kill " + name
        ) from error
    return name
