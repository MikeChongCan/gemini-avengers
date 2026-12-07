#!/usr/bin/env python3
"""Link this repo's native agents globally, without replacing existing files."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser()
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--apply", action="store_true", help="Create owned symlinks.")
    actions.add_argument("--remove", action="store_true", help="Remove only this repo's symlinks.")
    args = parser.parse_args()
    target = Path.home() / ".gemini" / "config" / "agents"
    sources = sorted((ROOT / ".gemini/config/agents").glob("*.md"))
    sources += sorted((ROOT / ".agents/agents").glob("*.md"))
    pairs = [(source, target / source.name) for source in sources]
    for source, dest in pairs:
        owned = dest.is_symlink() and dest.resolve() == source.resolve()
        if (dest.exists() or dest.is_symlink()) and not owned:
            parser.error("Refusing to replace an existing agent: " + str(dest))
    if args.apply:
        target.mkdir(parents=True, exist_ok=True)
    for source, dest in pairs:
        if args.remove:
            if dest.is_symlink() and dest.resolve() == source.resolve():
                dest.unlink()
                print("Removed " + str(dest))
        elif args.apply:
            if not dest.is_symlink():
                dest.symlink_to(source)
            print("Linked " + str(dest))
        else:
            print(str(dest) + " -> " + str(source))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
