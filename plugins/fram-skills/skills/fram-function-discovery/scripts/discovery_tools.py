#!/usr/bin/env python3
"""Checks and readable views for the fram-function-discovery skill.

Two data files are the record:
  evidence-register.json     the sources the analysis relies on
  prototype-functions.json   the prototype function list, its gaps and decisions

Commands:
  check  REGISTER LIST            structural and consistency checks, plus a coverage summary
  views  REGISTER LIST [OUTDIR]   write evidence-register.md and prototype-function-list.md

The checks are deliberately mechanical. They confirm that every function cites a
registered source and location, that nothing thin or inferred goes unreported as a
gap, and that gap decisions carry reasons. They do not judge whether the functions
are right. Exit code 0 means no errors; warnings do not change the exit code.
"""
import json
import os
import sys
from collections import defaultdict

KINDS = {"document", "record", "testimony", "observation", "diagram", "data"}
BASES = {"imagined", "done", "mixed"}
TIERS = {"evidenced", "implied"}
FSTATUS = {"proposed", "held", "dropped"}
GAP_TYPES = {"silent_area", "implied_only", "single_source", "no_work_as_done", "other"}
DISPOSITIONS = {"open", "fill", "accept", "narrow_scope"}
PERSONAL = {"none", "present", "unknown"}

KIND_LABEL = {
    "document": "Document",
    "record": "Record of work done",
    "testimony": "Testimony",
    "observation": "Observation",
    "diagram": "Diagram",
    "data": "Data",
}
BASIS_LABEL = {
    "imagined": "How the work is meant to be done",
    "done": "How the work is actually done",
    "mixed": "Both",
}
TIER_LABEL = {
    "evidenced": "Described in the evidence",
    "implied": "Inferred, not directly described",
}
GAP_LABEL = {
    "silent_area": "No evidence yet for this part of the scope",
    "implied_only": "Inferred, not directly described",
    "single_source": "Rests on one origin only",
    "no_work_as_done": "Only shows how the work is meant to be done",
    "other": "Other",
}
DISP_LABEL = {
    "open": "Awaiting a decision",
    "fill": "To be filled with more evidence",
    "accept": "Accepted as a limit",
    "narrow_scope": "Scope to be narrowed",
}


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), None
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"
    except json.JSONDecodeError as exc:
        return None, f"{path} is not valid JSON: {exc}"


def need(obj, keys, where, errors):
    for k in keys:
        if k not in obj or obj[k] is None or obj[k] == "":
            errors.append(f"{where}: missing or empty '{k}'")


def analyse(reg, lst):
    errors, warnings = [], []

    # ---- register -------------------------------------------------------
    if not isinstance(reg.get("register_version"), int):
        errors.append("register: 'register_version' must be a whole number")
    sources = {}
    for i, s in enumerate(reg.get("sources", []), 1):
        where = f"source #{i}"
        need(s, ["id", "title", "kind", "basis", "origin", "independence_group",
                 "date", "how_obtained", "personal_data", "status"], where, errors)
        sid = s.get("id")
        if sid:
            where = f"source {sid}"
            if sid in sources:
                errors.append(f"{where}: duplicate id")
            sources[sid] = s
        if s.get("kind") not in KINDS:
            errors.append(f"{where}: kind must be one of {sorted(KINDS)}")
        if s.get("basis") not in BASES:
            errors.append(f"{where}: basis must be one of {sorted(BASES)}")
        if s.get("status") not in {"active", "withdrawn"}:
            errors.append(f"{where}: status must be 'active' or 'withdrawn'")
        if s.get("status") == "withdrawn" and not s.get("withdrawn_reason"):
            errors.append(f"{where}: withdrawn without a reason")
        if not isinstance(s.get("scope_areas"), list) or not s.get("scope_areas"):
            errors.append(f"{where}: scope_areas must be a non-empty list")
        pd = s.get("personal_data")
        if pd not in PERSONAL:
            errors.append(f"{where}: personal_data must be one of {sorted(PERSONAL)}")
        elif pd == "unknown":
            errors.append(f"{where}: personal data status is unknown; assess it before registering the source")
        elif pd == "present" and not s.get("handling"):
            errors.append(f"{where}: personal data is present but no handling statement is recorded")
        if s.get("kind") in {"testimony", "observation", "record"} and s.get("basis") == "imagined":
            warnings.append(f"{where}: a {s['kind']} normally shows how work is actually done; check the classification")
        if s.get("kind") in {"document", "diagram"} and s.get("basis") == "done":
            warnings.append(f"{where}: a {s['kind']} classed as 'actually done'; check it describes observed practice and not the procedure")
        if s.get("kind") == "testimony" and s.get("recorded") is None:
            warnings.append(f"{where}: testimony without a 'recorded' flag (is it written down anywhere?)")
    active = {sid for sid, s in sources.items() if s.get("status") == "active"}

    # ---- list header ----------------------------------------------------
    need(lst, ["list_version", "charter_version", "granularity"], "list", errors)
    areas = lst.get("scope_areas")
    if not isinstance(areas, list) or not areas:
        errors.append("list: 'scope_areas' must be a non-empty list (copy them from the charter)")
        areas = []
    if lst.get("register_version") != reg.get("register_version"):
        errors.append(
            f"list was built on register version {lst.get('register_version')} "
            f"but the register is now version {reg.get('register_version')}; re-check the list"
        )

    # ---- functions ------------------------------------------------------
    funcs = {}
    for i, f in enumerate(lst.get("functions", []), 1):
        where = f"function #{i}"
        need(f, ["id", "name", "description", "scope_area", "performed_by", "tier", "status"], where, errors)
        fid = f.get("id")
        if fid:
            where = f"function {fid}"
            if fid in funcs:
                errors.append(f"{where}: duplicate id")
            funcs[fid] = f
        if not isinstance(f.get("foreground"), bool):
            errors.append(f"{where}: 'foreground' must be true or false")
        if f.get("tier") not in TIERS:
            errors.append(f"{where}: tier must be one of {sorted(TIERS)}")
        if f.get("status") not in FSTATUS:
            errors.append(f"{where}: status must be one of {sorted(FSTATUS)}")
        if areas and f.get("scope_area") not in areas:
            errors.append(f"{where}: scope_area '{f.get('scope_area')}' is not in the charter scope areas")
        name = f.get("name") or ""
        if len(name.split()) > 10:
            errors.append(f"{where}: name is longer than 10 words; a function name is a short activity")
        support = f.get("support", [])
        if not isinstance(support, list):
            errors.append(f"{where}: 'support' must be a list")
            support = []
        for j, sp in enumerate(support, 1):
            need(sp, ["source", "location", "note"], f"{where} support #{j}", errors)
            src = sp.get("source")
            if src and src not in sources:
                errors.append(f"{where}: cites unregistered source {src}")
            elif src and src not in active:
                errors.append(f"{where}: cites withdrawn source {src}")
        if f.get("tier") == "evidenced" and not support:
            errors.append(f"{where}: marked as described in the evidence but cites no source")
        if f.get("tier") == "implied" and not f.get("implied_reason"):
            errors.append(f"{where}: inferred function with no reason recorded")
    for fid, f in funcs.items():
        for other in f.get("possible_merge_with", []) or []:
            if other not in funcs:
                errors.append(f"function {fid}: possible_merge_with refers to unknown function {other}")

    live = {fid: f for fid, f in funcs.items() if f.get("status") != "dropped"}

    def groups_of(f):
        return {sources[sp["source"]]["independence_group"]
                for sp in f.get("support", []) or []
                if sp.get("source") in sources and sources[sp["source"]].get("independence_group")}

    def bases_of(f):
        return {sources[sp["source"]]["basis"]
                for sp in f.get("support", []) or []
                if sp.get("source") in sources and sources[sp["source"]].get("basis")}

    # ---- gaps -----------------------------------------------------------
    gap_silent, gap_implied, cov_single, cov_imag = set(), set(), set(), set()
    gaps = lst.get("gaps", [])
    gap_ids = set()
    for i, g in enumerate(gaps, 1):
        where = f"gap #{i}"
        need(g, ["id", "type", "description", "disposition"], where, errors)
        gid = g.get("id")
        if gid:
            where = f"gap {gid}"
            if gid in gap_ids:
                errors.append(f"{where}: duplicate id")
            gap_ids.add(gid)
        gtype, disp = g.get("type"), g.get("disposition")
        if gtype not in GAP_TYPES:
            errors.append(f"{where}: type must be one of {sorted(GAP_TYPES)}")
        if disp not in DISPOSITIONS:
            errors.append(f"{where}: disposition must be one of {sorted(DISPOSITIONS)}")
        if disp in {"accept", "narrow_scope"} and not g.get("reason"):
            errors.append(f"{where}: a gap with the decision '{disp}' needs a recorded reason")
        about, covers = g.get("about"), g.get("covers") or []
        if gtype == "silent_area":
            if about not in areas:
                errors.append(f"{where}: 'about' must be one of the charter scope areas")
            else:
                gap_silent.add(about)
        elif gtype == "implied_only":
            if about not in funcs:
                errors.append(f"{where}: 'about' must be a function id")
            else:
                gap_implied.add(about)
        elif gtype in {"single_source", "no_work_as_done"}:
            if not covers:
                errors.append(f"{where}: 'covers' must list the function ids it applies to")
            for c in covers:
                if c not in funcs:
                    errors.append(f"{where}: covers unknown function {c}")
                elif gtype == "single_source":
                    cov_single.add(c)
                else:
                    cov_imag.add(c)

    # ---- what must be reported as a gap ---------------------------------
    by_area = defaultdict(list)
    for fid, f in live.items():
        by_area[f.get("scope_area")].append(fid)
    for a in areas:
        if not by_area.get(a) and a not in gap_silent:
            errors.append(f"scope area '{a}' has no functions and no 'silent_area' gap is recorded for it")
    for fid, f in live.items():
        if f.get("tier") == "implied" and fid not in gap_implied:
            errors.append(f"function {fid} is inferred but no 'implied_only' gap is recorded for it")
        if f.get("support"):
            if len(groups_of(f)) == 1 and fid not in cov_single:
                errors.append(f"function {fid} rests on one origin only but no 'single_source' gap covers it")
            if bases_of(f) <= {"imagined"} and fid not in cov_imag:
                errors.append(f"function {fid} is supported only by 'meant to be done' sources but no 'no_work_as_done' gap covers it")

    # ---- warnings -------------------------------------------------------
    cited = {sp.get("source") for f in live.values() for sp in f.get("support", []) or []}
    for sid in sorted(active - cited):
        warnings.append(f"source {sid} is registered but no live function cites it")
    for sid in sorted(active):
        extra = [a for a in sources[sid].get("scope_areas", []) if a not in areas]
        if extra:
            warnings.append(f"source {sid}: scope areas {extra} are not in the charter scope areas")

    # ---- coverage report ------------------------------------------------
    lines = []
    lines.append(f"Register version {reg.get('register_version')}: {len(active)} active source(s), "
                 f"{len(sources) - len(active)} withdrawn.")
    lines.append(f"Prototype list {lst.get('list_version')}: {len(live)} live function(s), "
                 f"{len(funcs) - len(live)} dropped.")
    lines.append("")
    lines.append(f"{'Scope area':<24}{'Funcs':>6}{'Descr.':>8}{'Infer.':>8}{'Actual':>8}{'1 origin':>10}{'Docs only':>11}")
    for a in areas:
        ids = by_area.get(a, [])
        descr = sum(1 for i in ids if live[i].get("tier") == "evidenced")
        inf = sum(1 for i in ids if live[i].get("tier") == "implied")
        actual = sum(1 for i in ids if bases_of(live[i]) & {"done", "mixed"})
        one = sum(1 for i in ids if live[i].get("support") and len(groups_of(live[i])) == 1)
        docs = sum(1 for i in ids if live[i].get("support") and bases_of(live[i]) <= {"imagined"})
        lines.append(f"{a[:23]:<24}{len(ids):>6}{descr:>8}{inf:>8}{actual:>8}{one:>10}{docs:>11}")
    lines.append("  (Descr. = described in the evidence; Infer. = inferred; Actual = some support shows how the work is actually done)")
    lines.append("")
    counts = defaultdict(int)
    for g in gaps:
        counts[g.get("disposition")] += 1
    lines.append("Gaps: " + ", ".join(f"{DISP_LABEL.get(k, k)}: {counts[k]}" for k in
                                       ["open", "fill", "accept", "narrow_scope"]))
    if any(sources[s].get("personal_data") == "present" for s in active):
        lines.append("Reminder: some sources contain personal data; only references and paraphrase may be stored.")
    return errors, warnings, "\n".join(lines)


def cmd_check(reg_path, list_path):
    reg, e1 = load(reg_path)
    lst, e2 = load(list_path)
    if e1 or e2:
        for e in (e1, e2):
            if e:
                print("ERROR:", e)
        return 1
    errors, warnings, report = analyse(reg, lst)
    print(report)
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print("  -", w)
    if errors:
        print("\nProblems:")
        for e in errors:
            print("  -", e)
        return 1
    print("\nNo problems found. (This does not judge whether the functions are right.)")
    return 0


def esc(x):
    return str(x if x is not None else "").replace("|", "/").replace("\n", " ").strip()


def cmd_views(reg_path, list_path, outdir):
    reg, e1 = load(reg_path)
    lst, e2 = load(list_path)
    if e1 or e2:
        for e in (e1, e2):
            if e:
                print("ERROR:", e)
        return 1
    os.makedirs(outdir, exist_ok=True)
    sources = {s["id"]: s for s in reg.get("sources", []) if "id" in s}

    out = ["# Evidence register", "",
           f"Register version {reg.get('register_version')}, for charter version {lst.get('charter_version')}.", ""]
    out += ["| ID | Source | Type | What it shows | Origin | Date | Covers | Personal data | Concerns |",
            "|---|---|---|---|---|---|---|---|---|"]
    for s in reg.get("sources", []):
        pd = s.get("personal_data")
        pdtxt = "None" if pd == "none" else (f"Present. {esc(s.get('handling'))}" if pd == "present" else "Not assessed")
        status = "" if s.get("status") == "active" else " (withdrawn)"
        out.append("| " + " | ".join([
            esc(s.get("id")), esc(s.get("title")) + status, KIND_LABEL.get(s.get("kind"), esc(s.get("kind"))),
            BASIS_LABEL.get(s.get("basis"), esc(s.get("basis"))), esc(s.get("origin")), esc(s.get("date")),
            esc(", ".join(s.get("scope_areas", []))), pdtxt, esc(s.get("reliability_concerns")) or "None recorded",
        ]) + " |")
    groups = defaultdict(list)
    for s in reg.get("sources", []):
        if s.get("status") == "active":
            groups[s.get("independence_group")].append(s.get("id"))
    shared = {g: ids for g, ids in groups.items() if len(ids) > 1}
    if shared:
        out += ["", "## Sources that share an origin", "",
                "These are counted as a single source of support, because they are not independent of each other.", ""]
        for g, ids in shared.items():
            out.append(f"- {', '.join(ids)} (origin: {esc(g)})")
    unrecorded = [s["id"] for s in reg.get("sources", []) if s.get("kind") == "testimony" and s.get("recorded") is False]
    if unrecorded:
        out += ["", f"Not written down anywhere: {', '.join(unrecorded)}. These rest on a person's account only."]
    with open(os.path.join(outdir, "evidence-register.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")

    funcs = lst.get("functions", [])
    areas = lst.get("scope_areas", [])
    out = [f"# Prototype function list", "",
           f"List version {lst.get('list_version')}, built on charter version {lst.get('charter_version')} "
           f"and evidence register version {lst.get('register_version')}.",
           f"Level of detail: {esc(lst.get('granularity'))}.", "",
           "This is a prototype. The functions have not yet been verified or validated.", ""]
    for a in areas:
        rows = [f for f in funcs if f.get("scope_area") == a and f.get("status") != "dropped" and f.get("foreground")]
        out += [f"## {a[:1].upper() + a[1:]}", ""]
        if not rows:
            out += ["No functions have been identified for this part of the scope yet.", ""]
            continue
        out += ["| ID | Function | What it is | Who does it | Evidence status | Sources |", "|---|---|---|---|---|---|"]
        for f in rows:
            cites = "; ".join(f"{sp.get('source')} ({esc(sp.get('location'))})" for sp in f.get("support", []) or [])
            held = " (held)" if f.get("status") == "held" else ""
            out.append("| " + " | ".join([
                esc(f.get("id")), esc(f.get("name")) + held, esc(f.get("description")), esc(f.get("performed_by")),
                TIER_LABEL.get(f.get("tier"), esc(f.get("tier"))), cites or "None (see reason below)"]) + " |")
        out.append("")
        for f in rows:
            if f.get("tier") == "implied":
                out.append(f"- {f['id']} is inferred because: {esc(f.get('implied_reason'))}")
        out.append("")
    bg = [f for f in funcs if f.get("status") != "dropped" and not f.get("foreground")]
    if bg:
        out += ["## Background functions", "",
                "These are needed for the work but are not expected to vary in the analysis.", "",
                "| ID | Function | What it is | Sources |", "|---|---|---|---|"]
        for f in bg:
            cites = "; ".join(f"{sp.get('source')} ({esc(sp.get('location'))})" for sp in f.get("support", []) or [])
            out.append(f"| {esc(f.get('id'))} | {esc(f.get('name'))} | {esc(f.get('description'))} | {cites or 'None'} |")
        out.append("")
    disagree = [(f["id"], c) for f in funcs if f.get("status") != "dropped" for c in f.get("contradictions", []) or []]
    if disagree:
        out += ["## Where the sources disagree", ""]
        out += [f"- {fid}: {esc(c)}" for fid, c in disagree]
        out.append("")
    merges = [(f["id"], f.get("possible_merge_with")) for f in funcs
              if f.get("status") != "dropped" and f.get("possible_merge_with")]
    if merges:
        out += ["## Possible merges to consider", ""]
        out += [f"- {fid} and {', '.join(m)}" for fid, m in merges]
        out.append("")
    out += ["## What the evidence does not yet show", ""]
    if not lst.get("gaps"):
        out += ["No gaps recorded.", ""]
    else:
        out += ["| ID | Applies to | What is missing | Decision | Reason |", "|---|---|---|---|---|"]
        for g in lst.get("gaps", []):
            applies = esc(g.get("about")) if g.get("about") else ", ".join(g.get("covers", []))
            if g.get("covers") and g.get("about"):
                applies += f" ({', '.join(g['covers'])})"
            out.append("| " + " | ".join([
                esc(g.get("id")), applies,
                GAP_LABEL.get(g.get("type"), esc(g.get("type"))) + ": " + esc(g.get("description")),
                DISP_LABEL.get(g.get("disposition"), esc(g.get("disposition"))), esc(g.get("reason")) or "-"]) + " |")
        out.append("")
    with open(os.path.join(outdir, "prototype-function-list.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"Wrote {os.path.join(outdir, 'evidence-register.md')} and {os.path.join(outdir, 'prototype-function-list.md')}")
    return 0


def main(argv):
    if len(argv) >= 4 and argv[1] == "check":
        return cmd_check(argv[2], argv[3])
    if len(argv) >= 4 and argv[1] == "views":
        outdir = argv[4] if len(argv) > 4 else os.path.dirname(os.path.abspath(argv[2]))
        return cmd_views(argv[2], argv[3], outdir)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
