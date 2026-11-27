#!/usr/bin/env python3
"""Check every skill against the Agent Skills format, and the plugin and marketplace files.

Usage: python3 tools/check_skills.py
Exit code 0 if no errors (notes are allowed), 1 otherwise. Standard library only.
Format: https://agentskills.io/specification
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "fram-skills"
SKILLS = PLUGIN / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
RECOMMENDED_MAX_LINES = 500

errors, notes = [], []


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fields, key = {}, None
    for line in m.group(1).splitlines():
        top = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$", line)
        if top:
            key, value = top.group(1), top.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            fields[key] = value
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def check_skill(folder):
    where = folder.name
    md = folder / "SKILL.md"
    if not md.is_file():
        errors.append(f"{where}: no SKILL.md")
        return
    text = md.read_text(encoding="utf-8")
    fm = frontmatter(text)
    if fm is None:
        errors.append(f"{where}: SKILL.md does not start with YAML frontmatter between --- lines")
        return
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not name:
        errors.append(f"{where}: name is missing")
    elif len(name) > 64 or not NAME_RE.match(name):
        errors.append(f"{where}: name '{name}' must be 1-64 lowercase letters, digits and single hyphens")
    elif name != folder.name:
        errors.append(f"{where}: name '{name}' must match the folder name")
    if not desc:
        errors.append(f"{where}: description is missing")
    elif len(desc) > 1024:
        errors.append(f"{where}: description is {len(desc)} characters (maximum 1024)")
    extra = set(fm) - SPEC_KEYS
    if extra:
        notes.append(f"{where}: frontmatter keys outside the specification: {', '.join(sorted(extra))}")
    lines = text.count("\n")
    if lines > RECOMMENDED_MAX_LINES:
        notes.append(f"{where}: SKILL.md has {lines} lines (the specification recommends under {RECOMMENDED_MAX_LINES})")
    return name


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path.relative_to(ROOT)}: missing")
    except json.JSONDecodeError as e:
        errors.append(f"{path.relative_to(ROOT)}: invalid JSON ({e})")
    return None


def main():
    folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    if not folders:
        errors.append("no skill folders found under plugins/fram-skills/skills/")
    names = [check_skill(f) for f in folders]

    plugin = load_json(PLUGIN / ".claude-plugin" / "plugin.json")
    market = load_json(ROOT / ".claude-plugin" / "marketplace.json")
    if plugin is not None and not plugin.get("name"):
        errors.append("plugin.json: name is missing")
    if market is not None:
        for field in ("name", "owner", "plugins"):
            if field not in market:
                errors.append(f"marketplace.json: '{field}' is missing")
        for i, entry in enumerate(market.get("plugins", [])):
            src = entry.get("source", "")
            if isinstance(src, str):
                if ".." in src:
                    errors.append(f"marketplace.json plugins[{i}]: source must not contain '..'")
                elif not (ROOT / src).is_dir():
                    errors.append(f"marketplace.json plugins[{i}]: source '{src}' does not exist")
            if plugin is not None and entry.get("name") != plugin.get("name"):
                errors.append(f"marketplace.json plugins[{i}]: name '{entry.get('name')}' differs from plugin.json name '{plugin.get('name')}'")

    print(f"Checked {len(folders)} skills: {', '.join(n for n in names if n)}")
    for n in notes:
        print(f"note:  {n}")
    for e in errors:
        print(f"ERROR: {e}")
    print("OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
