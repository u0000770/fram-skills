#!/usr/bin/env python3
"""Build one ZIP per skill in dist/, ready to upload to Claude (Customize > Skills > Upload a skill).

Each ZIP holds the skill folder itself at its top level (<skill>/SKILL.md), which is what Claude expects.
The ZIPs are reproducible: files are sorted and given a fixed timestamp.

Usage: python3 tools/build_zips.py
Standard library only.
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins" / "fram-skills" / "skills"
DIST = ROOT / "dist"
SKIP = {"__pycache__", ".DS_Store"}
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def build(folder):
    target = DIST / f"{folder.name}.zip"
    files = sorted(p for p in folder.rglob("*") if p.is_file() and not (SKIP & set(p.parts)) and p.suffix != ".pyc")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info = zipfile.ZipInfo(str(p.relative_to(SKILLS)).replace("\\", "/"), FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes())
    return target, len(files)


def main():
    DIST.mkdir(exist_ok=True)
    for old in DIST.glob("*.zip"):
        old.unlink()
    for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        target, n = build(folder)
        print(f"{target.relative_to(ROOT)}  ({n} files)")


if __name__ == "__main__":
    main()
