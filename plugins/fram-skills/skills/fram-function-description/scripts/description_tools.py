#!/usr/bin/env python3
"""Checks and readable views for the fram-function-description skill.

Three data files are the record:
  evidence-register.json       the sources (shared with the earlier skills)
  function-list.json           the approved function list from fram-function-verification (read only here)
  function-descriptions.json   the six-aspect description of each approved function, the record of each
                               round with the analyst, the cross-function decisions, and the gate

Commands:
  check  REGISTER FUNCTION_LIST DESCRIPTIONS            consistency checks, list-level checks, gate readiness
  views  REGISTER FUNCTION_LIST DESCRIPTIONS [OUTDIR]   write function-descriptions.md

Errors are contradictions or malformed records and make the exit code 1. "Not ready for the gate"
is different: it lists what is incomplete and does not change the exit code, so the check can be
run at any point.

The checks are mechanical. They do not judge whether a description is right, and the verb-phrase
and near-duplicate checks are heuristics that can be wrong either way.
"""
import difflib
import json
import os
import re
import sys
from collections import defaultdict

ASPECTS = ["input", "output", "precondition", "resource", "control", "time"]
ALABEL = {a: a.capitalize() for a in ASPECTS}
STATES = {"described", "not_defined", "assumed_stable", "not_applicable"}
STATE_LABEL = {
    "described": "Described",
    "not_defined": "Not defined initially",
    "assumed_stable": "Assumed stable, left out of the model",
    "not_applicable": "Not applicable",
}
TIERS = {"evidenced", "inferred"}
FSTATUS = {"not_started", "in_progress", "complete"}
RECEIVING = {"input", "precondition", "resource", "control", "time"}
RESOURCE_KINDS = {"consumed", "execution_condition", "unclear"}
TIMINGS = {"EST", "LST", "EFT", "LFT", "sequence", "duration", "clock", "other"}
ORPHAN_KINDS = {"no_producer", "no_consumer"}
ORPHAN_DISPS = {"open", "proposed_function", "assumed_stable", "outside_boundary", "accepted_edge"}
PF_DISPS = {"open", "send_back", "assumed_stable", "out_of_scope"}
OI_DISPS = {"open", "accepted", "resolved"}
GATE_DECISIONS = {"undecided", "approved", "held"}
# Words that usually start a verb phrase (a function name), not a state.
VERBISH = {
    "scan", "check", "sort", "send", "calculate", "notify", "collect", "close", "clear", "shelve",
    "re-shelve", "make", "do", "perform", "carry", "complete", "issue", "record", "inform", "update",
    "prepare", "process", "review", "approve", "apply", "request", "provide", "maintain", "train",
}
KIND_LABEL = {"no_producer": "Named but not produced by any function", "no_consumer": "Produced but not used by any function"}
PF_LABEL = {"open": "Awaiting a decision", "send_back": "Returned to verification for the list",
            "assumed_stable": "Assumed stable", "out_of_scope": "Outside the scope"}


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), None
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"
    except json.JSONDecodeError as exc:
        return None, f"{path} is not valid JSON: {exc}"


def norm(s):
    s = re.sub(r"\s+", " ", str(s).strip().lower())
    return re.sub(r"^(the|a|an)\s+", "", s)


def need(obj, keys, where, errors):
    for k in keys:
        if k not in obj or obj[k] is None or obj[k] == "":
            errors.append(f"{where}: missing or empty '{k}'")


def analyse(reg, fl, ds):
    errors, warnings, notready, info = [], [], [], []
    sources = {s["id"]: s for s in reg.get("sources", []) if "id" in s}
    flist = {f["id"]: f for f in fl.get("functions", []) if "id" in f}
    approved = [i for i, f in flist.items() if f.get("disposition") == "approved"]

    need(ds, ["description_version", "based_on_list", "register_version"], "descriptions", errors)
    if ds.get("based_on_list") and ds["based_on_list"] != fl.get("list_version"):
        errors.append(f"descriptions are based on list {ds['based_on_list']} but the function list is "
                      f"{fl.get('list_version')}: the approved list changed, so the descriptions are stale")
    if ds.get("register_version") != reg.get("register_version"):
        errors.append(f"descriptions use register version {ds.get('register_version')} but the register is "
                      f"version {reg.get('register_version')}")

    entries = ds.get("functions", [])
    seen = set()
    occ = defaultdict(list)       # normalised label -> [(function, aspect, item)]
    raw = defaultdict(set)
    circular, imagined_ctrl, inferred_n = [], [], 0

    for e in entries:
        fid = e.get("function", "?")
        w = f"function {fid}"
        if fid in seen:
            errors.append(f"{w}: described twice")
        seen.add(fid)
        if fid not in flist:
            errors.append(f"{w}: not in the function list")
            continue
        if flist[fid].get("disposition") != "approved":
            errors.append(f"{w}: is '{flist[fid].get('disposition')}' in the function list, so it cannot be described")
        status = e.get("status")
        if status not in FSTATUS:
            errors.append(f"{w}: status '{status}' is not one of {sorted(FSTATUS)}")
        done = bool(e.get("analyst_complete"))
        if (status == "complete") != done:
            errors.append(f"{w}: status and analyst_complete disagree (only the analyst can mark a function complete)")

        # rounds
        rounds = e.get("rounds", [])
        last = 0
        for r in rounds:
            n = r.get("n")
            if not isinstance(n, int) or n <= last:
                errors.append(f"{w}: round numbers must increase (saw {n} after {last})")
            else:
                last = n
            for k in ("proposal_summary", "analyst_said", "reflection", "changes"):
                if not r.get(k):
                    errors.append(f"{w} round {n}: missing '{k}' (write 'None stated' or 'No change' if that is the fact)")
        if done and not rounds:
            errors.append(f"{w}: marked complete with no recorded round, so the analyst never saw a proposal")
        for oi in e.get("open_items", []):
            d = oi.get("disposition")
            if d not in OI_DISPS:
                errors.append(f"{w}: open item has disposition '{d}', expected one of {sorted(OI_DISPS)}")
            if not oi.get("note"):
                errors.append(f"{w}: open item with no note")
            if d in ("accepted", "resolved") and not oi.get("reason"):
                errors.append(f"{w}: open item '{oi.get('note')}' is {d} with no recorded reason (write 'None stated' if none was given)")
            if done and d == "open":
                errors.append(f"{w}: complete, but an item Claude flagged is still open: '{oi.get('note')}'. "
                              "The analyst may complete early, but then the item must be recorded as accepted.")
        # aspects
        aspects = e.get("aspects", {})
        for a in ASPECTS:
            if a not in aspects:
                if status != "not_started":
                    errors.append(f"{w}: aspect '{a}' has no entry (use state 'not_defined' with a reason)")
                continue
            asp = aspects[a]
            aw = f"{w} {ALABEL[a]}"
            st = asp.get("state")
            if st not in STATES:
                errors.append(f"{aw}: state '{st}' is not one of {sorted(STATES)}")
                continue
            items = asp.get("items", [])
            if st == "described":
                if not items:
                    errors.append(f"{aw}: state is 'described' but there are no items")
            else:
                if items:
                    errors.append(f"{aw}: state is '{st}' but items are listed")
                if not asp.get("reason"):
                    errors.append(f"{aw}: state '{st}' needs a reason")
            labels_here = set()
            for it in items:
                lab = it.get("label", "")
                iw = f"{aw} item '{lab}'"
                if not lab:
                    errors.append(f"{aw}: an item has no label")
                    continue
                if norm(lab) in labels_here:
                    warnings.append(f"{iw}: listed twice in the same aspect")
                labels_here.add(norm(lab))
                tier = it.get("tier")
                if tier not in TIERS:
                    errors.append(f"{iw}: tier '{tier}' is not one of {sorted(TIERS)}")
                sup = it.get("support", [])
                if tier == "evidenced" and not sup:
                    errors.append(f"{iw}: evidenced but cites no source")
                if tier == "inferred":
                    inferred_n += 1
                    if not it.get("inferred_reason"):
                        errors.append(f"{iw}: inferred with no reason recorded")
                groups, bases = set(), set()
                for s in sup:
                    sid = s.get("source")
                    if sid not in sources:
                        errors.append(f"{iw}: cites {sid}, which is not in the register")
                        continue
                    if sid not in {k for k, v in sources.items() if v.get("status") == "active"}:
                        errors.append(f"{iw}: cites {sid}, which has been withdrawn")
                    if not s.get("location"):
                        errors.append(f"{iw}: cites {sid} with no location")
                    groups.add(sources[sid].get("independence_group"))
                    bases.add(sources[sid].get("basis"))
                if it.get("timing") is not None and it["timing"] not in TIMINGS:
                    errors.append(f"{iw}: timing '{it['timing']}' is not one of {sorted(TIMINGS)}")
                if it.get("kind") is not None and it["kind"] not in RESOURCE_KINDS:
                    errors.append(f"{iw}: kind '{it['kind']}' is not one of {sorted(RESOURCE_KINDS)}")
                if a in ("input", "output", "precondition", "resource", "control", "time"):
                    first = norm(lab).split(" ")[0]
                    if first in VERBISH or norm(lab).startswith("to "):
                        warnings.append(f"{iw}: reads like an activity (a verb phrase). An aspect should name a state or thing, not an activity.")
                if groups and groups <= {"analyst"} and done:
                    circular.append(f"{fid} {ALABEL[a]} '{lab}'")
                if a == "control" and bases and bases <= {"imagined"}:
                    imagined_ctrl.append(f"{fid} '{lab}'")
                occ[norm(lab)].append((fid, a, it))
                raw[norm(lab)].add(lab)
        # foreground input/output
        if flist[fid].get("foreground") and status != "not_started" and "aspects" in e:
            for a in ("input", "output"):
                if aspects.get(a, {}).get("state") != "described":
                    warnings.append(f"{fid}: a foreground function should have a described {ALABEL[a]}; "
                                    f"this one is '{aspects.get(a, {}).get('state')}'")

    for fid in approved:
        if fid not in seen:
            notready.append(f"{fid} '{flist[fid].get('name')}' has not been described")
    for e in entries:
        if e.get("status") != "complete" and e.get("function") in flist:
            notready.append(f"{e['function']} is '{e.get('status')}', not complete")

    # ---- label consistency ------------------------------------------------
    keys = sorted(occ)
    for k in keys:
        if len(raw[k]) > 1:
            warnings.append(f"the same state is written more than one way: {sorted(raw[k])}. Use one name.")
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if difflib.SequenceMatcher(None, a, b).ratio() >= 0.85:
                warnings.append(f"near-identical state names '{sorted(raw[a])[0]}' and '{sorted(raw[b])[0]}': one state or two?")

    # ---- completeness: states that occur for one function only -------------
    computed = {}
    for k, lst in occ.items():
        producers = {f for f, a, _ in lst if a == "output"}
        users = {f for f, a, it in lst if a in RECEIVING and not (a == "time" and it.get("timing") != "sequence")}
        if users and not producers:
            computed[(k, "no_producer")] = lst
        if producers and not users:
            computed[(k, "no_consumer")] = lst

    recorded = {}
    pfs = {p.get("id"): p for p in ds.get("proposed_functions", [])}
    for o in ds.get("orphans", []):
        key = (norm(o.get("label", "")), o.get("kind"))
        w = f"orphan '{o.get('label')}'"
        if o.get("kind") not in ORPHAN_KINDS:
            errors.append(f"{w}: kind '{o.get('kind')}' is not one of {sorted(ORPHAN_KINDS)}")
        d = o.get("disposition")
        if d not in ORPHAN_DISPS:
            errors.append(f"{w}: disposition '{d}' is not one of {sorted(ORPHAN_DISPS)}")
            continue
        if d != "open" and not o.get("reason"):
            errors.append(f"{w}: decision '{d}' needs a recorded reason")
        if d == "proposed_function" and o.get("proposed_function") not in pfs:
            errors.append(f"{w}: points to proposed function '{o.get('proposed_function')}', which does not exist")
        if key in recorded:
            errors.append(f"{w}: recorded twice")
        recorded[key] = o
    for key in computed:
        o = recorded.get(key)
        if o is None or o.get("disposition") == "open":
            notready.append(f"'{(sorted(raw[key[0]]) or [key[0]])[0]}' ({KIND_LABEL[key[1]].lower()}) has no decision yet")
    for key in recorded:
        if key not in computed:
            warnings.append(f"orphan record '{recorded[key].get('label')}' ({key[1]}) no longer matches the descriptions: stale?")

    for p in ds.get("proposed_functions", []):
        w = f"proposed function {p.get('id')}"
        need(p, ["id", "name", "from_function", "from_aspect", "label"], w, errors)
        if p.get("disposition") not in PF_DISPS:
            errors.append(f"{w}: disposition '{p.get('disposition')}' is not one of {sorted(PF_DISPS)}")
            continue
        if p["disposition"] != "open" and not p.get("reason"):
            errors.append(f"{w}: decision '{p['disposition']}' needs a recorded reason")
        if p["disposition"] == "open":
            notready.append(f"{p.get('id')} '{p.get('name')}' has no decision yet")
        if p["disposition"] == "send_back":
            info.append(f"{p.get('id')} '{p.get('name')}' is returned to verification: the approved list must change "
                        "through fram-function-verification, and the affected descriptions then be rechecked")

    g = ds.get("gate", {})
    if g.get("decision") not in GATE_DECISIONS:
        errors.append(f"gate: decision '{g.get('decision')}' is not one of {sorted(GATE_DECISIONS)}")
    elif g["decision"] != "approved":
        notready.append(f"the gate decision is '{g['decision']}'")
    elif g["decision"] == "approved" and not g.get("date"):
        errors.append("gate: approved with no date")

    if circular:
        warnings.append("circular confirmation: resting only on the analyst's own account, and the analyst also marked "
                        "the function complete: " + "; ".join(circular))
    if imagined_ctrl:
        info.append("Control items resting only on sources showing how the work is meant to be done: "
                    + "; ".join(imagined_ctrl))
    info.append(f"{inferred_n} item(s) are inferred rather than described in the evidence")
    return errors, warnings, notready, info, occ, raw, computed, recorded, flist, sources


def fmt_item(it, a):
    t = it["label"]
    bits = []
    if a == "resource" and it.get("kind"):
        bits.append({"consumed": "used up", "execution_condition": "needed while it runs, not used up",
                     "unclear": "kind unclear"}[it["kind"]])
    if a == "time" and it.get("timing"):
        bits.append(it["timing"])
    if it.get("tier") == "inferred":
        bits.append("inferred")
    refs = ", ".join(f"{s['source']} {s.get('location', '')}".strip() for s in it.get("support", []))
    if refs:
        bits.append("source " + refs)
    return t + (f" ({'; '.join(bits)})" if bits else "")


def views(reg, fl, ds, outdir):
    errors, warnings, notready, info, occ, raw, computed, recorded, flist, sources = analyse(reg, fl, ds)
    L = [f"# Function descriptions (version {ds.get('description_version')})", "",
         f"Based on function list {ds.get('based_on_list')}. This is a generated view; the record is function-descriptions.json.", ""]
    for e in ds.get("functions", []):
        f = flist.get(e["function"], {})
        L += [f"## {e['function']} {f.get('name', '')}", "",
              f"Status: {e.get('status', '').replace('_', ' ')}. "
              f"{'Foreground' if f.get('foreground') else 'Background'} function. Performed by {f.get('performed_by') or 'not stated'}.", "",
              "| Aspect | Description |", "|---|---|"]
        for a in ASPECTS:
            asp = e.get("aspects", {}).get(a)
            if not asp:
                cell = "Not yet described"
            elif asp["state"] == "described":
                cell = "<br>".join(fmt_item(i, a) for i in asp["items"])
            else:
                cell = f"{STATE_LABEL[asp['state']]}. {asp.get('reason', '')}"
            L.append(f"| {ALABEL[a]} | {cell} |")
        L.append("")
        for oi in e.get("open_items", []):
            L.append(f"- Left open: {oi['note']} ({oi.get('disposition')}{': ' + oi['reason'] if oi.get('reason') else ''})")
        if e.get("open_items"):
            L.append("")
    L += ["## Where each state is named", "", "| State | Output of | Used by |", "|---|---|---|"]
    for k in sorted(occ):
        outs = sorted({f for f, a, _ in occ[k] if a == "output"})
        uses = sorted({f"{f} ({ALABEL[a]})" for f, a, _ in occ[k] if a != "output"})
        L.append(f"| {sorted(raw[k])[0]} | {', '.join(outs) or 'none'} | {', '.join(uses) or 'none'} |")
    L += ["", "## States that occur for one function only", ""]
    if not computed:
        L.append("None.")
    else:
        L += ["| State | Why it is listed | Decision |", "|---|---|---|"]
        for (k, kind), _ in sorted(computed.items()):
            o = recorded.get((k, kind), {})
            L.append(f"| {sorted(raw[k])[0]} | {KIND_LABEL[kind]} | {o.get('disposition', 'open').replace('_', ' ')}"
                     f"{': ' + o['reason'] if o.get('reason') else ''} |")
    if ds.get("proposed_functions"):
        L += ["", "## Functions the descriptions suggest", ""]
        for p in ds["proposed_functions"]:
            L.append(f"- {p['id']} {p['name']} (from {p['from_function']} {p['from_aspect']}, '{p['label']}'): "
                     f"{PF_LABEL.get(p.get('disposition'), p.get('disposition'))}. {p.get('reason', '')}")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "function-descriptions.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return path


def main(argv):
    if len(argv) < 5 or argv[1] not in ("check", "views"):
        print(__doc__)
        return 2
    data = []
    for p in argv[2:5]:
        d, err = load(p)
        if err:
            print("ERROR:", err)
            return 1
        data.append(d)
    reg, fl, ds = data
    if argv[1] == "views":
        out = argv[5] if len(argv) > 5 else "."
        print("wrote", views(reg, fl, ds, out))
        return 0
    errors, warnings, notready, info, *_ = analyse(reg, fl, ds)
    for title, items in (("ERRORS", errors), ("WARNINGS", warnings), ("INFO", info)):
        if items:
            print(f"{title} ({len(items)})")
            for x in items:
                print("  -", x)
    print("Gate readiness:", "READY" if not notready and not errors else "NOT READY")
    for x in notready:
        print("  -", x)
    n = len(ds.get("functions", []))
    done = sum(1 for e in ds.get("functions", []) if e.get("status") == "complete")
    print(f"{done} of {n} described functions complete; {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
