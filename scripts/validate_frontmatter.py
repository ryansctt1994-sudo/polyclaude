#!/usr/bin/env python3
"""Validate YAML frontmatter of skill and command markdown files.

Checks every .md under skills/ and commands/ that starts with a '---' block:
  - the block is terminated and parses as a YAML mapping
  - `description` is present and non-empty
  - skills/**/SKILL.md also has a non-empty `name`

Exit 0 when every file passes, 1 otherwise. Usage: validate_frontmatter.py [root]
"""
import os
import re
import sys

import yaml

SCAN_DIRS = ("skills", "commands")


def check(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not text.startswith("---"):
        return []  # no frontmatter (e.g. a reference doc): nothing to validate
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.DOTALL)
    if not m:
        return ["unterminated frontmatter block"]
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        msg = getattr(e, "problem", None) or str(e).splitlines()[0]
        return [f"invalid YAML: {msg}" + (f" (line {mark.line + 2})" if mark else "")]
    if not isinstance(data, dict):
        return ["frontmatter is not a YAML mapping"]
    errors = []
    required = ["description"]
    if os.path.basename(path) == "SKILL.md":
        required.insert(0, "name")
    for key in required:
        if not str(data.get(key) or "").strip():
            errors.append(f"missing or empty `{key}`")
    return errors


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    checked, failures = 0, 0
    for sub in SCAN_DIRS:
        for dirpath, _, filenames in os.walk(os.path.join(root, sub)):
            for name in sorted(filenames):
                if not name.endswith(".md"):
                    continue
                path = os.path.join(dirpath, name)
                rel = os.path.relpath(path, root)
                checked += 1
                for err in check(path):
                    print(f"::error file={rel}::{err}")
                    failures += 1
    print(f"Checked {checked} markdown files | errors: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
