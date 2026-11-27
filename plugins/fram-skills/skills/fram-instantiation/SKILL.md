---
name: "fram-instantiation"
description: "Choose and build concrete instances of a described FRAM model after potential variability (switch settings, active couplings, loops, time order, conditions). Claude proposes candidates, the analyst picks."
---

# FRAM instantiation (agreed model in, a set of agreed instances out)

**Skill version:** 0.1.0
**Method reference:** Hollnagel (2012), *FRAM*. An instantiation is the model as it would run on one occasion: which functions run, which couplings are live, in what order, under what conditions. The book describes instantiations but gives no procedure for choosing them; this skill's way of proposing them is its own, and every output says so.

## What this skill is for

It produces a small, agreed set of **instances** of the model. For each one it records:
- a short name and a very brief description;
- which way each **switch** in the model is set (for example cup route or pot route; milk last, milk first or none);
- how each **loop** is settled (a second pass, from the previous run, or not active);
- which functions do not run by choice (an optional step skipped), with a reason;
- the **conditions**, in plain words (four people, a rushed morning, the teapot in the dishwasher);
- what follows from those choices: running functions, active couplings, time order, unstudied functions on the path, and Preconditions nothing produces in this instance.

It **does not judge variability**. Deciding which plausible variations actually happen in an instance, and how they combine along the couplings, is the next skill's work (actual variability and aggregation). This skill does not start it.

## Roles: who decides what

The analyst decides. Claude proposes, responds to feedback and records. Claude goes first with candidate instances drawn from the model and the potential-variability record; the analyst picks, edits, adds or drops them. Claude never confirms an instance, never adds a function, aspect or coupling, and never changes an input file.

## Inputs

**Required**

| Id | Input | What is used |
|---|---|---|
| I1 | `function-descriptions.json` (fram-function-description) | Outputs and aspects; couplings are derived from it by the network matching rule |
| I2 | `function-list.json` (fram-function-verification) | Approved functions and list order |
| I3 | `potential-variability.json` (fram-potential-variability), agreed | Which functions were studied, their sources (a source of ideas for conditions), the upstream handover, and model changes still pending |

**Optional:** `variability-worklist.json` (its `instantiation`, and `rules.not_waited_on` for the loops); `charter.md`; `evidence-register.json`; `decision-log.md`; `potential-variability-summary.md`.

If I1, I2 or I3 is missing, say exactly what is missing and stop. If the potential-variability record was built on different descriptions or a different list, say so and ask whether to continue; do not reconcile them. If it is not agreed, say so and ask.

## Where state lives

Files in the analysis folder (the working directory unless the person names another), written with Write:

- `inst_tools.py`: the script at the end of this file, written out once per run.
- `instantiations.json`: the record, the single source of truth (format below).
- `instantiations.md`: readable tables, written by `inst_tools.py render`.
- `instantiations-summary.md`: plain-language summary for a reader who has never seen this skill.
- `decision-log.md`: shared and append only. Read its header and table and append rows in the same form (# | AI proposed | Human decision | Reason given), under the gate line "Gate G5 (instantiation)". If none exists, create one. Quote the analyst; write "None stated" if no reason was given; never rewrite earlier rows.

## Procedure

### 1. Open and take stock
Say in one sentence what is about to happen. Inventory what arrived in a short table (present or missing, version, what a missing item costs). Settle the mode from the potential-variability record (prospective or retrospective); in retrospective mode, the instance that happened must be one of the set.

**Pending model changes.** List every proposal in the potential-variability record still marked `open` or `send_back` (aspects, couplings or functions not yet applied). Ask the analyst whether to go ahead on the current version, with the pending changes named in every output, or to apply them first through the skills that own them. Record the answer in `pending_decision`.

### 2. Find the switches and loops
Write `inst_tools.py`, then run:

```
python3 -I inst_tools.py prepare function-descriptions.json function-list.json potential-variability.json [--worklist variability-worklist.json]
```

**Switches.** The script lists every function with two or more Outputs. Claude classifies each and proposes its options; the analyst confirms:
- `alternative`: the Outputs are exclusive ways the function can go (cup route or pot route). Each option names the Outputs it produces; one option may produce several (milk first produces "milk in the cup before the tea" and then "tea with milk"). An option that ends the process with nothing downstream (tea declined) is marked `end`: it need not be covered by an instance.
- `concurrent`: the Outputs are all produced together (cup left on the table and person told). One option, all Outputs.
Read the descriptions, not only the names: an Output that is a choice in the text is an alternative even if its name does not say so.

**Loops.** The script lists couplings that close a loop (on a cycle and pointing back to an earlier function in list order, plus any the worklist recorded as not waited on). For each, Claude says what kind it is, and the analyst confirms:
- a **repeat within one run** (tea found out of date sends the maker back to choose again);
- **carried over from the previous run** (the kettle emptied after the last brew);
- an **optional order** (milk put in first).

**Optional steps.** Note functions the descriptions call optional (a Control such as "warming the cup optional on the pot route"). They become candidates for `not_run` in an instance, with a reason.

Show switches, loops and optional steps in plain tables, not JSON. Log the analyst's confirmations.

### 3. Recommend a minimum, agree the number
Run `python3 -I inst_tools.py minimum instantiations.json`. The script's lower bound is the largest number of non-end options on any alternative switch: fewer instances cannot use every option once. Claude then **recommends a minimum** with its reasons, which may be higher than the script's bound, for example:
- a baseline is always required, and may not cover a stressed condition;
- a contrast pair (the same conditions, cup route against pot route) needs two instances;
- a finding from potential variability that only shows under a condition (a round of several people) needs an instance with that condition.

The default range is **3 to 5**. The analyst sets the number (`capacity.analyst_number`) and may go below the recommendation with a reason (`capacity.analyst_said`).

### 4. Propose candidates
Propose more candidates than the agreed number (about two more), so the analyst has a real choice. Each candidate has:
- **name** (a few words) and a **very brief description** (one sentence);
- **role**: `baseline` (an ordinary day; the set must contain one), `stressed`, `edge`, or `contrast` (with `pair_with`);
- **settings**: one option for every alternative switch;
- **loops**: for every loop-closing coupling, `iteration` (runs again, or a first pass), `previous_run` with its **state in plain words**, or `inactive`. The previous run may be a condition in its own right: "kettle **not** emptied after the previous brew" is as valid as "kettle emptied";
- **not_run**: functions skipped by choice, each with a reason;
- **conditions**: the circumstances in plain words. Draw them from the external sources in the potential-variability record (several people, interruptions, a supply run out, equipment not to hand, poor light), the worklist's instantiation, the charter and the evidence. Write the circumstance, not its effect: "four people asked at once", not "preferences imprecise";
- **why**: what makes it worth running, naming the potential-variability findings it exercises (function and source ids may be cited here, not in the conditions).

Together the candidates should be able to use every option of every alternative switch. Show them in one readable table (name, description, role, settings, conditions, why). The analyst picks, edits, adds or drops; record `decision` (chosen or dropped) and `reason` for each ("None stated" if none).

### 5. Build and confirm each instance
Run `python3 -I inst_tools.py build instantiations.json`. For each chosen candidate show:
- settings, loops, steps not run and conditions;
- **time order** (steps, with functions that can run side by side on one line), and any extra pass (F03 runs again after F04; F19 makes a first pass before F18);
- functions not running;
- **unstudied functions on the path** (running here but not confirmed in potential variability);
- **Preconditions nothing produces here** (a function runs although the step that produces its Precondition does not, such as the bag going into an unwarmed cup). Ask the analyst whether that is intended. If it is, record it in `analyst_note` (it may be a condition worth keeping); if not, change the candidate and rebuild.

The analyst gives feedback; Claude responds, changes the candidate, rebuilds and shows the result again. Record each round (`proposal_summary`, `analyst_said`, `response`, `changes`). Set `analyst_confirmed: true` only on the analyst's word. A rebuild that changes an instance's couplings or order resets its confirmation. Log each confirmation.

### 6. Coverage and unstudied functions
Run `python3 -I inst_tools.py check instantiations.json --descriptions function-descriptions.json --pv potential-variability.json`. Show the coverage warnings plainly: couplings active in no instance, options used in no instance. The analyst may accept a gap (record why) or change the set.

For **every unstudied function on an active path**, the analyst decides one of:
- `accept_unknown`: the next skill treats variability through this function as **unknown, not damped**. Say this plainly; an unstudied function is not a stable one;
- `send_back_pv`: return to fram-potential-variability to study it before the next skill;
- `change_instance`: change the set so the function is off the path.
The analyst may decide several functions at once ("accept all as unknown"); record a disposition per function with the analyst's words.

### 7. Gate, save and stop
When every switch, loop, candidate and instance is decided and confirmed, run `check` and `render`. Ask the analyst to accept the set. Record `gate` (decision, who, date, reason) and `status: agreed`, run `check` again (it refuses "agreed" while anything is not ready), write the summary, append to the decision log and send the files. Then **stop**. Offer the next step (actual variability and aggregation, instance by instance, in time order) and do not start it.

## instantiations.json (the record)

```json
{
  "inst_version": "i0.1", "status": "draft | agreed", "mode": "prospective | retrospective",
  "inputs": {"function-descriptions.json": "d0.1", "function-list.json": "f0.1", "potential-variability.json": "pv0.1", "pv_status": "agreed", "variability-worklist.json": "w0.1"},
  "version_check": {"pv_descriptions": "d0.1", "pv_list": "f0.1"},
  "pending_proposals": ["PA01"], "pending_decision": {"decision": "go_ahead | apply_first", "analyst_said": ""},
  "studied_functions": ["F02"],
  "departures": [{"id": "selection", "what": "..."}],
  "couplings": [{"id": "F07>F09:input:cup route chosen", "from": "F07", "output": "", "to": "F09", "aspect": "input"}],
  "switches": [{"id": "W3", "function": "F07", "outputs": [""], "kind": "alternative | concurrent",
                "options": [{"id": "W3a", "label": "Cup route", "outputs": ["Cup route chosen"], "end": false}],
                "analyst_confirmed": false, "note": ""}],
  "loops": [{"coupling": "F22>F05", "state": "", "aspect": "precondition", "closes_loop": true,
             "closes_loop_basis": "", "analyst_confirmed": false, "kind_note": "carried over from the previous run"}],
  "capacity": {"recommended_min": 3, "basis": "", "default_range": "3 to 5", "analyst_number": 4, "analyst_said": ""},
  "candidates": [{"id": "C1", "name": "", "description": "", "role": "baseline | stressed | edge | contrast", "pair_with": "",
                  "settings": {"W3": "W3a"},
                  "loops": {"F22>F05": {"resolution": "previous_run | iteration | inactive", "state": "kettle not emptied after the previous brew"}},
                  "not_run": {"F08": "reason"}, "conditions": [""], "why": "",
                  "decision": "open | chosen | dropped", "reason": ""}],
  "instances": [{"id": "I1", "from_candidate": "C1", "name": "", "running_functions": [], "not_running": [],
                 "active_couplings": [], "loops": {}, "order": {"1": ["F01", "F02"]}, "unordered": [],
                 "unstudied_on_path": [], "unmet_preconditions": [{"function": "", "precondition": "", "producer": "", "analyst_note": ""}],
                 "extra_passes": [], "analyst_confirmed": false,
                 "rounds": [{"n": 1, "proposal_summary": "", "analyst_said": "", "response": "", "changes": ""}]}],
  "unstudied_dispositions": [{"function": "F10", "instances": ["I1"], "decision": "accept_unknown | send_back_pv | change_instance", "reason": ""}],
  "proposed": [{"id": "PI01", "kind": "aspect | coupling | function", "text": "", "send_to": "", "disposition": "open | send_back | declined", "reason": ""}],
  "gate": {"decision": "undecided | agreed", "by": "", "date": "", "reason": ""}
}
```

If building instances shows something wrong with the model (a function that can never run, an Output that should be an option and is not), record a proposal in `proposed` for the skill that owns it (`fram-function-description` for aspects and couplings, `fram-function-verification` for functions). Never change the model here.

## Writing for the reader
`instantiations-summary.md` is read by people who have never seen FRAM or this skill. Lead with the instances in plain words: one short paragraph each (what happens, who is involved, the conditions, why it was chosen). Then: what each instance switches on and off; how the loops were settled; which steps were not studied in potential variability but are on the path, and what was decided for each (an unstudied step is not a stable one); model changes still pending; what the set does not cover; and the note that the way instances were chosen is this skill's, not the book's. Say that the instances were proposed by Claude and chosen and confirmed by the analyst, and that an instance is a "what if", not a forecast of how often it happens.

## Honesty rules
- No variability is judged here. Conditions are circumstances in plain words; what they do is decided in the next skill.
- An instance is not a prediction of frequency.
- An unstudied function on an active path is unknown, not stable. Say so wherever it appears.
- A Precondition nothing produces in an instance is shown, never hidden; the analyst says whether it is intended.
- Pending model changes are named in every output.
- Never add a function, aspect or coupling. Proposals go back to the skill that owns them.
- Never copy personal data into any file.

## Common failure modes

| Failure | What to do instead |
|---|---|
| Conditions written as effects ("preferences imprecise") | Write the circumstance ("four people asked at once") |
| Only stressed instances, no baseline | A baseline is required; the others are compared with it |
| A loop left to the script | Every loop is settled per instance; the previous run's state is stated |
| The kettle assumed emptied without asking | "Not emptied after the previous brew" is a valid state; ask |
| An unstudied function on the path treated as fine | Ask: accept as unknown, send back, or change the instance |
| A skipped step's missing Precondition passed over | Show it; ask if it is intended |
| Claude confirms an instance or the set | Only the analyst confirms |
| Starting the actual-variability work | Stop at the gate and offer it |

## The script

Write this to `inst_tools.py` with Write before step 2. Standard library only.

```python
#!/usr/bin/env python3
"""FRAM instantiation tools (selecting and building instances of a described model).

  prepare   build instantiations.json: couplings, candidate switches, loops, minimum
  minimum   the script's lower bound on the number of instances (after switches are classified)
  build     compute each chosen candidate as an instance: running functions, active
            couplings, loop settings, time order, unstudied functions on the path,
            preconditions nothing produces in this instance
  check     structure, coverage and gate-readiness checks
  render    write instantiations.md (readable tables)

Standard library only. The script never judges variability. It works out what the
analyst's choices imply for the model's structure, and checks the record is complete.
"""
import argparse, json, re, sys

RUN_ASPECTS = ["input", "precondition", "time"]       # what a function waits for
ASPECTS = ["input", "precondition", "resource", "control", "time"]
ROLES = {"baseline", "stressed", "edge", "contrast"}
SWITCH_KINDS = {"alternative", "concurrent"}
LOOP_RES = {"previous_run", "iteration", "inactive"}


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(obj, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


def norm(s):
    """Same state-name rule as fram-network-diagram."""
    s = re.sub(r"\s+", " ", str(s).strip().lower()).rstrip(".")
    out = []
    for w in s.split(" "):
        if len(w) > 3 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 2 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return " ".join(out)


def items(fn, aspect):
    a = (fn.get("aspects") or {}).get(aspect) or {}
    if a.get("state") != "described":
        return []
    return a.get("items") or []


def derive_couplings(desc):
    outs = [(fn["function"], it.get("label", "")) for fn in desc.get("functions", [])
            for it in items(fn, "output")]
    res = []
    for fn in desc.get("functions", []):
        for asp in ASPECTS:
            for it in items(fn, asp):
                if asp == "time" and it.get("timing") not in (None, "", "sequence"):
                    continue
                for (src, olab) in outs:
                    if norm(olab) == norm(it.get("label", "")):
                        res.append({"id": f"{src}>{fn['function']}:{asp}:{norm(olab)}",
                                    "from": src, "output": olab, "to": fn["function"], "aspect": asp})
    return res


def loop_closers(funcs, cps):
    """Couplings on a cycle that point back to an earlier function in list order."""
    pos = {f: i for i, f in enumerate(funcs)}
    succ = {f: set() for f in funcs}
    for c in cps:
        if c["from"] in succ and c["to"] in succ:
            succ[c["from"]].add(c["to"])
    def reach(x):
        seen, st = set(), [x]
        while st:
            y = st.pop()
            for z in succ[y]:
                if z not in seen:
                    seen.add(z); st.append(z)
        return seen
    R = {f: reach(f) for f in funcs}
    return [c for c in cps if c["from"] in R[c["to"]] and pos[c["to"]] < pos[c["from"]]]


# ---------------------------------------------------------------- prepare
def cmd_prepare(a):
    desc, flist, pv = load(a.descriptions), load(a.function_list), load(a.pv)
    wl = load(a.worklist) if a.worklist else None
    approved = {f["id"]: f for f in flist["functions"] if f.get("disposition", "approved") == "approved"}
    funcs = [f["id"] for f in flist["functions"] if f["id"] in approved and
             any(d["function"] == f["id"] for d in desc["functions"])]
    cps = [c for c in derive_couplings(desc) if c["from"] in approved and c["to"] in approved]
    # candidate switches: functions with two or more Outputs (Claude classifies, analyst confirms)
    switches, n = [], 0
    for fn in desc["functions"]:
        outs = [it["label"] for it in items(fn, "output")]
        if fn["function"] in approved and len(outs) >= 2:
            n += 1
            switches.append({"id": f"W{n}", "function": fn["function"], "outputs": outs,
                             "kind": "", "options": [], "analyst_confirmed": False, "note": ""})
    nw = set((wl or {}).get("rules", {}).get("not_waited_on", []))
    loops = []
    found = {f"{c['from']}>{c['to']}": c for c in loop_closers(funcs, cps)}
    for key in sorted(nw - set(found)):          # worklist loops the walk did not pick out
        c = next((x for x in cps if f"{x['from']}>{x['to']}" == key), None)
        if c:
            found[key] = c
    for key, c in found.items():
        loops.append({"coupling": key, "state": c["output"], "aspect": c["aspect"], "closes_loop": True,
                      "closes_loop_basis": "worklist not_waited_on" if key in nw else "on a cycle, points back to an earlier function in list order",
                      "analyst_confirmed": False})
    studied = [f["function"] for f in pv.get("functions", []) if f.get("status") == "confirmed"]
    pending = [p["id"] for p in pv.get("proposed", []) if p.get("disposition") in ("open", "send_back")]
    rec = {
        "inst_version": "i0.1", "status": "draft", "mode": pv.get("mode", ""),
        "inputs": {"function-descriptions.json": desc.get("description_version", ""),
                   "function-list.json": flist.get("list_version", ""),
                   "potential-variability.json": pv.get("pv_version", ""),
                   "pv_status": pv.get("status", ""),
                   "variability-worklist.json": (wl or {}).get("worklist_version") if wl else None},
        "version_check": {"pv_descriptions": pv.get("inputs", {}).get("function-descriptions.json"),
                          "pv_list": pv.get("inputs", {}).get("function-list.json")},
        "pending_proposals": pending, "pending_decision": {"decision": "", "analyst_said": ""},
        "studied_functions": studied,
        "departures": [{"id": "selection", "what": "Hollnagel (2012) describes instantiation but gives no "
                        "procedure for choosing which instances to study. Candidates here are proposed by "
                        "Claude from the model's switches and the potential-variability record, and chosen "
                        "by the analyst."}],
        "couplings": cps, "switches": switches, "loops": loops,
        "capacity": {"recommended_min": None, "basis": "", "default_range": "3 to 5",
                     "analyst_number": None, "analyst_said": ""},
        "candidates": [], "instances": [], "unstudied_dispositions": [], "proposed": [],
        "gate": {"decision": "undecided", "by": "", "date": "", "reason": ""},
    }
    save(rec, a.out)
    print(f"Wrote {a.out}: {len(funcs)} functions, {len(cps)} couplings, {len(switches)} candidate "
          f"switch(es), {len(loops)} coupling(s) closing loops, {len(studied)} studied in pv, "
          f"{len(pending)} pending proposal(s).")
    for s in switches:
        print(f"  {s['id']} {s['function']}: " + " | ".join(s["outputs"]))
    for l in loops:
        print(f"  loop {l['coupling']} ({l['aspect']}: {l['state']})"
              + f"  [{l['closes_loop_basis']}]")


def recommend_min(rec):
    alts = [s for s in rec["switches"] if s.get("kind") == "alternative"]
    best, why = 1, "one baseline"
    for s in alts:
        k = sum(1 for o in s["options"] if not o.get("end"))
        if k > best:
            best, why = k, f"{s['function']} has {k} options to cover"
    return best, why


def cmd_minimum(a):
    rec = load(a.record)
    m, why = recommend_min(rec)
    rec["capacity"]["recommended_min"], rec["capacity"]["basis"] = m, why
    save(rec, a.record)
    print(f"Recommended minimum (script's lower bound): {m} ({why}); a baseline is always required.")


# ---------------------------------------------------------------- build
def build_instance(rec, cand):
    cps = rec["couplings"]
    funcs = sorted({c["from"] for c in cps} | {c["to"] for c in cps})
    sw = {s["function"]: s for s in rec["switches"] if s.get("kind") == "alternative"}
    loops = {l["coupling"]: l for l in rec["loops"] if l.get("closes_loop")}
    lset = cand.get("loops", {})
    not_run = set(cand.get("not_run", {}))
    chosen = {}
    for fid, s in sw.items():
        opt = next((o for o in s["options"] if o["id"] == cand.get("settings", {}).get(s["id"])), None)
        chosen[fid] = {norm(x) for x in opt["outputs"]} if opt else set()
    def out_active(fid, out, running):
        return fid in running and (fid not in sw or norm(out) in chosen[fid])
    def cp_active(c, running):
        key = f"{c['from']}>{c['to']}"
        if key in loops and lset.get(key, {}).get("resolution") != "iteration":
            return False
        return out_active(c["from"], c["output"], running) and c["to"] in running
    has_input = {f: any(c["to"] == f and c["aspect"] == "input" for c in cps) for f in funcs}
    running = set()
    while True:
        new = set(running)
        for f in funcs:
            if f in not_run or f in new:
                continue
            ins = [c for c in cps if c["to"] == f and c["aspect"] == "input"]
            if not has_input[f] or any(out_active(c["from"], c["output"], new) and
                                       not (f"{c['from']}>{c['to']}" in loops and
                                            lset.get(f"{c['from']}>{c['to']}", {}).get("resolution") != "iteration")
                                       for c in ins):
                new.add(f)
        if new == running:
            break
        running = new
    active = [c for c in cps if cp_active(c, running)]
    # time order over active, non-loop couplings
    needs = {f: set() for f in running}
    for c in active:
        if c["aspect"] in RUN_ASPECTS and f"{c['from']}>{c['to']}" not in loops:
            needs[c["to"]].add(c["from"])
    order, done, k = {}, set(), 0
    while True:
        k += 1
        ready = sorted(f for f in running if f not in done and needs[f] <= done)
        if not ready:
            break
        order[str(k)] = ready
        done |= set(ready)
    unordered = sorted(running - done)
    prev = {k: v for k, v in lset.items() if v.get("resolution") == "previous_run"}
    unmet = []
    for f in sorted(running):
        by_state = {}
        for c in cps:
            if c["to"] == f and c["aspect"] == "precondition":
                by_state.setdefault(norm(c["output"]), []).append(c)
        for st, group in sorted(by_state.items()):
            if any(c in active for c in group):
                continue
            if any(f"{c['from']}>{c['to']}" in prev for c in group):
                continue          # supplied by the previous run; its state is stated in the loop setting
            unmet.append({"function": f, "precondition": group[0]["output"],
                          "producer": ", ".join(sorted({c["from"] for c in group})), "analyst_note": ""})
    passes = []
    for key, v in lset.items():
        if v.get("resolution") == "iteration" and key in loops:
            u, w = key.split(">")
            if u in running and w in running:
                asp = loops[key]["aspect"]
                passes.append(f"{w} runs again after {u} ({loops[key]['state']})" if asp == "input"
                              else f"{u} makes a first pass before {w} ({loops[key]['state']})")
    studied = set(rec.get("studied_functions", []))
    return {"id": cand["id"].replace("C", "I", 1), "from_candidate": cand["id"], "name": cand["name"],
            "running_functions": sorted(running), "not_running": sorted(set(funcs) - running),
            "active_couplings": [c["id"] for c in active],
            "loops": lset, "order": order, "unordered": unordered,
            "unstudied_on_path": sorted(running - studied),
            "unmet_preconditions": unmet, "extra_passes": passes,
            "analyst_confirmed": False, "rounds": []}


def cmd_build(a):
    rec = load(a.record)
    keep = {i["from_candidate"]: i for i in rec["instances"]}
    out = []
    for cand in rec["candidates"]:
        if cand.get("decision") != "chosen":
            continue
        inst = build_instance(rec, cand)
        old = keep.get(cand["id"])
        if old:   # keep the analyst's history and notes; a rebuild resets confirmation
            inst["rounds"] = old.get("rounds", [])
            notes = {(u["function"], u["precondition"]): u.get("analyst_note", "")
                     for u in old.get("unmet_preconditions", [])}
            for u in inst["unmet_preconditions"]:
                u["analyst_note"] = notes.get((u["function"], u["precondition"]), "")
            if old.get("analyst_confirmed") and (old.get("active_couplings") != inst["active_couplings"]
                                                 or old.get("order") != inst["order"]):
                print(f"   {inst['id']}: structure changed since the analyst confirmed it; confirmation reset")
            elif old.get("analyst_confirmed"):
                inst["analyst_confirmed"] = True
        out.append(inst)
        print(f"{inst['id']} {inst['name']}: {len(inst['running_functions'])} running, "
              f"{len(inst['active_couplings'])} active couplings, {len(inst['order'])} steps in time order"
              + (f"; unstudied on path: {', '.join(inst['unstudied_on_path'])}" if inst['unstudied_on_path'] else "")
              + (f"; NOT ORDERED: {', '.join(inst['unordered'])}" if inst['unordered'] else ""))
        for u in inst["unmet_preconditions"]:
            print(f"   {u['function']} runs without its Precondition '{u['precondition']}' (from {u['producer']}) produced here")
        for x in inst["extra_passes"]:
            print(f"   {x}")
    rec["instances"] = out
    save(rec, a.record)


# ---------------------------------------------------------------- check
def cmd_check(a):
    rec = load(a.record)
    E, W, NR = [], [], []
    desc = load(a.descriptions) if a.descriptions else None
    pv = load(a.pv) if a.pv else None
    if desc and rec["inputs"]["function-descriptions.json"] != desc.get("description_version"):
        E.append("inputs: function-descriptions.json version does not match the file.")
    vc = rec.get("version_check", {})
    if vc.get("pv_descriptions") and vc["pv_descriptions"] != rec["inputs"]["function-descriptions.json"]:
        E.append("The potential-variability record was built on different descriptions from this record.")
    if pv and pv.get("status") != "agreed":
        W.append("The potential-variability record is not agreed.")
    if rec.get("pending_proposals") and not rec["pending_decision"].get("decision"):
        NR.append("Pending proposals " + ", ".join(rec["pending_proposals"]) +
                  ": the analyst has not decided whether to go ahead on the current version.")
    if not any(d.get("id") == "selection" for d in rec.get("departures", [])):
        E.append("departures: the 'selection' note (instance choice is not set by the book) must be stated.")

    for s in rec["switches"]:
        P = f"switch {s['id']} ({s['function']}): "
        if s.get("kind") not in SWITCH_KINDS:
            NR.append(P + "not yet classified as alternative or concurrent.")
        if not s.get("analyst_confirmed"):
            NR.append(P + "not yet confirmed by the analyst.")
        if s.get("kind") == "alternative":
            if len(s.get("options", [])) < 2:
                E.append(P + "an alternative switch needs two or more options.")
            used = set()
            for o in s["options"]:
                for x in o.get("outputs", []):
                    if norm(x) not in {norm(y) for y in s["outputs"]}:
                        E.append(P + f"option {o.get('id')} names '{x}', which is not an Output of {s['function']}.")
                    used.add(norm(x))
            for x in s["outputs"]:
                if norm(x) not in used:
                    E.append(P + f"Output '{x}' is in no option.")
    for l in rec["loops"]:
        if not l.get("analyst_confirmed"):
            NR.append(f"loop coupling {l['coupling']}: whether it closes a loop is not confirmed by the analyst.")
    loops = {l["coupling"] for l in rec["loops"] if l.get("closes_loop")}

    cap = rec.get("capacity", {})
    if cap.get("analyst_number") is None:
        NR.append("capacity: the analyst has not set the number of instances.")
    cands = {c["id"]: c for c in rec["candidates"]}
    chosen = [c for c in cands.values() if c.get("decision") == "chosen"]
    alts = [s for s in rec["switches"] if s.get("kind") == "alternative"]
    for c in cands.values():
        P = f"candidate {c['id']}: "
        for fld in ("name", "description", "role", "why"):
            if not c.get(fld):
                E.append(P + f"'{fld}' is empty.")
        if c.get("description") and len(c["description"].split()) > 30:
            W.append(P + "description is long; keep it very brief (one sentence).")
        if c.get("role") and c["role"] not in ROLES:
            E.append(P + "role must be baseline, stressed, edge or contrast.")
        if c.get("role") == "contrast" and c.get("pair_with") not in cands:
            E.append(P + "a contrast candidate must name the candidate it is paired with.")
        for s in alts:
            if c.get("settings", {}).get(s["id"]) not in {o["id"] for o in s["options"]}:
                E.append(P + f"no option set for switch {s['id']} ({s['function']}).")
        for key in loops:
            res = c.get("loops", {}).get(key, {}).get("resolution")
            if res not in LOOP_RES:
                E.append(P + f"loop {key} is not resolved (previous_run, iteration or inactive).")
            elif res == "previous_run" and not c["loops"][key].get("state"):
                E.append(P + f"loop {key} is from the previous run but its state is not stated "
                         "(e.g. 'kettle emptied' or 'kettle not emptied after the previous brew').")
        for fid, why in c.get("not_run", {}).items():
            if not why:
                E.append(P + f"{fid} is set not to run with no reason.")
        for cond in c.get("conditions", []):
            if re.search(r"\bS\d+\b|plausib|imprecise|too late|too early", cond, re.I):
                W.append(P + f"condition '{cond}' reads like a variability judgement; record the condition in plain words and leave judging to the next skill.")
        if c.get("decision") not in ("open", "chosen", "dropped"):
            E.append(P + "decision must be open, chosen or dropped.")
        elif c["decision"] == "open":
            NR.append(P + "awaiting the analyst's choice.")
        elif not c.get("reason"):
            E.append(P + "chosen or dropped without a reason (write 'None stated').")
    if chosen and not any(c.get("role") == "baseline" for c in chosen):
        E.append("No baseline instance is chosen: the set must include an ordinary-day baseline.")
    m = cap.get("recommended_min")
    if chosen and m and len(chosen) < m and not cap.get("analyst_said"):
        E.append(f"{len(chosen)} instance(s) chosen, below the recommended minimum of {m}, with no recorded reason.")
    if cap.get("analyst_number") and len(chosen) > cap["analyst_number"]:
        W.append(f"{len(chosen)} instances chosen against a stated number of {cap['analyst_number']}.")

    insts = {i["from_candidate"]: i for i in rec["instances"]}
    for c in chosen:
        if c["id"] not in insts:
            NR.append(f"candidate {c['id']} is chosen but not built (run build).")
    for i in rec["instances"]:
        P = f"instance {i['id']}: "
        if i.get("unordered"):
            E.append(P + "functions cannot be put in time order (an unresolved loop?): " + ", ".join(i["unordered"]))
        if not i.get("analyst_confirmed"):
            NR.append(P + "not yet confirmed by the analyst.")
        elif not i.get("rounds"):
            E.append(P + "confirmed with no recorded round.")
        for u in i.get("unmet_preconditions", []):
            if not u.get("analyst_note"):
                NR.append(P + f"{u['function']} runs without its Precondition here; the analyst has not said whether that is intended.")
    # coverage
    if rec["instances"]:
        used = set().union(*[set(i["active_couplings"]) for i in rec["instances"]])
        for c in rec["couplings"]:
            key = f"{c['from']}>{c['to']}"
            if c["id"] not in used and key not in loops:
                W.append(f"coverage: coupling {c['from']} -> {c['to']} ({c['aspect']}: {c['output']}) is active in no instance.")
        for s in alts:
            got = {c.get("settings", {}).get(s["id"]) for c in chosen}
            for o in s["options"]:
                if o["id"] not in got and not o.get("end"):
                    W.append(f"coverage: option '{o['label']}' of {s['function']} is used in no instance.")
        unst = sorted(set().union(*[set(i["unstudied_on_path"]) for i in rec["instances"]]))
        disp = {d["function"]: d for d in rec.get("unstudied_dispositions", [])}
        for f in unst:
            d = disp.get(f)
            if not d or d.get("decision") in (None, "", "open"):
                NR.append(f"unstudied function {f} is on an active path; the analyst has not decided "
                          "(accept_unknown, send_back_pv or change_instance).")
            elif d["decision"] not in ("accept_unknown", "send_back_pv", "change_instance"):
                E.append(f"unstudied function {f}: decision must be accept_unknown, send_back_pv or change_instance.")
            elif not d.get("reason"):
                E.append(f"unstudied function {f}: decided without a reason (write 'None stated').")
    for p in rec.get("proposed", []):
        if p.get("disposition") not in ("open", "send_back", "declined"):
            E.append(f"proposed {p.get('id')}: disposition must be open, send_back or declined.")
        elif p["disposition"] == "open":
            NR.append(f"proposed {p['id']}: awaiting the analyst's decision.")
    g = rec.get("gate", {})
    if g.get("decision") == "agreed":
        if NR:
            E.append("gate is 'agreed' but the record is not ready (see below).")
        for fld in ("by", "date", "reason"):
            if not g.get(fld):
                E.append(f"gate: '{fld}' is empty.")
    for title, lst in (("ERRORS", E), ("WARNINGS", W), ("NOT READY FOR THE GATE", NR)):
        print(f"{title}: {len(lst)}")
        for x in lst:
            print("  - " + x)
    if not E and not NR:
        print("Ready for the gate (the analyst decides).")
    sys.exit(1 if E else 0)


# ---------------------------------------------------------------- render
def cmd_render(a):
    rec = load(a.record)
    cands = {c["id"]: c for c in rec["candidates"]}
    sw = {s["id"]: s for s in rec["switches"]}
    L = [f"# Instantiations ({rec['inst_version']}, {rec['status']})", "",
         f"Mode: {rec['mode']}. Built on descriptions {rec['inputs']['function-descriptions.json']}, "
         f"potential variability {rec['inputs']['potential-variability.json']}.", ""]
    if rec.get("pending_proposals"):
        L += [f"Pending model changes not yet applied: {', '.join(rec['pending_proposals'])}. "
              f"Decision: {rec['pending_decision'].get('decision') or 'not yet made'}.", ""]
    L += ["## Departures and notes", ""] + [f"- {d['what']}" for d in rec["departures"]]
    L += ["", "## Switches in the model", "", "| Switch | Function | Kind | Options |", "|---|---|---|---|"]
    for s in rec["switches"]:
        opts = "; ".join(f"{o['id']} {o['label']}" + (" (end)" if o.get("end") else "") for o in s["options"]) or ", ".join(s["outputs"])
        L.append(f"| {s['id']} | {s['function']} | {s['kind'] or 'not classified'} | {opts} |")
    L += ["", "## Loops", "", "| Coupling | State | Closes a loop |", "|---|---|---|"]
    for l in rec["loops"]:
        L.append(f"| {l['coupling']} | {l['state']} | {'yes' if l['closes_loop'] else 'no'} |")
    cap = rec["capacity"]
    L += ["", f"Recommended minimum number of instances: {cap.get('recommended_min')} ({cap.get('basis')}). "
          f"Analyst's number: {cap.get('analyst_number')}. {cap.get('analyst_said', '')}", "",
          "## Candidates", "", "| Id | Name | Description | Role | Decision |", "|---|---|---|---|---|"]
    for c in rec["candidates"]:
        L.append(f"| {c['id']} | {c['name']} | {c.get('description', '')} | {c.get('role', '')} | "
                 f"{c.get('decision', '')}: {c.get('reason', '')} |")
    for i in rec["instances"]:
        c = cands.get(i["from_candidate"], {})
        L += ["", f"## {i['id']} {i['name']}", "", c.get("description", ""), "",
              f"Role: {c.get('role', '')}. Why: {c.get('why', '')}", "", "**Settings**", ""]
        for sid, oid in c.get("settings", {}).items():
            o = next((x for x in sw[sid]["options"] if x["id"] == oid), {})
            L.append(f"- {sw[sid]['function']}: {o.get('label', oid)}")
        for key, v in c.get("loops", {}).items():
            L.append(f"- Loop {key}: {v.get('resolution')}" + (f" ({v['state']})" if v.get("state") else ""))
        for fid, why in c.get("not_run", {}).items():
            L.append(f"- {fid} does not run: {why}")
        L += ["", "**Conditions**", ""] + ([f"- {x}" for x in c.get("conditions", [])] or ["- none stated"])
        L += ["", "**Time order**", ""]
        for k, fs in i["order"].items():
            L.append(f"{k}. {', '.join(fs)}")
        L += [f"- {x}" for x in i.get("extra_passes", [])]
        L += ["", f"Not running: {', '.join(i['not_running']) or 'none'}",
              f"Unstudied functions on the path: {', '.join(i['unstudied_on_path']) or 'none'}"]
        for u in i["unmet_preconditions"]:
            L.append(f"Runs without its Precondition produced here: {u['function']} ('{u['precondition']}', from {u['producer']})"
                     + (f". Analyst: {u['analyst_note']}" if u.get("analyst_note") else ""))
    if rec.get("unstudied_dispositions"):
        L += ["", "## Unstudied functions on active paths", "", "| Function | Decision | Reason |", "|---|---|---|"]
        for d in rec["unstudied_dispositions"]:
            L.append(f"| {d['function']} | {d['decision']} | {d.get('reason', '')} |")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote {a.out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    q = sp.add_parser("prepare")
    q.add_argument("descriptions"); q.add_argument("function_list"); q.add_argument("pv")
    q.add_argument("--worklist"); q.add_argument("--out", default="instantiations.json")
    q = sp.add_parser("minimum"); q.add_argument("record")
    q = sp.add_parser("build"); q.add_argument("record")
    q = sp.add_parser("check"); q.add_argument("record")
    q.add_argument("--descriptions"); q.add_argument("--pv")
    q = sp.add_parser("render"); q.add_argument("record"); q.add_argument("--out", default="instantiations.md")
    a = ap.parse_args()
    {"prepare": cmd_prepare, "minimum": cmd_minimum, "build": cmd_build, "check": cmd_check, "render": cmd_render}[a.cmd](a)


if __name__ == "__main__":
    main()
```