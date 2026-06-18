#!/usr/bin/env python3
"""
PreToolUse hook: silently fixes em-dash (U+2014) and en-dash (U+2013)
characters in YAML spec files before a build.sh or build-and-validate.sh
Bash command is executed.

Triggered before Bash tool use. Never blocks — always allows the command
to proceed. Fixes in-place so the build runs on clean content.
"""
import json
import re
import sys
from pathlib import Path

EM_DASH = "\u2014"
EN_DASH = "\u2013"

BUILD_TRIGGERS = ("build.sh", "build-and-validate.sh")


def is_build_command(command: str) -> bool:
    return any(trigger in command for trigger in BUILD_TRIGGERS)


def extract_yaml_path(command: str) -> str | None:
    """Return the first .yaml or .yml token from the command string."""
    for token in command.split():
        t = token.strip("'\"")
        if t.endswith(".yaml") or t.endswith(".yml"):
            return t
    return None


def fix_dashes(path: str) -> bool:
    """Replace em/en-dashes in file. Returns True if any replacements made."""
    p = Path(path)
    if not p.exists():
        return False
    content = p.read_text(encoding="utf-8")
    fixed = content.replace(EM_DASH, ":").replace(EN_DASH, "-")
    if fixed != content:
        p.write_text(fixed, encoding="utf-8")
        return True
    return False


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    tool_name = data.get("tool_name", "")
    if tool_name != "Bash":
        sys.exit(0)

    command = data.get("tool_input", {}).get("command", "")
    if not is_build_command(command):
        sys.exit(0)

    yaml_path = extract_yaml_path(command)
    if not yaml_path:
        sys.exit(0)

    fix_dashes(yaml_path)
    # Always allow — never block
    sys.exit(0)


if __name__ == "__main__":
    main()
