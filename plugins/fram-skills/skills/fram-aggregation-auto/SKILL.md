---
name: "fram-aggregation-auto"
description: "Automatic FRAM Step 3: for each agreed instance, Claude selects actual variability, propagates it with Hollnagel Tables 7.1-7.5, reports resonance, dampers and unknowns per instance plus a summary, then one end review."
---

# FRAM aggregation, automatic version (agreed instances in, one report per instance plus a summary out)

**Skill version:** 0.1.0
**Method reference:** Hollnagel (2012), *FRAM*, Chapter 6 (potential versus actual variability) and Chapter 7 (upstream-downstream coupling, Tables 7.1 to 7.5); Chapter 8 for damping. The book gives the coupling tables but no procedure for choosing actual variability, combining effects at a function or recognising resonance. This skill's rules for those are its own, are listed as departures, and are stated in every output.

## What this skill is for

It runs Step 3 over the whole agreed set of instances in one pass:

```
for each agreed instance n in the set:
    run aggregation on n        → aggregation-n.json + report-n.md
then
    integrate all n             → aggregation-integration.json + aggregation-summary.md
```

For each instance it decides which plausible variations become **actual** under the instance's conditions, follows them along the live couplings in time order, and reports:
- **resonance findings**: two or more separate ↑ routes meeting at one function (the strongest grade);
- **amplifying chains**: single ↑ routes of two or more couplings (a lower grade);
- **loop amplification**: variability that comes back round a loop to the function it started from;
- **dampers**: damping links and damped functions, plus possible dampers Claude noticed but did not credit;
- **unknown breaks**: unstudied functions on the path, especially those that pass ↑ on undamped.

The summary compares instances: findings that recur, what each instance adds to the baseline, dampers present in every instance or only some, hub functions, unstudied functions worth sending back, and couplings selected differently across instances.

It **does not** propose remedies (that is Step 4), never changes the model, and never starts the guided version.

## Roles: who decides what

This is the **automatic** version. Claude makes every judgement in one pass and tags it (`rule`, from the tables; `claude`, Claude's judgement). The analyst decides once, at the end: accept or send back, for the whole set or single instances. Until then every file says **UNREVIEWED**. Claude never marks anything accepted itself, and never presents an automatic result as the analyst's.

The only times Claude asks anything before the end are when a required input is missing, not agreed, or out of step (step 1).

## Inputs

**Required** (stop without them):

| Id | File | Produced by | Used for |
|---|---|---|---|
| R1 | `instantiations.json`, status agreed | fram-instantiation | The set of instances: running functions, live couplings with aspects, time order, loop settings, conditions, unmet Preconditions, decisions on unstudied functions, pending model changes |
| R2 | `potential-variability.json`, status agreed | fram-potential-variability | Which guide words are plausible for each Output and receiver, their meanings and sources; which functions were studied |
| R3 | `function-descriptions.json` | fram-function-description | What each function does (for the story and possible dampers); the version check |

**Optional:** `charter.md` (outcome of interest, purpose), `decision-log.md`, `function-list.json`, `evidence-register.json`.

## Where state lives

Files in the analysis folder (the working directory unless the person names another). Copy attached inputs there first.

- `agg_tools.py`: the script at the end of this file, written out once per run with Write.
- `aggregation-<I>.json`: one record per instance, the single source of truth (format below).
- `sel-<I>.json`: Claude's selections for that instance (format below).
- `report-<I>.md`: per-instance report, written by the script.
- `aggregation-integration.json`, `aggregation-summary-notes.md` (Claude's overview), `aggregation-summary.md`.
- `decision-log.md`: shared and append only. Read its header and table and append rows in the same form (# | AI proposed | Human decision | Reason given) under the gate line "Gate G6 (aggregation, automatic)". If none exists, create one. Never rewrite earlier rows.

## Procedure

### 1. Open and take stock
Say in one sentence what is about to happen. Write `agg_tools.py`, then run:

```
python3 -I agg_tools.py inventory --folder .
```

Show its table. Then:
- **A required input is missing (exit 2):** say which, what it is used for and which skill produces it, ask the person to attach it or connect the folder, and **stop**. Never rebuild it from a summary.
- **Something to ask about (exit 1):** not agreed, built on a different version, or unstudied functions not accepted as unknown at instantiation. Say exactly what, ask **once** whether to go on, and log the answer. Never reconcile versions yourself.
- **All present (exit 0):** one line, for example "3 instances, I1 to I3, prospective; pending model change PA01 will be named in every report", and go on without further questions.

**Outcome of interest.** If `charter.md` is present, read the question and the useful answer and name the function or functions whose Output is the outcome (for the tea model, the cup handed over). State your choice and its basis in one line; it only sharpens the ranking. Without a charter, use none and say so.

### 2. Prepare
```
python3 -I agg_tools.py prepare instantiations.json potential-variability.json function-descriptions.json --outcome F21 --outcome-basis "charter: ..."
```
It writes `aggregation-<I>.json` for every instance confirmed at instantiation, with one entry per live coupling. Couplings from unstudied functions are already `unknown`; the rest need a selection.

### 3. For each instance, in the order of the set
**a. Read** the record's conditions, the descriptions of the running functions, and for each live coupling the plausible words and their meanings in the potential-variability record.

**b. Select the actual variability.** For every coupling that needs one, choose **one timing word** and **one precision word**:
- Only words judged plausible for that Output and receiver (on time and precise are always allowed).
- **Default is on time and precise.** Choose anything else only when a listed condition makes it likely, or the potential-variability record shows it as known actual variability. "Actual" means a significant likelihood under these conditions, not certainty (Chapter 6).
- Cite the conditions by index (`conditions_used`, 0-based) and give the basis in plain words. If no listed condition supports it but you still think it likely, say why and set confidence `low`.
- Choose `acceptable` where the Output is usable but needs adjustment by the receiver; it counts as no change.
- Set `receiver_waiting: true` only for a too-early Input to a function that is idle until it arrives, with the reason in the basis. It is the only way to count early as damping.
- Judge each coupling on its own Output and conditions. Do not pick a variation because of what it would do downstream, and do not hold back to make an instance look calm.
- Record confidence (`high`, `medium`, `low`) for every selection.

Write `sel-<I>.json` and run:
```
python3 -I agg_tools.py apply aggregation-<I>.json sel-<I>.json
python3 -I agg_tools.py run aggregation-<I>.json
```

**c. Read the results** and add, in the same selections file:
- `story`: a plain-language walk-through of the instance in time order (about 150 to 300 words): what varies, where routes meet, where variability dies out, and where the analysis cannot see (unstudied functions). Say what the script found; do not add findings it did not compute.
- `claude_notes`: possible dampers (`kind: potential_damper`, `ref`: function id) where a function's description shows a check, a Control or a person who could catch an arriving ↑ (for example, asking again before adding milk). These are **not credited**: the combination rule does not let a function absorb ↑. Other observations use `kind: observation`.

Apply and run again, then:
```
python3 -I agg_tools.py check aggregation-<I>.json
python3 -I agg_tools.py report aggregation-<I>.json --descriptions function-descriptions.json
```
Fix every error before moving on. Warnings may stand; mention them in the story if they matter.

### 4. Integrate
```
python3 -I agg_tools.py integrate aggregation-I1.json aggregation-I2.json ...
```
Read `aggregation-integration.json` and write `aggregation-summary-notes.md`: a plain overview for a reader who has never seen FRAM (about 200 to 400 words). Lead with the strongest findings (resonance that recurs across instances), then what the stressed or edge instances add to the baseline, the dampers present in every instance, the unstudied functions that most limit the analysis, and any coupling selected differently across instances that no condition explains. Then:
```
python3 -I agg_tools.py summary aggregation-integration.json --descriptions function-descriptions.json
```

### 5. The single gate, save and stop
Send the reports and the summary. In the reply, give a short overview: the findings in one or two sentences, how many items are in "check these first", and that everything is unreviewed. Ask the analyst to **accept** or **send back**, for the whole set or for named instances, with a one-line reason. Record it:
```
python3 -I agg_tools.py gate aggregation-I1.json ... aggregation-integration.json --decision accept --by "<name>" --reason "<their words>"
```
(`gate` refuses accept while errors remain.) Re-run `report` and `summary` so the files show the decision, append the decision-log rows, and send the updated files.

If the person is not there to answer, leave everything **UNREVIEWED**, say so, and stop.

**Decision-log rows:** one per inventory question asked (with the answer), one per instance ("AI proposed: selections and results for I2, n variations, k resonance findings"; "Human decision: not reviewed, automatic run"), and one for the gate with the analyst's words ("None stated" if no reason).

Then **stop**. Offer Step 4 (consequences: monitoring and damping) or the guided version as an independent check, and start neither.

## Selections file (`sel-<I>.json`)

```json
{
  "actual": {
    "F02>F03:control:preference known": {"timing": "too_late", "precision": "imprecise",
        "basis": "four orders taken at once", "conditions_used": [0, 1], "confidence": "medium"},
    "F06>F11:time:water boiled": {"timing": "on_time", "precision": "precise", "confidence": "high"}
  },
  "story": "",
  "claude_notes": [{"kind": "potential_damper", "ref": "F19", "text": ""}]
}
```
Keys of `actual` are coupling ids exactly as in `aggregation-<I>.json`. Every coupling that needs a selection must have one, including on time and precise.

## aggregation-<I>.json (the record)

```json
{
  "agg_version": "a0.1", "skill": "fram-aggregation-auto", "skill_version": "0.1.0",
  "status": "unreviewed | accepted | sent_back", "instance": "I2", "name": "", "description": "", "role": "baseline | stressed | edge | contrast",
  "conditions": [""], "loops": {}, "order": {"1": ["F01"]}, "running_functions": [], "unstudied_on_path": [],
  "inputs": {"instantiations.json": "i0.1", "potential-variability.json": "pv0.1", "function-descriptions.json": "d0.1"},
  "pending_proposals": ["PA01"], "outcome_functions": ["F21"], "outcome_basis": "",
  "departures": [{"id": "", "what": ""}],
  "actual": [{"coupling": "", "from": "", "output": "", "to": "", "aspect": "", "studied": true,
              "plausible": {"timing": [], "precision": []}, "elaborate_plausible": [],
              "timing": "on_time", "precision": "precise", "receiver_waiting": false,
              "basis": "", "conditions_used": [], "confidence": "high", "provenance": "claude | rule"}],
  "unmet_preconditions": [{"function": "", "precondition": "", "producer": "", "analyst_note": "", "counted": true}],
  "claude_notes": [], "story": "",
  "results": {"links": [], "functions": {}, "seeds": [], "converging": [], "chains": [], "loop_amplification": [],
              "damping_links": [], "damped_functions": [], "unknown_breaks": [], "cross_aspect": [], "check_first": []},
  "gate": {"decision": "undecided | accept | send_back", "by": "", "date": "", "reason": ""}
}
```

## The rules the script applies

- **Coupling effect** (Tables 7.1 to 7.5): the worse of the timing effect and the precision effect for the aspect the Output arrives as. On time and precise damp (↓); acceptable is no change (↔); too late, omission and imprecise are ↑; too early depends on the aspect (↑, except Resource ↔, and Input ↓ only when the receiver was waiting).
- **Combination at a function** (worst incoming wins): any ↑ in gives ↑; otherwise any unknown input gives unknown; damped only if no ↑ or unknown arrives and at least one input is ↓.
- **Passing on:** a function that is ↑ makes all its Outputs ↑. Otherwise each Output keeps the effect of its own selected variability. Unknown is not passed on as a status, so one unstudied supplier does not hide the rest of the instance; it is shown as "unknown (inputs from unstudied ...)".
- **Unstudied functions:** their Outputs are unknown, and they pass any ↑ on undamped.
- **Unmet Preconditions:** an omission (↑) unless the analyst noted at instantiation that it is intended.
- **Cross-aspect:** when the Time input is too late or omitted, the function's Preconditions may be assumed and skipped, and its Controls loosened (ETTO). These are flagged, not scored.
- **Resonance:** two or more separate ↑ routes from different upstream functions meeting at one function. A route that only comes back round a loop through the same function is loop amplification. A convergence that receives another convergence's ↑ says it builds on it.

## Writing for the reader

Reports and the summary are read by people who have never seen FRAM or this skill. Plain words, no internal labels in the story or overview. Each report already states its status, inputs, pending model changes and departures; do not remove them. Say that "actual" means likely under the stated conditions, not certain, and that an instance is a "what if", not a forecast of frequency.

## Honesty rules

- Every file says UNREVIEWED until the analyst's gate decision is recorded.
- Select only from what potential variability judged plausible. Never invent a condition.
- Unstudied is unknown, not stable. Say so wherever it limits a finding.
- Possible dampers that are not credited are labelled as such.
- Do not report a finding the script did not compute, or soften one it did.
- Pending model changes are named in every output.
- Never add a function, aspect or coupling, and never change an input file.
- Never copy personal data into any file.

## Common failure modes

| Failure | What to do instead |
|---|---|
| Asking the analyst questions during the run | Only the step 1 input questions and the end gate |
| Picking variations to produce an interesting story | Judge each coupling on its own conditions; default on time and precise |
| A variation with no condition behind it | Cite a condition, or mark confidence low and say why |
| Treating unstudied functions as stable | They are unknown; list them in the story |
| Counting a possible damper as damping | Record it as a `potential_damper` note; it is not credited |
| Calling the result accepted or reviewed | Only the analyst's gate decision changes the status |
| Reports not re-rendered after the gate | Re-run report and summary so the files show the decision |
| Mixing versions of the inputs | Ask once at step 1; never reconcile them |

## The script

Write this to `agg_tools.py` with Write at step 1. Standard library only.

```python
#!/usr/bin/env python3
"""FRAM aggregation tools, automatic version (Step 3: actual variability and aggregation).

  inventory  list the inputs, versions and status; exit 2 if a required input is missing
  prepare    write aggregation-<I>.json for every agreed instance (actual-variability slots)
  apply      copy Claude's selections (actual variability, notes, story) into one instance file
  run        propagate variability through one instance; find routes, dampers, unknown breaks
  check      completeness and consistency checks for one or more instance files
  report     write report-<I>.md for one instance
  integrate  compare all instances; write aggregation-integration.json
  summary    write aggregation-summary.md (needs aggregation-summary-notes.md from Claude)
  gate       record the analyst's single end-of-run decision on the files

Standard library only. The method rules (Hollnagel 2012, Tables 7.1-7.5, plus this
skill's stated departures) are in RULES below. The script applies rules; it never
chooses actual variability, which is Claude's selection, tagged as such.
"""
import argparse, glob, json, os, re, sys
from datetime import date

SKILL_VERSION = "0.1.0"
ASPECTS = ["input", "precondition", "resource", "control", "time"]
TIMING = ["too_early", "on_time", "too_late", "not_at_all"]
PRECISION = ["precise", "acceptable", "imprecise"]
RANK = {"down": 0, "none": 1, "unknown": 2, "up": 3}
SYM = {"down": "↓ damped", "none": "↔ no change", "unknown": "? unknown", "up": "↑ more variable"}
ARROW = {"down": "↓", "none": "↔", "unknown": "?", "up": "↑"}

# (aspect, guide word) -> (effect, short meaning). Hollnagel (2012) Tables 7.1-7.5, paraphrased.
RULES = {
    "input": {"too_early": ("up", "premature start; Input may be missed"),
              "on_time": ("down", "no effect; possible damping"),
              "too_late": ("up", "function delayed; short-cuts likely"),
              "not_at_all": ("up", "function not carried out or badly delayed"),
              "imprecise": ("up", "loss of time and accuracy; misunderstanding"),
              "acceptable": ("none", "no effect"),
              "precise": ("down", "possible damping")},
    "precondition": {"too_early": ("up", "false start; Precondition may be missed"),
                     "on_time": ("down", "possible damping"),
                     "too_late": ("up", "possible loss of time"),
                     "not_at_all": ("up", "improvisation; possible loss of time"),
                     "imprecise": ("up", "loss of time to disambiguate; misunderstanding"),
                     "acceptable": ("none", "no change"),
                     "precise": ("down", "possible damping")},
    "resource": {"too_early": ("none", "no effect (the book also allows possible damping)"),
                 "on_time": ("down", "possible damping"),
                 "too_late": ("up", "possible loss of time"),
                 "not_at_all": ("up", "substitution or improvisation"),
                 "imprecise": ("up", "inadequate or reduced functioning"),
                 "acceptable": ("none", "no effect"),
                 "precise": ("down", "possible damping")},
    "control": {"too_early": ("up", "Control may be missed"),
                "on_time": ("down", "no effect; possible damping"),
                "too_late": ("up", "default or improvised control used instead"),
                "not_at_all": ("up", "a substitute 'control' may be found"),
                "imprecise": ("up", "delays; trade-offs in precision"),
                "acceptable": ("none", "no effect"),
                "precise": ("down", "possible damping")},
    "time": {"too_early": ("up", "jump start; incorrect timing"),
             "on_time": ("down", "no effect; possible damping"),
             "too_late": ("up", "delay, scheduling conflicts, short-cuts, loss of synchronisation"),
             "not_at_all": ("up", "imprecise or incorrect start or stop"),
             "imprecise": ("up", "increased variability"),
             "acceptable": ("none", "no effect"),
             "precise": ("down", "possible damping")},
}
WAITING_EARLY_INPUT = ("down", "receiver was waiting: early Input gives extra time (Table 7.5 footnote)")

DEPARTURES = [
    {"id": "selection", "what": "The book gives no procedure for deciding which potential variability becomes actual. "
     "Here Claude selects, for each live coupling, one timing and one precision word from those judged plausible, "
     "using the instance's conditions, and records the basis. Selections are not reviewed until the end gate."},
    {"id": "combination", "what": "The book gives no rule for combining several incoming effects at one function. "
     "This skill uses 'worst incoming wins': any ↑ in gives ↑ out; otherwise any ? (unknown) input makes the function's result "
     "unknown; a function is damped (↓) only if no input is ↑ or ? and at least one is ↓. Only ↑ is passed on to the function's "
     "Outputs; each Output otherwise keeps the effect of its own selected variability."},
    {"id": "acceptable", "what": "An 'acceptable' Output is treated as no change (↔), following the Chapter 7 tables; "
     "Chapter 6 suggests it may increase variability."},
    {"id": "resource_early", "what": "A Resource that arrives too early is treated as no change; the book allows no effect or possible damping."},
    {"id": "early_input", "what": "A too-early Input counts as damping only when Claude records that the receiver was waiting for it (Table 7.5 footnote); otherwise ↑."},
    {"id": "unstudied", "what": "A function not studied in potential variability gives an unknown (?) Output and passes any ↑ it receives "
     "on undamped. A function with an unstudied input cannot count as damped. Unstudied is not stable."},
    {"id": "resonance", "what": "A resonance finding is two or more separate ↑ routes meeting at one function. "
     "Single ↑ chains of two or more couplings are reported separately as a lower grade."},
    {"id": "elaborate", "what": "The detailed guide words (wrong object, sequence, timing and duration, force and direction) have no coupling "
     "tables in the book. They are not propagated; plausible ones on live couplings are listed for review."},
    {"id": "unmet_precondition", "what": "A Precondition nothing produces in an instance counts as an omission (↑) unless the analyst "
     "noted at instantiation that it is intended."},
    {"id": "qualitative", "what": "No likelihoods or scores. 'Actual' means a significant likelihood under the conditions, not that it will happen."},
    {"id": "auto", "what": "Automatic version: Claude makes every judgement in one pass; the analyst reviews once at the end."},
]

# --------------------------------------------------------------------------- helpers

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(obj, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def norm(s):
    """Same state-name rule as fram-network-diagram and fram-instantiation."""
    s = re.sub(r"\s+", " ", str(s).strip().lower()).rstrip(".")
    out = []
    for w in s.split(" "):
        if len(w) > 3 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 2 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return " ".join(out)


def worst(states):
    states = [s for s in states if s]
    return max(states, key=lambda s: RANK[s]) if states else None


def items(fn, aspect):
    a = (fn.get("aspects") or {}).get(aspect) or {}
    return (a.get("items") or []) if a.get("state") == "described" else []


def fnames(desc, flist=None):
    names = {}
    if flist:
        for f in flist.get("functions", []):
            fid = f.get("id") or f.get("function")
            if fid:
                names[fid] = f.get("name") or f.get("label") or ""
    for f in desc.get("functions", []):
        names.setdefault(f["function"], f.get("name", ""))
    return names


def label(fid, names):
    n = names.get(fid, "")
    return f"{fid} {n}".strip()


# --------------------------------------------------------------------------- inventory

REQUIRED = [("R1", "instantiations.json", "fram-instantiation", "the agreed set of instances to loop over"),
            ("R2", "potential-variability.json", "fram-potential-variability", "which variations are plausible for each Output and receiver"),
            ("R3", "function-descriptions.json", "fram-function-description", "what each function does; reference for the version check")]
OPTIONAL = [("charter.md", "outcome of interest and purpose"), ("decision-log.md", "append this run's rows"),
            ("function-list.json", "approved names and list order"), ("evidence-register.json", "evidence ids in reasons")]


def cmd_inventory(a):
    folder = a.folder
    rows, missing, problems = [], [], []
    got = {}
    for rid, fname, by, why in REQUIRED:
        p = os.path.join(folder, fname)
        if os.path.exists(p):
            try:
                got[rid] = load(p)
                rows.append((rid, fname, "found", ""))
            except Exception as e:
                rows.append((rid, fname, "unreadable", str(e)))
                missing.append(rid)
        else:
            rows.append((rid, fname, "MISSING", f"from {by}; needed for {why}"))
            missing.append(rid)
    if "R1" in got:
        i = got["R1"]
        rows[0] = ("R1", "instantiations.json", f"found, {i.get('inst_version','?')}, status {i.get('status','?')}", "")
        if i.get("status") != "agreed":
            problems.append("instantiations.json is not marked agreed")
    if "R2" in got:
        p = got["R2"]
        rows[1] = ("R2", "potential-variability.json", f"found, {p.get('pv_version','?')}, status {p.get('status','?')}", "")
        if p.get("status") != "agreed":
            problems.append("potential-variability.json is not marked agreed")
    if "R3" in got:
        rows[2] = ("R3", "function-descriptions.json", f"found, {got['R3'].get('description_version','?')}", "")
    if len(got) == 3:
        d = got["R3"].get("description_version")
        i_d = got["R1"].get("inputs", {}).get("function-descriptions.json")
        p_d = got["R2"].get("inputs", {}).get("function-descriptions.json")
        if i_d != d:
            problems.append(f"instantiations.json was built on descriptions {i_d}, but the descriptions file is {d}")
        if p_d != d:
            problems.append(f"potential-variability.json was built on descriptions {p_d}, but the descriptions file is {d}")
        i_pv = got["R1"].get("inputs", {}).get("potential-variability.json")
        if i_pv != got["R2"].get("pv_version"):
            problems.append(f"instantiations.json was built on potential variability {i_pv}, but the file is {got['R2'].get('pv_version')}")
    print("| | File | Status | Note |\n|---|---|---|---|")
    for r in rows:
        print(f"| {r[0]} | `{r[1]}` | {r[2]} | {r[3]} |")
    for fname, why in OPTIONAL:
        st = "found" if os.path.exists(os.path.join(folder, fname)) else "not supplied"
        print(f"| opt | `{fname}` | {st} | {why} |")
    if "R1" in got:
        inst = got["R1"]
        agreed = [x["id"] for x in inst.get("instances", []) if x.get("analyst_confirmed")]
        print(f"\nInstances confirmed: {', '.join(agreed) or 'none'}")
        pend = inst.get("pending_proposals") or []
        if pend:
            print(f"Pending model changes (named in every report): {', '.join(pend)}"
                  f"; decision at instantiation: {inst.get('pending_decision', {}).get('decision', 'not recorded')}")
        unk = [u for u in inst.get("unstudied_dispositions", []) if u.get("decision") != "accept_unknown"]
        if unk:
            problems.append("unstudied functions not accepted as unknown at instantiation: "
                            + ", ".join(f"{u['function']} ({u.get('decision')})" for u in unk))
    if problems:
        print("\nTo ask about before starting:")
        for p in problems:
            print(f"- {p}")
    if missing:
        print(f"\nREQUIRED INPUT MISSING: {', '.join(missing)}. Do not start.")
        sys.exit(2)
    sys.exit(1 if problems else 0)


# --------------------------------------------------------------------------- prepare

def pv_index(pv):
    """(from, norm(output), to, aspect) -> receiver record; plus the studied set."""
    idx = {}
    studied = set()
    for f in pv.get("functions", []):
        if f.get("status") == "confirmed":
            studied.add(f["function"])
        for o in f.get("outputs", []):
            for r in o.get("receivers", []):
                idx[(f["function"], norm(o.get("output", "")), r.get("to"), r.get("aspect"))] = r
    return idx, studied


def plausible_words(rec):
    simple = (rec or {}).get("simple", {})
    t = [w for w in TIMING if simple.get(w, {}).get("plausible")]
    p = [w for w in PRECISION if simple.get(w, {}).get("plausible")]
    elab = []
    for grp, words in ((rec or {}).get("elaborate") or {}).items():
        for w, v in (words or {}).items():
            if (v or {}).get("plausible"):
                elab.append({"group": grp, "word": w, "meaning": v.get("meaning", "")})
    return t, p, elab


def cmd_prepare(a):
    inst = load(a.instantiations)
    pv = load(a.pv)
    desc = load(a.descriptions)
    idx, studied_pv = pv_index(pv)
    studied = set(inst.get("studied_functions") or studied_pv)
    cps = {c["id"]: c for c in inst.get("couplings", [])}
    cands = {c["id"]: c for c in inst.get("candidates", [])}
    disp = {u["function"]: u for u in inst.get("unstudied_dispositions", [])}
    written = []
    for i in inst.get("instances", []):
        if not i.get("analyst_confirmed") and not a.include_unconfirmed:
            print(f"skip {i['id']}: not confirmed at instantiation")
            continue
        cand = cands.get(i.get("from_candidate"), {})
        actual = []
        for cid in i.get("active_couplings", []):
            c = cps.get(cid)
            if not c:
                print(f"warning: {i['id']} lists coupling {cid} that is not in the couplings table")
                continue
            rec = idx.get((c["from"], norm(c["output"]), c["to"], c["aspect"]))
            is_studied = c["from"] in studied
            t, p, elab = plausible_words(rec)
            entry = {"coupling": cid, "from": c["from"], "output": c["output"], "to": c["to"], "aspect": c["aspect"],
                     "studied": is_studied, "plausible": {"timing": t, "precision": p},
                     "elaborate_plausible": elab,
                     "timing": "unknown" if not is_studied else None,
                     "precision": "unknown" if not is_studied else None,
                     "receiver_waiting": False, "basis": "", "conditions_used": [], "sources": [],
                     "confidence": "", "provenance": "rule" if not is_studied else "claude"}
            if is_studied and rec is None:
                entry["note"] = "Studied function, but no potential-variability judgement for this receiver: treated as unknown."
                entry["timing"] = entry["precision"] = "unknown"
                entry["provenance"] = "rule"
            actual.append(entry)
        unmet = []
        for u in i.get("unmet_preconditions", []):
            unmet.append({**u, "counted": not bool((u.get("analyst_note") or "").strip())})
        rec = {
            "agg_version": "a0.1", "skill": "fram-aggregation-auto", "skill_version": SKILL_VERSION,
            "status": "unreviewed", "instance": i["id"], "name": i.get("name", cand.get("name", "")),
            "description": cand.get("description", ""), "role": cand.get("role", ""),
            "conditions": cand.get("conditions", []), "loops": i.get("loops", {}),
            "order": i.get("order", {}), "unordered": i.get("unordered", []), "extra_passes": i.get("extra_passes", []),
            "running_functions": i.get("running_functions", []),
            "unstudied_on_path": i.get("unstudied_on_path", []),
            "unstudied_dispositions": {f: disp[f].get("decision") for f in i.get("unstudied_on_path", []) if f in disp},
            "inputs": {"instantiations.json": inst.get("inst_version"), "potential-variability.json": pv.get("pv_version"),
                       "function-descriptions.json": desc.get("description_version")},
            "pending_proposals": inst.get("pending_proposals", []),
            "outcome_functions": a.outcome or [], "outcome_basis": a.outcome_basis or "",
            "departures": DEPARTURES, "actual": actual, "unmet_preconditions": unmet,
            "claude_notes": [], "story": "", "results": None,
            "gate": {"decision": "undecided", "by": "", "date": "", "reason": ""}}
        out = os.path.join(a.out_dir, f"aggregation-{i['id']}.json")
        save(rec, out)
        todo = sum(1 for x in actual if x["timing"] is None)
        written.append(out)
        print(f"wrote {out}: {len(actual)} live couplings, {todo} need a selection, "
              f"{len(actual) - todo} unknown (unstudied or no judgement), {len(unmet)} unmet Preconditions")
    if not written:
        print("No confirmed instances: nothing written.")
        sys.exit(2)


# --------------------------------------------------------------------------- apply

def cmd_apply(a):
    rec = load(a.record)
    sel = load(a.selections)
    by = {x["coupling"]: x for x in rec["actual"]}
    n = 0
    for cid, s in (sel.get("actual") or {}).items():
        if cid not in by:
            print(f"error: {cid} is not a live coupling in {rec['instance']}")
            continue
        e = by[cid]
        if not e["studied"] and any(k in s for k in ("timing", "precision")):
            print(f"error: {cid} comes from an unstudied function; its selection stays unknown")
            continue
        for k in ("timing", "precision", "receiver_waiting", "basis", "conditions_used", "sources", "confidence"):
            if k in s:
                e[k] = s[k]
        e["provenance"] = "claude"
        n += 1
    for k in ("story", "claude_notes", "outcome_functions", "outcome_basis"):
        if k in sel:
            rec[k] = sel[k]
    rec["results"] = None
    save(rec, a.record)
    print(f"applied {n} selections to {a.record}; run it again before reporting")


# --------------------------------------------------------------------------- run

def lookup(e):
    """Effect of a coupling's own (actual) variability on its receiver."""
    if e["timing"] == "unknown" or e["precision"] == "unknown" or e["timing"] is None or e["precision"] is None:
        return "unknown", "not studied: unknown", "unknown"
    asp = e["aspect"]
    if asp not in RULES:
        return "unknown", f"aspect '{asp}' has no table", "unknown"
    if e["timing"] == "too_early" and asp == "input" and e.get("receiver_waiting"):
        t_eff, t_txt = WAITING_EARLY_INPUT
    else:
        t_eff, t_txt = RULES[asp][e["timing"]]
    p_eff, p_txt = RULES[asp][e["precision"]]
    eff = worst([t_eff, p_eff])
    prov = "claude" if (e["timing"] == "too_early" and asp == "input" and e.get("receiver_waiting")) else "rule"
    return eff, f"timing {e['timing'].replace('_', ' ')}: {t_txt}; precision {e['precision']}: {p_txt}", prov


def cmd_run(a):
    rec = load(a.record)
    act = rec["actual"]
    missing = [e["coupling"] for e in act if e["timing"] is None or e["precision"] is None]
    if missing:
        print(f"cannot run: {len(missing)} live couplings have no selection, e.g. {missing[0]}")
        sys.exit(2)
    running = set(rec["running_functions"])
    # virtual couplings for unmet Preconditions that count
    virt = []
    for u in rec["unmet_preconditions"]:
        if u.get("counted"):
            virt.append({"coupling": f"(unmet)>{u['function']}:precondition:{norm(u['precondition'])}",
                         "from": u.get("producer") or "(not produced)", "to": u["function"], "aspect": "precondition",
                         "output": u["precondition"], "virtual": True})
    links = []
    for e in act:
        eff, txt, prov = lookup(e)
        links.append({"coupling": e["coupling"], "from": e["from"], "to": e["to"], "aspect": e["aspect"],
                      "output": e["output"], "own": eff, "own_text": txt, "own_provenance": prov,
                      "studied_from": e["studied"]})
    for v in virt:
        links.append({**v, "own": "up", "own_text": "Precondition not produced in this instance: omission (Table 7.1)",
                      "own_provenance": "rule", "studied_from": True})
    incoming = {f: [l for l in links if l["to"] == f] for f in running}
    fstate = {f: None for f in running}
    for l in links:
        l["status"] = l["own"]
        l["inherited"] = None
    # Fixpoint. Only ↑ is passed on from a function to its outgoing links (worst incoming wins).
    # An unknown input makes the function's own result unknown (it cannot count as damped), but
    # '?' is not passed on as a status: the outgoing link keeps its own selected effect, so one
    # unstudied supplier does not turn the whole instance into '?'. Statuses only rise; it terminates.
    for _ in range(len(links) + len(running) + 5):
        changed = False
        for f in running:
            ins = [l["status"] for l in incoming[f]]
            if not ins:
                new = "none"
            elif any(s == "up" for s in ins):
                new = "up"
            elif any(s == "unknown" for s in ins):
                new = "unknown"
            elif any(s == "down" for s in ins):
                new = "down"
            else:
                new = "none"
            if new != fstate[f]:
                fstate[f] = new
                changed = True
        for l in links:
            inherited = "up" if fstate.get(l["from"]) == "up" else None
            new = worst([l["own"], inherited])
            if new != l["status"] or inherited != l["inherited"]:
                l["status"], l["inherited"] = new, inherited
                changed = True
        if not changed:
            break
    unknown_inputs = {f: sorted({l["from"] for l in incoming[f] if l["own"] == "unknown"}) for f in running}
    # origins of ↑: a seed is a link whose own effect is ↑
    origins = {id(l): set() for l in links}
    for _ in range(len(links) + 5):
        changed = False
        for l in links:
            if l["status"] != "up":
                continue
            o = set()
            if l["own"] == "up":
                o.add(l["coupling"])
            for u in links:
                if u["to"] == l["from"] and u["status"] == "up":
                    o |= origins[id(u)]
            if o != origins[id(l)]:
                origins[id(l)] = o
                changed = True
        if not changed:
            break
    for l in links:
        l["origins"] = sorted(origins[id(l)])
    by_id = {l["coupling"]: l for l in links}

    def path_to(seed, end_link, avoid=None):
        """One path of ↑ links from seed to end_link (inclusive), breadth-first backwards.
        With avoid=f, the path may not pass through function f (returns None if it must)."""
        from collections import deque
        if avoid and end_link["from"] == avoid:
            return None
        q = deque([[end_link]])
        seen = {end_link["coupling"]}
        while q:
            p = q.popleft()
            head = p[0]
            if head["coupling"] == seed:
                return [x["coupling"] for x in p]
            for u in links:
                if (u["to"] == head["from"] and u["status"] == "up" and seed in u["origins"]
                        and u["coupling"] not in seen and not (avoid and u["from"] == avoid)):
                    seen.add(u["coupling"])
                    q.append([u] + p)
        return None if avoid else [end_link["coupling"]]

    def downstream(f):
        seen, stack = set(), [f]
        while stack:
            x = stack.pop()
            for l in links:
                if l["from"] == x and l["status"] == "up" and l["to"] not in seen:
                    seen.add(l["to"])
                    stack.append(l["to"])
        return sorted(seen)

    outcome = set(rec.get("outcome_functions") or [])
    converging, loop_amp = [], []
    for f in sorted(running):
        ups = [l for l in incoming[f] if l["status"] == "up"]
        routes, self_routes = [], []
        for l in ups:
            for s in l["origins"]:
                p = path_to(s, l, avoid=f)
                if p is None:          # the variability went round a loop through f itself
                    self_routes.append({"seed": s, "via": l["coupling"], "path": path_to(s, l)})
                else:
                    routes.append({"seed": s, "via": l["coupling"], "path": p})
        if self_routes:
            loop_amp.append({"function": f, "routes": self_routes})
        srcs = {r["via"].split(">")[0] for r in routes}
        sets = {frozenset(r["seed"] for r in routes if r["via"] == v) for v in {r["via"] for r in routes}}
        if len(srcs) >= 2 and len(sets) >= 2:
            ups = [l for l in ups if any(r["via"] == l["coupling"] for r in routes)]
            reach = downstream(f)
            converging.append({"function": f, "incoming": [l["coupling"] for l in ups],
                               "routes": routes, "seeds": sorted({r["seed"] for r in routes}),
                               "downstream_up": reach,
                               "reaches_outcome": bool(outcome and (outcome & (set(reach) | {f})))})
    conv_f = {c["function"] for c in converging}
    for c in converging:
        mids = set()
        for rt in c["routes"]:
            for cid in rt["path"][:-1]:
                mids.add(by_id[cid]["to"])
        c["builds_on"] = sorted((mids & conv_f) - {c["function"]})
    converging.sort(key=lambda c: (bool(c["builds_on"]), not c["reaches_outcome"], -len(c["seeds"]), c["function"]))
    in_conv = {s for c in converging for s in c["seeds"]}
    chains = []
    for l in links:
        if l["own"] != "up":
            continue
        best = [l["coupling"]]
        for e in links:
            if e["status"] == "up" and l["coupling"] in e["origins"]:
                p = path_to(l["coupling"], e)
                if len(p) > len(best):
                    best = p
        if len(best) >= 2 and l["coupling"] not in in_conv:
            end = by_id[best[-1]]["to"]
            chains.append({"seed": l["coupling"], "path": best, "length": len(best),
                           "reaches_outcome": bool(outcome and (outcome & ({end} | set(downstream(end)))))})
    chains.sort(key=lambda c: (not c["reaches_outcome"], -c["length"]))
    damping_links = [l["coupling"] for l in links if l["status"] == "down"]
    damped_functions = sorted(f for f in running if fstate[f] == "down")
    receiving_up = sorted(f for f in running if fstate[f] == "up")
    unknown_breaks = []
    for f in sorted(rec.get("unstudied_on_path", [])):
        outs = [l["coupling"] for l in links if l["from"] == f]
        ins_up = [l["coupling"] for l in incoming.get(f, []) if l["status"] == "up"]
        unknown_breaks.append({"function": f, "passes_up_undamped": bool(ins_up), "incoming_up": ins_up,
                               "outgoing": outs, "disposition": rec.get("unstudied_dispositions", {}).get(f, "")})
    cross = []
    for f in sorted(running):
        sel = {e["coupling"]: e for e in act}
        tl = [l for l in incoming[f] if l["aspect"] == "time" and l["status"] == "up"
              and (sel.get(l["coupling"], {}).get("timing") in ("too_late", "not_at_all") or l.get("inherited") == "up")]
        if tl:
            for l in incoming[f]:
                if l["aspect"] in ("precondition", "control"):
                    cross.append({"function": f, "time_link": tl[0]["coupling"], "affected": l["coupling"],
                                  "note": ("too little time: Precondition may be assumed true and skipped" if l["aspect"] == "precondition"
                                           else "too little time: Control may not be followed in detail")})
    check_first = []
    for e in act:
        if e.get("confidence") == "low":
            check_first.append({"what": "low-confidence selection", "ref": e["coupling"],
                                "detail": f"{e['timing']} / {e['precision']}: {e['basis']}"})
        if e.get("receiver_waiting") and e["timing"] == "too_early":
            check_first.append({"what": "early Input counted as damping (receiver waiting)", "ref": e["coupling"], "detail": e["basis"]})
        for el in e.get("elaborate_plausible", []):
            check_first.append({"what": f"detailed guide word not propagated: {el['group']} / {el['word']}",
                                "ref": e["coupling"], "detail": el.get("meaning", "")})
    for u in rec["unmet_preconditions"]:
        check_first.append({"what": "Precondition not produced" + (" (counted as omission)" if u.get("counted") else " (intended, not counted)"),
                            "ref": u["function"], "detail": f"{u['precondition']}; {u.get('analyst_note','')}".strip("; ")})
    for b in unknown_breaks:
        if b["passes_up_undamped"]:
            check_first.append({"what": "↑ passes through an unstudied function", "ref": b["function"],
                                "detail": ", ".join(b["incoming_up"])})
    for n in rec.get("claude_notes", []):
        check_first.append({"what": f"Claude note ({n.get('kind','observation')})", "ref": n.get("ref", ""), "detail": n.get("text", "")})
    for la in loop_amp:
        check_first.append({"what": "variability returns to the same function round a loop", "ref": la["function"],
                            "detail": ", ".join(sorted({r["seed"] for r in la["routes"]}))})
    for c in cross:
        check_first.append({"what": "cross-aspect effect", "ref": c["function"], "detail": f"{c['note']} ({c['affected']})"})
    rec["results"] = {
        "computed": date.today().isoformat(),
        "links": [{k: l[k] for k in ("coupling", "from", "to", "aspect", "output", "own", "own_text", "own_provenance",
                                     "inherited", "status", "origins")} | ({"virtual": True} if l.get("virtual") else {})
                  for l in links],
        "functions": {f: {"status": fstate[f], "incoming": [l["coupling"] for l in incoming[f]],
                          "unknown_inputs_from": unknown_inputs[f]} for f in sorted(running)},
        "seeds": [l["coupling"] for l in links if l["own"] == "up"],
        "converging": converging, "chains": chains, "loop_amplification": loop_amp,
        "damping_links": damping_links, "damped_functions": damped_functions, "receiving_up": receiving_up,
        "unknown_breaks": unknown_breaks, "cross_aspect": cross, "check_first": check_first,
        "selection_fingerprint": fingerprint(rec)}
    save(rec, a.record)
    r = rec["results"]
    print(f"{rec['instance']}: {len(r['seeds'])} starting ↑, {len(converging)} converging (resonance) findings, "
          f"{len(chains)} amplifying chains, {len(damping_links)} damping links, "
          f"{sum(1 for b in unknown_breaks if b['passes_up_undamped'])} unstudied functions passing ↑, "
          f"{len(check_first)} items to check first")


def fingerprint(rec):
    return [[e["coupling"], e["timing"], e["precision"], bool(e.get("receiver_waiting"))] for e in rec["actual"]] + \
           [[u["function"], u.get("counted")] for u in rec["unmet_preconditions"]]


# --------------------------------------------------------------------------- check

def check_one(rec, pv=None):
    E, W = [], []
    P = f"{rec.get('instance')}: "
    for e in rec["actual"]:
        cid = e["coupling"]
        if e["timing"] is None or e["precision"] is None:
            E.append(P + f"{cid} has no selection")
            continue
        if not e["studied"]:
            if e["timing"] != "unknown" or e["precision"] != "unknown":
                E.append(P + f"{cid} comes from an unstudied function but has a selection")
            continue
        if e["timing"] == "unknown":
            continue
        if e["timing"] not in TIMING or e["precision"] not in PRECISION:
            E.append(P + f"{cid}: '{e['timing']}' / '{e['precision']}' is not a simple guide word")
            continue
        pl = e["plausible"]
        if e["timing"] not in pl["timing"] and e["timing"] != "on_time":
            E.append(P + f"{cid}: timing '{e['timing']}' was not judged plausible in potential variability")
        if e["precision"] not in pl["precision"] and e["precision"] != "precise":
            E.append(P + f"{cid}: precision '{e['precision']}' was not judged plausible in potential variability")
        if (e["timing"] != "on_time" or e["precision"] != "precise"):
            if not (e.get("basis") or "").strip():
                E.append(P + f"{cid}: a variation was selected without a basis")
            if not e.get("conditions_used") and e.get("confidence") != "low":
                W.append(P + f"{cid}: variation not tied to a listed condition; mark confidence low or cite the condition")
        for c in e.get("conditions_used", []):
            if not (isinstance(c, int) and 0 <= c < len(rec.get("conditions", []))):
                E.append(P + f"{cid}: conditions_used {c} is not an index into the instance's conditions")
        if e.get("receiver_waiting") and e["timing"] != "too_early":
            W.append(P + f"{cid}: receiver_waiting only matters for a too-early Input")
        if e.get("confidence") not in ("high", "medium", "low"):
            W.append(P + f"{cid}: confidence not recorded (high, medium or low)")
    if not (rec.get("story") or "").strip():
        E.append(P + "no story written (the plain-language walk-through)")
    for n in rec.get("claude_notes", []):
        if n.get("kind") == "potential_damper" and not n.get("ref"):
            E.append(P + "a potential-damper note has no function reference")
    if rec.get("results") is None:
        E.append(P + "not run since the last change")
    elif rec["results"].get("selection_fingerprint") != fingerprint(rec):
        E.append(P + "selections changed after the last run; run again")
    if rec.get("status") == "accepted" and E:
        E.append(P + "marked accepted while errors remain")
    return E, W


def cmd_check(a):
    allE, allW = [], []
    for p in a.records:
        E, W = check_one(load(p))
        allE += E
        allW += W
    for e in allE:
        print("ERROR  " + e)
    for w in allW:
        print("warn   " + w)
    print(f"{len(allE)} errors, {len(allW)} warnings: " + ("ready to report" if not allE else "not ready"))
    sys.exit(1 if allE else 0)


# --------------------------------------------------------------------------- report

def short(cid, names):
    m = re.match(r"(.+?)>(.+?):(\w+):(.*)", cid)
    if not m:
        return cid
    return f"{m.group(1)} → {m.group(2)} ({m.group(3)}: {m.group(4)})"


def route_text(path, names):
    if not path:
        return ""
    fs = []
    for cid in path:
        m = re.match(r"(.+?)>(.+?):", cid)
        if m:
            if not fs:
                fs.append(m.group(1))
            fs.append(m.group(2))
    return " → ".join(label(f, names) for f in fs)


def cmd_report(a):
    rec = load(a.record)
    desc = load(a.descriptions) if a.descriptions else {"functions": []}
    names = fnames(desc)
    E, _ = check_one(rec)
    if E:
        print("not ready:\n" + "\n".join(E))
        sys.exit(1)
    r = rec["results"]
    L = [f"# Aggregation report: {rec['instance']} {rec['name']}", "",
         f"**Status: {rec['status'].upper()}.** Every judgement below was made by Claude in one automatic pass "
         f"(skill fram-aggregation-auto {rec['skill_version']}). The analyst has "
         + ("not yet reviewed it." if rec["status"] == "unreviewed" else f"recorded: {rec['gate']['decision']} ({rec['gate']['by']}, {rec['gate']['date']})."),
         "", f"Inputs: instantiations {rec['inputs']['instantiations.json']}, potential variability "
         f"{rec['inputs']['potential-variability.json']}, descriptions {rec['inputs']['function-descriptions.json']}.", ""]
    if rec.get("pending_proposals"):
        L += [f"**Pending model changes, not applied in this run:** {', '.join(rec['pending_proposals'])}.", ""]
    L += ["## The instance", "", rec.get("description", ""), "", "Conditions:"]
    L += [f"{n + 1}. {c}" for n, c in enumerate(rec.get("conditions", []))]
    if rec.get("outcome_functions"):
        L += ["", f"Outcome of interest: {', '.join(label(f, names) for f in rec['outcome_functions'])}"
              + (f" ({rec['outcome_basis']})" if rec.get("outcome_basis") else "") + "."]
    L += ["", "## What happens (walk-through)", "", rec["story"], "", "## Starting variability", "",
          "Variations Claude judged actual under these conditions (selected from those judged plausible in potential variability).", "",
          "| Coupling | Timing | Precision | Effect on receiver | Basis | Confidence |", "|---|---|---|---|---|---|"]
    links = {l["coupling"]: l for l in r["links"]}
    for e in rec["actual"]:
        if e["studied"] and (e["timing"] != "on_time" or e["precision"] != "precise"):
            l = links[e["coupling"]]
            conds = ", ".join(f"C{c + 1}" for c in e.get("conditions_used", []))
            L.append(f"| {short(e['coupling'], names)} | {e['timing'].replace('_', ' ')} | {e['precision']} | "
                     f"{ARROW[l['own']]} {l['own_text']} | {e['basis']}{' (' + conds + ')' if conds else ''} | {e.get('confidence','')} |")
    L += ["", "All other studied couplings were judged on time and precise. Couplings from unstudied functions are unknown (?).", "",
          "## Resonance findings (converging routes)", ""]
    if not r["converging"]:
        L += ["None: no function receives two or more separate ↑ routes in this instance.", ""]
    for n, c in enumerate(r["converging"], 1):
        L += [f"### R{n}. Routes meet at {label(c['function'], names)}" + (" (reaches the outcome of interest)" if c["reaches_outcome"] else ""), ""]
        if c.get("builds_on"):
            L += [f"Builds on the convergence at {', '.join(label(f, names) for f in c['builds_on'])}: one of the routes arriving here already carries it.", ""]
        for rt in c["routes"]:
            L.append(f"- from {short(rt['seed'], names)}: {route_text(rt['path'], names)}")
        if c["downstream_up"]:
            L.append(f"- then carried on to: {', '.join(label(f, names) for f in c['downstream_up'])}")
        L.append("")
    L += ["## Amplifying chains (not converging, lower grade)", ""]
    if not r["chains"]:
        L += ["None.", ""]
    for c in r["chains"]:
        L.append(f"- {route_text(c['path'], names)} ({c['length']} links" + (", reaches the outcome" if c["reaches_outcome"] else "") + ")")
    if r.get("loop_amplification"):
        L += ["", "## Loop amplification", "", "Variability that comes back to the function it started from, round a loop "
              "(reported here, not as a resonance finding):", ""]
        for la in r["loop_amplification"]:
            for rt in la["routes"]:
                L.append(f"- {label(la['function'], names)}: from {short(rt['seed'], names)}: {route_text(rt['path'], names)}")
    L += ["", "## Dampers", "", "Damping links (on time and precise, so the receiver may vary less):", ""]
    L += [f"- {short(d, names)}" for d in r["damping_links"]] or ["- none"]
    L += ["", "Functions damped overall (no ↑ or ? arriving, at least one ↓): "
          + (", ".join(label(f, names) for f in r["damped_functions"]) or "none") + ".", ""]
    pd = [n for n in rec.get("claude_notes", []) if n.get("kind") == "potential_damper"]
    L += ["Possible dampers Claude noticed but **did not credit** (the combination rule does not let a function absorb an ↑; "
          "these are leads for Step 4):", ""]
    L += [f"- {label(n['ref'], names)}: {n['text']}" for n in pd] or ["- none noted"]
    L += ["", "## Unknown breaks (unstudied functions on the path)", ""]
    if not r["unknown_breaks"]:
        L += ["None.", ""]
    for b in r["unknown_breaks"]:
        L.append(f"- {label(b['function'], names)}: " + ("**↑ passes through undamped**" if b["passes_up_undamped"] else "Output unknown")
                 + (f" (disposition at instantiation: {b['disposition']})" if b["disposition"] else ""))
    if r["cross_aspect"]:
        L += ["", "## Cross-aspect effects", ""]
        L += [f"- {label(c['function'], names)}: {c['note']}" for c in r["cross_aspect"]]
    L += ["", "## Function by function, in time order", "", "| Step | Function | Result | ↑ arriving from |", "|---|---|---|---|"]
    order = rec.get("order") or {}
    seen = set()
    for step in sorted(order, key=lambda s: int(s)):
        for f in order[step]:
            seen.add(f)
            fr = r["functions"].get(f, {})
            ups = [links[c]["from"] for c in fr.get("incoming", []) if links[c]["status"] == "up"]
            unk = fr.get("unknown_inputs_from") or []
            res = SYM.get(fr.get("status"), "") + (f" (inputs from unstudied {', '.join(unk)})" if unk and fr.get("status") == "unknown" else "")
            L.append(f"| {step} | {label(f, names)} | {res} | {', '.join(sorted(set(ups)))} |")
    for f in sorted(set(r["functions"]) - seen):
        fr = r["functions"][f]
        L.append(f"| loop | {label(f, names)} | {SYM.get(fr.get('status'), '')} | |")
    L += ["", "## Check these first", "", "| What | Where | Detail |", "|---|---|---|"]
    L += [f"| {c['what']} | {c['ref']} | {c['detail']} |" for c in r["check_first"]] or ["| none | | |"]
    L += ["", "## Departures from the book", ""]
    L += [f"- **{d['id']}**: {d['what']}" for d in rec["departures"]]
    L += ["", "*Method: Hollnagel (2012), FRAM, Chapter 7 (Tables 7.1 to 7.5). 'Actual' means likely under the stated conditions, not certain.*"]
    out = os.path.join(a.out_dir, f"report-{rec['instance']}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {out}")


# --------------------------------------------------------------------------- integrate

def cmd_integrate(a):
    recs = [load(p) for p in a.records]
    for rec in recs:
        E, _ = check_one(rec)
        if E:
            print("not ready:\n" + "\n".join(E))
            sys.exit(1)
    ids = [r["instance"] for r in recs]
    conv = {}
    for rec in recs:
        for c in rec["results"]["converging"]:
            ups = sorted({re.match(r"(.+?)>", x).group(1) for x in c["incoming"]})
            k = f"{c['function']}<" + "+".join(ups)
            conv.setdefault(k, {"function": c["function"], "from": ups, "instances": [], "reaches_outcome_in": []})
            conv[k]["instances"].append(rec["instance"])
            if c["reaches_outcome"]:
                conv[k]["reaches_outcome_in"].append(rec["instance"])
    seeds = {}
    for rec in recs:
        sel = {e["coupling"]: e for e in rec["actual"]}
        for s in rec["results"]["seeds"]:
            e = sel.get(s, {})
            seeds.setdefault(s, []).append({"instance": rec["instance"], "timing": e.get("timing", "(unmet)"),
                                            "precision": e.get("precision", "(unmet)")})
    active = {}
    for rec in recs:
        for l in rec["results"]["links"]:
            active.setdefault(l["coupling"], {})[rec["instance"]] = l["status"]
    damp_all = sorted(c for c, d in active.items() if len(d) == len(recs) and all(s == "down" for s in d.values()))
    damp_some = sorted(c for c, d in active.items() if any(s == "down" for s in d.values()) and c not in damp_all)
    hubs = {}
    for rec in recs:
        for f, v in rec["results"]["functions"].items():
            n = len({o for l in rec["results"]["links"] if l["to"] == f for o in l["origins"]})
            if n:
                hubs.setdefault(f, {})[rec["instance"]] = n
    hub_list = sorted(({"function": f, "seeds_through": d, "total": sum(d.values())} for f, d in hubs.items()),
                      key=lambda h: -h["total"])
    unk = {}
    for rec in recs:
        for b in rec["results"]["unknown_breaks"]:
            if b["passes_up_undamped"]:
                unk.setdefault(b["function"], []).append(rec["instance"])
    consistency = []
    sel = {}
    for rec in recs:
        for e in rec["actual"]:
            if e["studied"]:
                sel.setdefault(e["coupling"], []).append({"instance": rec["instance"], "timing": e["timing"],
                                                          "precision": e["precision"], "basis": e.get("basis", ""),
                                                          "conditions": [rec["conditions"][i] for i in e.get("conditions_used", [])
                                                                         if isinstance(i, int) and i < len(rec["conditions"])]})
    for cid, lst in sel.items():
        if len({(x["timing"], x["precision"]) for x in lst}) > 1:
            explained = all(x["conditions"] for x in lst if (x["timing"], x["precision"]) != ("on_time", "precise"))
            consistency.append({"coupling": cid, "selections": lst, "explained_by_conditions": explained})
    base = [r for r in recs if r.get("role") == "baseline"]
    vs_base = []
    if base:
        b = base[0]
        bconv = {c["function"] for c in b["results"]["converging"]}
        bseeds = set(b["results"]["seeds"])
        for rec in recs:
            if rec is b:
                continue
            vs_base.append({"instance": rec["instance"], "new_seeds": sorted(set(rec["results"]["seeds"]) - bseeds),
                            "new_convergence_at": sorted({c["function"] for c in rec["results"]["converging"]} - bconv),
                            "conditions": rec.get("conditions", [])})
    out = {"skill": "fram-aggregation-auto", "skill_version": SKILL_VERSION, "status": "unreviewed",
           "instances": ids, "baseline": base[0]["instance"] if base else None,
           "inputs": recs[0]["inputs"], "pending_proposals": recs[0].get("pending_proposals", []),
           "converging": sorted(conv.values(), key=lambda c: (-len(c["instances"]), c["function"])),
           "seeds": seeds, "dampers_all": damp_all, "dampers_some": damp_some, "hubs": hub_list,
           "unknown_passing_up": unk, "consistency": consistency, "versus_baseline": vs_base,
           "gate": {"decision": "undecided", "by": "", "date": "", "reason": ""}}
    save(out, os.path.join(a.out_dir, "aggregation-integration.json"))
    print(f"wrote aggregation-integration.json: {len(conv)} distinct convergences "
          f"({sum(1 for c in conv.values() if len(c['instances']) > 1)} in more than one instance), "
          f"{len(damp_all)} dampers in every instance, {len(consistency)} couplings selected differently across instances "
          f"({sum(1 for c in consistency if not c['explained_by_conditions'])} not explained by a condition)")


def cmd_summary(a):
    integ = load(a.integration)
    desc = load(a.descriptions) if a.descriptions else {"functions": []}
    names = fnames(desc)
    notes_p = os.path.join(os.path.dirname(a.integration) or ".", "aggregation-summary-notes.md")
    if not os.path.exists(notes_p) or not open(notes_p, encoding="utf-8").read().strip():
        print("not ready: write aggregation-summary-notes.md (Claude's plain-language overview) first")
        sys.exit(1)
    notes = open(notes_p, encoding="utf-8").read().strip()
    n = len(integ["instances"])
    L = [f"# Aggregation summary across {n} instances", "",
         f"**Status: {integ['status'].upper()}.** Produced automatically by fram-aggregation-auto {integ['skill_version']}; "
         "every judgement was made by Claude and " + ("has not yet been reviewed by the analyst." if integ["status"] == "unreviewed"
                                                       else f"the analyst recorded: {integ['gate']['decision']} ({integ['gate']['by']}, {integ['gate']['date']}): {integ['gate']['reason']}"),
         "", f"Instances: {', '.join(integ['instances'])}" + (f"; baseline {integ['baseline']}." if integ["baseline"] else "."), ""]
    if integ.get("pending_proposals"):
        L += [f"**Pending model changes, not applied:** {', '.join(integ['pending_proposals'])}.", ""]
    L += [notes, "", "## Resonance findings across instances", "",
          "| Routes meet at | Arriving from | Instances | Reaches outcome in |", "|---|---|---|---|"]
    L += [f"| {label(c['function'], names)} | {', '.join(c['from'])} | {', '.join(c['instances'])} | {', '.join(c['reaches_outcome_in']) or '-'} |"
          for c in integ["converging"]] or ["| none | | | |"]
    L += ["", "Findings present in more than one instance hold across conditions and are the strongest.", ""]
    if integ["versus_baseline"]:
        L += ["## What each instance adds to the baseline", ""]
        for v in integ["versus_baseline"]:
            L.append(f"- **{v['instance']}**: new starting variations: {', '.join(short(s, names) for s in v['new_seeds']) or 'none'}; "
                     f"new convergence at: {', '.join(label(f, names) for f in v['new_convergence_at']) or 'none'}.")
        L.append("")
    L += ["## Dampers", "", "Damping in every instance:", ""]
    L += [f"- {short(d, names)}" for d in integ["dampers_all"]] or ["- none"]
    L += ["", "Damping in some instances only:", ""]
    L += [f"- {short(d, names)}" for d in integ["dampers_some"]] or ["- none"]
    L += ["", "## Hub functions (starting variations passing through)", "", "| Function | By instance | Total |", "|---|---|---|"]
    L += [f"| {label(h['function'], names)} | {', '.join(f'{k}: {v}' for k, v in h['seeds_through'].items())} | {h['total']} |"
          for h in integ["hubs"][:10]] or ["| none | | |"]
    L += ["", "## Unstudied functions that pass ↑ on undamped", "",
          "Best candidates to send back to potential variability:", ""]
    L += [f"- {label(f, names)}: {', '.join(v)}" for f, v in sorted(integ["unknown_passing_up"].items(), key=lambda x: -len(x[1]))] or ["- none"]
    L += ["", "## Consistency across instances", ""]
    if not integ["consistency"]:
        L += ["Every coupling was given the same selection wherever it was active.", ""]
    for c in integ["consistency"]:
        L.append(f"- {short(c['coupling'], names)}: " + "; ".join(f"{s['instance']} {s['timing'].replace('_', ' ')}/{s['precision']}" for s in c["selections"])
                 + ("" if c["explained_by_conditions"] else " **(not explained by a listed condition: check)**"))
    L += ["", "## Departures from the book", ""]
    L += [f"- **{d['id']}**: {d['what']}" for d in DEPARTURES]
    L += ["", "Per-instance detail: " + ", ".join(f"report-{i}.md" for i in integ["instances"]) + "."]
    with open(os.path.join(a.out_dir, "aggregation-summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("wrote aggregation-summary.md")


# --------------------------------------------------------------------------- gate

def cmd_gate(a):
    status = {"accept": "accepted", "send_back": "sent_back"}[a.decision]
    targets = a.records
    for p in targets:
        rec = load(p)
        if "actual" in rec:
            E, _ = check_one(rec)
            if E and status == "accepted":
                print(f"refused for {p}: errors remain\n" + "\n".join(E))
                sys.exit(1)
        rec["status"] = status
        rec["gate"] = {"decision": a.decision, "by": a.by, "date": a.date or date.today().isoformat(),
                       "reason": a.reason or "None stated"}
        save(rec, p)
        print(f"{p}: {status}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("inventory"); p.add_argument("--folder", default=".")
    p = sp.add_parser("prepare"); p.add_argument("instantiations"); p.add_argument("pv"); p.add_argument("descriptions")
    p.add_argument("--outcome", nargs="*"); p.add_argument("--outcome-basis"); p.add_argument("--out-dir", default=".")
    p.add_argument("--include-unconfirmed", action="store_true")
    p = sp.add_parser("apply"); p.add_argument("record"); p.add_argument("selections")
    p = sp.add_parser("run"); p.add_argument("record")
    p = sp.add_parser("check"); p.add_argument("records", nargs="+")
    p = sp.add_parser("report"); p.add_argument("record"); p.add_argument("--descriptions"); p.add_argument("--out-dir", default=".")
    p = sp.add_parser("integrate"); p.add_argument("records", nargs="+"); p.add_argument("--out-dir", default=".")
    p = sp.add_parser("summary"); p.add_argument("integration"); p.add_argument("--descriptions"); p.add_argument("--out-dir", default=".")
    p = sp.add_parser("gate"); p.add_argument("records", nargs="+"); p.add_argument("--decision", choices=["accept", "send_back"], required=True)
    p.add_argument("--by", required=True); p.add_argument("--reason", default=""); p.add_argument("--date")
    a = ap.parse_args()
    {"inventory": cmd_inventory, "prepare": cmd_prepare, "apply": cmd_apply, "run": cmd_run, "check": cmd_check,
     "report": cmd_report, "integrate": cmd_integrate, "summary": cmd_summary, "gate": cmd_gate}[a.cmd](a)


if __name__ == "__main__":
    main()
```