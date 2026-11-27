#!/usr/bin/env python3
"""Structural and readability check of a fram-charter charter.md file.

Checks that the header lines and required sections are present and filled,
that no template placeholders are left, that internal skill vocabulary has not
leaked into the body of the charter (it belongs only in the appendix and the
decision log), and that anything marked as undecided is listed under
"Points still to be agreed". It does not judge the quality of the content.

Usage: python3 check_charter.py charter.md
Exit code 0 if no problems were found, 1 otherwise.
"""
import re
import sys

REQUIRED_SECTIONS = [
    "Aim",
    "Background",
    "Objectives",
    "Scope",
    "How significance is judged",
    "Approach",
    "Outputs",
    "Timescale and resources",
    "Handling and sensitivities",
    "Points still to be agreed",
    "Appendix",
]
REQUIRED_HEADERS = ["Version", "Status", "Date"]

# Vocabulary that belongs to the skill's internal workings, not to the document
# the sponsor reads. Allowed in the appendix only.
JARGON = [
    r"\bGAP\b",
    r"Human \((open|structured)",
    r"Not captured",
    r"Not assessed",
    r"Source labels",
    r"challenge pass",
    r"AI reframe",
]

UNDECIDED = re.compile(
    r"to be agreed|to be confirmed|not yet (decided|agreed|assessed|confirmed|been decided)|awaiting a decision",
    re.I,
)


def split_sections(text):
    """Return ordered list of (heading, [lines]) for '## ' headings."""
    sections = []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.*\S)\s*$", line)
        if m:
            sections.append((m.group(1), []))
        elif sections:
            sections[-1][1].append(line)
    return sections


def find_section(sections, prefix):
    for heading, body in sections:
        if heading.startswith(prefix):
            return heading, body
    return None, None


def main(path):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"ERROR: cannot read {path}: {exc}")
        return 1

    problems = []
    sections = split_sections(text)

    for header in REQUIRED_HEADERS:
        if not re.search(rf"^\*\*{re.escape(header)}:\*\*\s*\S", text, re.M):
            problems.append(f"missing or empty header line: {header}")

    found = 0
    for prefix in REQUIRED_SECTIONS:
        heading, body = find_section(sections, prefix)
        if heading is None:
            problems.append(f"missing section: {prefix}")
            continue
        found += 1
        if not any(l.strip() for l in body):
            problems.append(f"empty section: {heading}")

    lines = text.splitlines()
    for lineno, line in enumerate(lines, start=1):
        if re.search(r"\[[^\]\n]+\](?!\()", line):
            problems.append(f"line {lineno}: unfilled placeholder in square brackets")
        if "<!--" in line:
            problems.append(f"line {lineno}: leftover comment or instruction marker")

    # Split the document into body and appendix for the jargon check
    appendix_heading, appendix_body = find_section(sections, "Appendix")
    body_text = text
    if appendix_heading is not None:
        idx = text.find(f"## {appendix_heading}")
        if idx != -1:
            body_text = text[:idx]
    for pattern in JARGON:
        for m in re.finditer(pattern, body_text):
            lineno = body_text[: m.start()].count("\n") + 1
            problems.append(
                f"line {lineno}: internal wording '{m.group(0)}' in the body "
                f"(keep it to the appendix or the decision log)"
            )

    if appendix_heading is not None:
        if not re.search(r"fram-charter skill v\d", "\n".join(appendix_body)):
            problems.append("appendix does not record the skill version that produced the charter")

    # Undecided items must be listed
    points_heading, points_body = find_section(sections, "Points still to be agreed")
    points_items = [l for l in (points_body or []) if re.match(r"^\s*\d+\.\s*\S", l)]
    outside_points = body_text
    if points_heading is not None:
        pstart = body_text.find(f"## {points_heading}")
        if pstart != -1:
            outside_points = body_text[:pstart]
    undecided_hits = len(UNDECIDED.findall(outside_points))
    if undecided_hits and not points_items:
        problems.append("items are marked as undecided but 'Points still to be agreed' lists none")

    print(f"File: {path}")
    print(f"Required sections found: {found}/{len(REQUIRED_SECTIONS)}")
    print(f"Undecided items mentioned in the body: {undecided_hits}")
    print(f"Items listed under 'Points still to be agreed': {len(points_items)}")

    if problems:
        print("\nProblems:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("\nNo problems found. (This does not assess content quality.)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
