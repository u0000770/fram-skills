---
name: "fram-function-verification"
description: "Verify and validate a FRAM prototype function list and produce the approved function-list.json the later FRAM skills need. Use after fram-function-discovery, or to change an approved list."
---

# FRAM function verification (prototype list in, approved list out)

**Skill version:** 0.2.0 (rebuilt 2026-11-18 from the v0.1.0 register entry; v0.1.0 was not kept)
**Method reference:** Hollnagel (2012), *FRAM*, Step 1 "Identify and describe the functions". This skill checks the list of functions. Finding them is `fram-function-discovery`; describing them through the six aspects is `fram-function-description`.

## What this skill is for

Discovery produces a **prototype** list. This skill turns it into an **approved** list that the rest of the analysis can rest on. It does three things and keeps them separate:

- **Verify** (is the list built right?): every function traced to a registered source and a location, at one level of detail, duplicates and merges raised, inferred functions not promoted without a source, disagreements kept visible, every scope area covered.
- **Second passes** (is it stable?): the list is rebuilt from the evidence without seeing it and compared. Agreement measures the consistency of the same model on the same evidence, **not correctness**.
- **Validate** (is it the right list?): the analyst, and only the analyst, says whether each function matches how the work is done. A function can be verified but not validated.

## Roles: who decides what

The analyst decides. Claude checks, proposes and records. Claude never merges, splits, renames, adds or drops a function on its own judgement, never validates, and never declares the list ready. Claude may report the agreement between passes; the analyst says when the list is ready.

## Preconditions

- An accepted charter (`charter.md`) and the decision log.
- `prototype-functions.json` and `evidence-register.json` from fram-function-discovery, accepted at the discovery checkpoint. If there is no prototype, offer the discovery skill and stop.
- If the prototype's `register_version` is not the register's, say the prototype is stale and ask how to proceed; do not reconcile it yourself.

## Where state lives

Files in the analysis folder (the working directory unless the person names another), written with Write:

- `verification_tools.py`: the script at the end of this file, written out once per run.
- `function-list.json`: **the approved list, the handoff to fram-function-description, fram-network-diagram, fram-variability-screening and fram-potential-variability** (format below).
- `verification-passes.json`: every second pass, its matches and differences, and the decisions.
- `function-list.md`: readable view, from `verification_tools.py views`.
- `verification-summary.md`: plain-language summary for a reader who has never seen this skill.
- `evidence-register.json`: shared. New knowledge from the analyst is registered here (see step 4).
- `decision-log.md`: shared, append only. Read its header and table and append rows in the same form (# | AI proposed | Human decision | Reason given). Use the gate line "Gate G2 (function list approved)". Quote the analyst; write "None stated" if no reason was given; never rewrite earlier rows.

Never edit `prototype-functions.json`. It is the record of what discovery produced.

## Procedure

### 1. Open and take stock
Say in one sentence what is about to happen. Read the charter, the prototype, the register and the decision log. Report in a short table: prototype and register versions, number of functions (evidenced, implied, held), the gaps and how discovery left them, and the scope areas. Raise any version mismatch.

### 2. The analyst first
Before giving any view of your own, ask the analyst: *What is missing from this list, what is wrong with it, and what is described at the wrong level of detail?* Record the answer in the log. It is the analyst's view of the work, uncoloured by Claude's.

### 3. Prepare the list
Write `verification_tools.py`, then run:

```
python3 -I verification_tools.py init prototype-functions.json evidence-register.json
```

Every prototype function is carried over with a new id (F01...), its prototype id kept in `from_prototype`, and disposition `pending`. Gaps that discovery accepted or narrowed are carried into `accepted_limits`; gaps left open or "fill" are listed in `gap_dispositions` for the analyst to decide.

### 4. Verify
Work through these checks and show the findings grouped, not one at a time. The analyst decides each finding.

1. **Traceability.** Every evidenced function cites an active source with an exact location. The script checks this.
2. **One level of detail.** Each function should sit at the charter's granularity. Raise any that look like a whole stage or a single keystroke, with a suggested split or merge, and let the analyst decide.
3. **Duplicates and merges.** Raise every pair in `possible_merge_with_prototype` and every near-identical name the script reports. Never merge on your own. A merge keeps one function and lists the others in `merged_from`; a split creates new functions with change notes.
4. **Implied functions.** An `implied` function stays implied unless a source is found. It cannot be approved while implied: find a source, or hold it. If the analyst's own knowledge supports it, **register that knowledge as testimony** in `evidence-register.json` (origin "Analyst", independence group `analyst`, `basis: done`, personal data assessed), raise `register_version` in the register and the list, then cite it.
5. **Contradictions** stay visible in `contradictions`. Do not resolve them.
6. **Scope coverage.** Each scope area has live functions, or is an accepted limit.
7. **Background functions** say why they are background in their description.

Record the outcome for each function in `verification` (`passed`: true or false, with notes when false). Any change to a function sets `modified: true` with a `change_note`.

### 5. Second passes (standard)
A second pass rebuilds the function list from the evidence **without seeing the list**, and the two are compared.

- **If a separate agent is available** (the Agent tool), give it only the charter, the register and the source material, the granularity and the scope areas, and ask it to list the functions with their support. Do not give it the list. Record the pass as independent.
- **If not**, run the pass in this conversation. Record it as **not independent**, with a limitation note ("run after the list had been seen"). The script refuses a non-independent pass without one.
- If some sources are no longer available, list them in `sources_unavailable` with a limitation note.

Compare: each pass item is either **matched** to a list function or recorded as a **difference** (missing from the list, not in the pass, split, merge, scope, wording, level of detail). Show the differences and the agreement figures. The analyst decides each difference: add, drop, keep, merge, split, modify or no change, with a reason. An "add" creates a new function (next free F id, `from_prototype: null`, change note naming the difference) and sets `result_function`.

Offer another pass after changes. Repeat until the analyst says the list is ready. Say what the agreement is; never say the list is right or complete.

### 6. Validate (analyst only)
For each function ask the analyst: *Is this how the work is actually done?* Record `analyst-validated`, or `not-validated` with the analyst's note (for example "I have not seen this done"). Then the **charter check**: can the charter's objectives be answered from this list (yes, partly, no), and is the scope covered? Record who decided and when.

A function supported only by the analyst's own account and validated by the analyst is **circular validation**: the script warns, and the summary must say so.

### 7. Gaps and decisions
For each gap discovery left open: **carried** (into `accepted_limits` with the analyst's reason), or **resolved** (with a note saying how). Then the analyst decides each function: **approved**, **rejected** (with a reason) or **held** (with a reason). Approved needs verification passed. Approved but not validated is allowed with a note, and the summary says so. Only approved functions go forward to description.

### 8. Gate, save and stop
When the analyst says the list is ready, record it in `readiness` with their words. Run:

```
python3 -I verification_tools.py check evidence-register.json function-list.json verification-passes.json --prototype prototype-functions.json
python3 -I verification_tools.py views function-list.json verification-passes.json
```

Record the `gate` (approved, by, date, reason), run `check` again (it refuses "approved" while anything is not ready), write the summary, append to the decision log and send the files. Say where things stand: list version, numbers approved, rejected and held, passes run and whether independent, agreement, functions not validated, circular validations, accepted limits. **Then stop.** Offer `fram-function-description` and do not start it.

## Changing an approved list

After the gate, any change is a change request: a function sent back by a later skill (`send_back` from description or potential variability), new evidence, or the analyst's correction. Treat it as a short run of steps 4 to 8 for the affected functions, raise `list_version` (f0.2 to f0.3...), and log it. Say plainly that every later file built on the old version is now **stale**: descriptions, network, worklist, variability record. Name the functions affected. Do not edit those files.

## function-list.json (the handoff)

```json
{
  "list_version": "f0.1", "based_on_prototype": "p0.1", "charter_version": "v0.2", "register_version": 2,
  "granularity": "Medium: a task within a stage", "scope_areas": ["..."],
  "charter_check": {"objectives_answerable": "yes | partly | no", "scope_covered": "yes | partly | no", "note": "", "decided_by": "analyst", "date": ""},
  "accepted_limits": [{"id": "G01", "about": "", "description": "", "reason": ""}],
  "gap_dispositions": [{"gap": "G02", "outcome": "open | carried | resolved", "note": ""}],
  "functions": [{
    "id": "F01", "from_prototype": "P01", "merged_from": [],
    "name": "Scan returned items", "description": "", "scope_area": "", "foreground": true, "performed_by": "",
    "tier": "evidenced | implied", "support": [{"source": "E002", "location": "section 2", "note": ""}],
    "implied_reason": "", "contradictions": [], "possible_merge_with_prototype": [],
    "disposition": "pending | approved | rejected | held", "disposition_reason": "",
    "modified": false, "change_note": "",
    "verification": {"passed": true, "notes": ""},
    "validation": {"status": "analyst-validated | not-validated", "note": ""}
  }],
  "readiness": {"declared_by": "analyst", "date": "", "words": ""},
  "gate": {"decision": "undecided | approved", "by": "", "date": "", "reason": ""}
}
```

Later skills read `id`, `name`, `description`, `scope_area`, `foreground`, `performed_by`, `disposition` and `validation`, and check `list_version` and `register_version`. Keep these names.

## verification-passes.json

```json
{"passes": [{
  "n": 1, "independent": true, "method": "separate agent | same conversation", "limitation_note": "",
  "sources_used": ["E001"], "sources_unavailable": [],
  "functions": [{"id": "Q1", "name": "", "support": [{"source": "E002", "location": ""}]}],
  "matches": [{"pass_item": "Q1", "list_function": "F01"}],
  "differences": [{"id": "D01", "pass_item": "Q8", "list_function": null, "kind": "missing_from_list",
                   "description": "", "decision": "open | add | drop | keep | merge | split | modify | no_change",
                   "reason": "", "result_function": "F08"}],
  "agreement": {"matched": 7, "pass_total": 8, "list_total": 7}
}]}
```

## Writing for the reader
`verification-summary.md` is read by people who have never seen FRAM or this skill. Lead with the approved list in plain words. Then: what was rejected or held and why; how the list was checked (passes, whether independent, the agreement and what it does and does not show); which functions the analyst could not validate; any circular validation; the accepted limits; what the analyst added from their own knowledge. Say that Claude checked and proposed and the analyst decided.

## Honesty rules
- Agreement between passes is consistency, not correctness. Never call the list right, complete or validated by Claude.
- A non-independent pass is labelled as such everywhere it is reported.
- An implied function is never approved without a source. Claude's inferences are never registered as sources.
- Contradictions are shown, not resolved.
- Never copy personal data into any file.

## Common failure modes

| Failure | What to do instead |
|---|---|
| Claude gives its view before asking the analyst | Ask step 2 first |
| Two similar functions merged quietly | Raise the pair; the analyst decides |
| The second pass is shown the list | Give it only the evidence; if impossible, label it not independent |
| The analyst's new knowledge is cited without being registered | Register it as testimony first and raise the register version |
| "Validated" written for a function the analyst has not confirmed | Only the analyst validates |
| A function sent back later is added without a new list version | Raise `list_version` and name the stale files |
| The skill runs on into describing aspects | Stop at the gate |

## The script

Write this to `verification_tools.py` with Write before step 3. Standard library only.

```python
#!/usr/bin/env python3
"""FRAM function verification tools (Step 1, second half).

  init   PROTOTYPE REGISTER [--out function-list.json]
         carry the prototype list into a draft approved-list file: new ids F01...,
         from_prototype kept, every function 'pending', limits from accepted gaps
  check  REGISTER FUNCTION_LIST PASSES [--prototype PROTOTYPE]
         consistency checks, pass checks, gate readiness
  views  FUNCTION_LIST PASSES [--out function-list.md]
         readable list and passes record

Errors are contradictions or malformed records (exit code 1). "Not ready for the
gate" lists what is still to be decided; it is not an error. The checks are
mechanical: they never judge whether a function is right.
Standard library only.
"""
import argparse, difflib, json, re, sys

DISPOSITIONS = {"pending", "approved", "rejected", "held"}
VALIDATION = {"analyst-validated", "not-validated"}
DIFF_KINDS = {"missing_from_list", "not_in_pass", "split", "merge", "scope", "wording", "level_of_detail"}
DIFF_DECISIONS = {"open", "add", "drop", "keep", "merge", "split", "modify", "no_change"}
GAP_OUTCOMES = {"open", "carried", "resolved"}


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(obj, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


def norm(s):
    return re.sub(r"\s+", " ", str(s).strip().lower()).rstrip(".")


# ---------------------------------------------------------------- init
def cmd_init(a):
    pr, reg = load(a.prototype), load(a.register)
    funcs, n = [], 0
    for p in pr.get("functions", []):
        if p.get("status") == "dropped":
            continue
        n += 1
        funcs.append({
            "id": f"F{n:02d}", "from_prototype": p["id"], "merged_from": [],
            "name": p.get("name", ""), "description": p.get("description", ""),
            "scope_area": p.get("scope_area", ""), "foreground": p.get("foreground", True),
            "performed_by": p.get("performed_by", ""),
            "tier": p.get("tier", ""), "support": p.get("support", []),
            "implied_reason": p.get("implied_reason", ""),
            "contradictions": p.get("contradictions", []),
            "possible_merge_with_prototype": p.get("possible_merge_with", []),
            "disposition": "pending", "disposition_reason": "",
            "modified": False, "change_note": "",
            "verification": {"passed": None, "notes": ""},
            "validation": {"status": "not-validated", "note": ""}})
    limits, gapd = [], []
    for g in pr.get("gaps", []):
        if g.get("disposition") in ("accept", "narrow_scope"):
            limits.append({"id": g["id"], "about": g.get("about", ""),
                           "description": g.get("description", ""), "reason": g.get("reason", "")})
            gapd.append({"gap": g["id"], "outcome": "carried", "note": "Accepted in discovery."})
        else:
            gapd.append({"gap": g["id"], "outcome": "open",
                         "note": f"Left '{g.get('disposition')}' in discovery; the analyst decides here."})
    fl = {
        "list_version": "f0.1", "based_on_prototype": pr.get("list_version", ""),
        "charter_version": pr.get("charter_version", ""),
        "register_version": reg.get("register_version"),
        "granularity": pr.get("granularity", ""), "scope_areas": pr.get("scope_areas", []),
        "charter_check": {"objectives_answerable": "", "scope_covered": "", "note": "", "decided_by": "", "date": ""},
        "accepted_limits": limits, "gap_dispositions": gapd,
        "functions": funcs,
        "readiness": {"declared_by": "", "date": "", "words": ""},
        "gate": {"decision": "undecided", "by": "", "date": "", "reason": ""}}
    save(fl, a.out)
    print(f"Wrote {a.out}: {len(funcs)} functions carried from {pr.get('list_version')} (all pending), "
          f"{len(limits)} accepted limit(s), {sum(1 for g in gapd if g['outcome'] == 'open')} gap(s) still to decide.")


# ---------------------------------------------------------------- check
def analyse(reg, fl, ps, pr=None):
    E, W, NR = [], [], []
    src = {s["id"]: s for s in reg.get("sources", [])}
    if fl.get("register_version") != reg.get("register_version"):
        E.append(f"list register_version {fl.get('register_version')} is not the register's "
                 f"{reg.get('register_version')}: the list is stale against the evidence")
    if pr and fl.get("based_on_prototype") != pr.get("list_version"):
        E.append(f"based_on_prototype {fl.get('based_on_prototype')} is not the prototype's {pr.get('list_version')}")

    fns = fl.get("functions", [])
    ids = [f.get("id") for f in fns]
    for i in set(ids):
        if ids.count(i) > 1:
            E.append(f"function id {i} is used more than once")
    byid = {f.get("id"): f for f in fns}
    scopes = set(fl.get("scope_areas", []))

    def cite_ok(where, sup):
        for s in sup:
            s_id = s.get("source")
            if s_id not in src:
                E.append(f"{where}: cites {s_id}, which is not in the register")
            elif src[s_id].get("status") != "active":
                E.append(f"{where}: cites {s_id}, which is withdrawn")
            if not s.get("location"):
                E.append(f"{where}: support from {s_id} has no location")

    for f in fns:
        w = f"{f.get('id')} '{f.get('name')}'"
        d = f.get("disposition")
        if d not in DISPOSITIONS:
            E.append(f"{w}: disposition '{d}' is not one of {sorted(DISPOSITIONS)}")
        if d == "pending":
            NR.append(f"{w}: no decision yet (approve, reject or hold)")
        if d in ("rejected", "held") and not f.get("disposition_reason"):
            E.append(f"{w}: {d} with no reason (write 'None stated' if none was given)")
        if f.get("modified") and not f.get("change_note"):
            E.append(f"{w}: modified with no change note")
        if not f.get("from_prototype") and not f.get("merged_from") and not f.get("change_note"):
            E.append(f"{w}: not from the prototype and no change note saying where it came from")
        if scopes and f.get("scope_area") not in scopes:
            E.append(f"{w}: scope area '{f.get('scope_area')}' is not one of the list's scope areas")
        if not f.get("foreground", True) and not f.get("description"):
            E.append(f"{w}: background function with no description of why")
        tier = f.get("tier")
        if tier == "evidenced":
            if not f.get("support"):
                E.append(f"{w}: evidenced with no support")
        elif tier == "implied":
            if not f.get("implied_reason"):
                E.append(f"{w}: implied with no implied_reason")
        else:
            E.append(f"{w}: tier '{tier}' must be 'evidenced' or 'implied'")
        cite_ok(w, f.get("support", []))
        v = f.get("verification", {})
        if d == "approved" and v.get("passed") is not True:
            E.append(f"{w}: approved but verification has not passed")
        if v.get("passed") is False and not v.get("notes"):
            E.append(f"{w}: verification failed with no notes")
        if d == "approved" and tier == "implied":
            E.append(f"{w}: an implied function cannot be approved; find a source or hold it")
        val = f.get("validation", {})
        if val.get("status") not in VALIDATION:
            E.append(f"{w}: validation status '{val.get('status')}' is not one of {sorted(VALIDATION)}")
        if d == "approved" and val.get("status") == "not-validated":
            if not val.get("note"):
                E.append(f"{w}: approved but not validated, with no note saying why")
            else:
                W.append(f"{w}: approved but not validated by the analyst (say so in the summary)")
        groups = {src[s["source"]].get("independence_group") for s in f.get("support", []) if s.get("source") in src}
        if val.get("status") == "analyst-validated" and groups and groups <= {"analyst"}:
            W.append(f"{w}: circular validation: supported only by the analyst's own account and validated by the analyst "
                     "(the summary must say so)")
        for m in f.get("merged_from", []):
            if pr and m not in {p["id"] for p in pr.get("functions", [])}:
                E.append(f"{w}: merged_from {m} is not in the prototype")

    # prototype coverage
    if pr:
        carried = set()
        for f in fns:
            if f.get("from_prototype"):
                carried.add(f["from_prototype"])
            carried.update(f.get("merged_from", []))
        for p in pr.get("functions", []):
            if p.get("status") != "dropped" and p["id"] not in carried:
                E.append(f"prototype {p['id']} '{p.get('name')}' is not carried into the list, merged or dropped")

    # near-identical names
    live = [f for f in fns if f.get("disposition") != "rejected"]
    for i in range(len(live)):
        for j in range(i + 1, len(live)):
            r = difflib.SequenceMatcher(None, norm(live[i].get("name")), norm(live[j].get("name"))).ratio()
            if r >= 0.85:
                W.append(f"{live[i]['id']} and {live[j]['id']} have near-identical names; raise them as a possible "
                         "duplicate for the analyst")

    # gaps and limits
    for g in fl.get("gap_dispositions", []):
        o = g.get("outcome")
        if o not in GAP_OUTCOMES:
            E.append(f"gap {g.get('gap')}: outcome '{o}' is not one of {sorted(GAP_OUTCOMES)}")
        elif o == "open":
            NR.append(f"gap {g.get('gap')}: still open; the analyst decides")
        elif o == "carried" and g.get("gap") not in {l.get("id") for l in fl.get("accepted_limits", [])}:
            E.append(f"gap {g.get('gap')}: marked carried but not in accepted_limits")
        elif o == "resolved" and not g.get("note"):
            E.append(f"gap {g.get('gap')}: resolved with no note")
    for l in fl.get("accepted_limits", []):
        if not l.get("reason"):
            E.append(f"accepted limit {l.get('id')}: no reason")

    # passes
    passes = ps.get("passes", [])
    if not passes:
        NR.append("no second pass has been run")
    for p in passes:
        pw = f"pass {p.get('n')}"
        if p.get("independent") is not True and not p.get("limitation_note"):
            E.append(f"{pw}: not independent and no limitation note")
        if p.get("sources_unavailable") and not p.get("limitation_note"):
            E.append(f"{pw}: sources were unavailable but there is no limitation note")
        items = {q.get("id"): q for q in p.get("functions", [])}
        matched = {m.get("pass_item") for m in p.get("matches", [])}
        in_diff = {d.get("pass_item") for d in p.get("differences", [])}
        for m in p.get("matches", []):
            if m.get("pass_item") not in items:
                E.append(f"{pw}: match refers to unknown pass item {m.get('pass_item')}")
            if m.get("list_function") not in byid:
                E.append(f"{pw}: match refers to {m.get('list_function')}, which is not in the list")
        for qid, q in items.items():
            if qid not in matched and qid not in in_diff:
                E.append(f"{pw}: pass item {qid} '{q.get('name')}' is neither matched nor recorded as a difference")
        for d in p.get("differences", []):
            dw = f"{pw} difference {d.get('id')}"
            if d.get("kind") not in DIFF_KINDS:
                E.append(f"{dw}: kind '{d.get('kind')}' is not one of {sorted(DIFF_KINDS)}")
            dec = d.get("decision")
            if dec not in DIFF_DECISIONS:
                E.append(f"{dw}: decision '{dec}' is not one of {sorted(DIFF_DECISIONS)}")
            elif dec == "open":
                NR.append(f"{dw}: awaiting the analyst's decision")
            else:
                if not d.get("reason"):
                    E.append(f"{dw}: decided '{dec}' with no reason (write 'None stated')")
                if dec == "add":
                    rf = d.get("result_function")
                    if rf not in byid:
                        E.append(f"{dw}: decided 'add' but no function {rf or ''} was added to the list".replace("  ", " "))
            if d.get("list_function") and d["list_function"] not in byid:
                E.append(f"{dw}: refers to {d['list_function']}, which is not in the list")
        a_ = p.get("agreement", {})
        if a_ and a_.get("matched") is not None and a_["matched"] != len(p.get("matches", [])):
            E.append(f"{pw}: agreement.matched is {a_['matched']} but {len(p.get('matches', []))} matches are recorded")

    cc = fl.get("charter_check", {})
    if not cc.get("decided_by"):
        NR.append("the charter check (objectives answerable, scope covered) has not been decided")
    rd = fl.get("readiness", {})
    if not rd.get("declared_by"):
        NR.append("the analyst has not said the list is ready")
    elif rd.get("declared_by") != "analyst" and "analyst" not in rd.get("declared_by", "").lower():
        E.append("readiness can only be declared by the analyst")

    g = fl.get("gate", {})
    if g.get("decision") not in ("undecided", "approved"):
        E.append(f"gate: decision '{g.get('decision')}' must be undecided or approved")
    elif g["decision"] == "approved":
        if NR:
            E.append("gate is 'approved' but the list is not ready (see below)")
        for k in ("by", "date", "reason"):
            if not g.get(k):
                E.append(f"gate: approved with no '{k}'")
    elif not NR:
        NR.append("the gate decision is 'undecided'")
    return E, W, NR


def cmd_check(a):
    pr = load(a.prototype) if a.prototype else None
    E, W, NR = analyse(load(a.register), load(a.function_list), load(a.passes), pr)
    for title, lst in (("ERRORS", E), ("WARNINGS", W), ("NOT READY FOR THE GATE", NR)):
        print(f"{title}: {len(lst)}")
        for x in lst:
            print("  - " + x)
    if not E and not NR:
        print("Ready: the gate is recorded as approved.")
    sys.exit(1 if E else 0)


# ---------------------------------------------------------------- views
def cmd_views(a):
    fl, ps = load(a.function_list), load(a.passes)
    L = [f"# Function list {fl.get('list_version')} (from prototype {fl.get('based_on_prototype')})", "",
         f"Gate: {fl['gate'].get('decision')}"
         + (f" by {fl['gate'].get('by')} on {fl['gate'].get('date')}" if fl['gate'].get('by') else ""), "",
         "| Id | Function | Scope | Foreground | Decision | Verified | Validated | Support |",
         "|---|---|---|---|---|---|---|---|"]
    for f in fl["functions"]:
        sup = ", ".join(f"{s['source']} {s.get('location', '')}" for s in f.get("support", [])) or f.get("implied_reason", "")
        ver = {True: "yes", False: "no", None: "not yet"}[f["verification"].get("passed")]
        L.append(f"| {f['id']} | {f['name']} | {f.get('scope_area', '')} | {'yes' if f.get('foreground', True) else 'background'} "
                 f"| {f['disposition']}{': ' + f['disposition_reason'] if f.get('disposition_reason') else ''} "
                 f"| {ver} | {f['validation']['status']} | {sup} |")
    L += ["", "## Accepted limits", ""]
    for l in fl.get("accepted_limits", []):
        L.append(f"- {l['id']} ({l.get('about', '')}): {l.get('description', '')} Reason: {l.get('reason', '')}")
    L += ["", "## Second passes", ""]
    for p in ps.get("passes", []):
        a_ = p.get("agreement", {})
        L.append(f"### Pass {p.get('n')}: {'independent' if p.get('independent') else 'NOT independent'}"
                 f" ({p.get('method', '')})")
        if p.get("limitation_note"):
            L.append(f"Limitation: {p['limitation_note']}")
        if a_:
            L.append(f"Matched {a_.get('matched')} of {a_.get('pass_total')} pass items; the list has {a_.get('list_total')}. "
                     "Agreement measures consistency, not correctness.")
        L += ["", "| Difference | Kind | Description | Decision | Reason |", "|---|---|---|---|---|"]
        for d in p.get("differences", []):
            L.append(f"| {d.get('id')} | {d.get('kind')} | {d.get('description', '')} | {d.get('decision')} | {d.get('reason', '')} |")
        L.append("")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote {a.out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    q = sp.add_parser("init"); q.add_argument("prototype"); q.add_argument("register")
    q.add_argument("--out", default="function-list.json")
    q = sp.add_parser("check"); q.add_argument("register"); q.add_argument("function_list"); q.add_argument("passes")
    q.add_argument("--prototype")
    q = sp.add_parser("views"); q.add_argument("function_list"); q.add_argument("passes")
    q.add_argument("--out", default="function-list.md")
    a = ap.parse_args()
    {"init": cmd_init, "check": cmd_check, "views": cmd_views}[a.cmd](a)


if __name__ == "__main__":
    main()
```