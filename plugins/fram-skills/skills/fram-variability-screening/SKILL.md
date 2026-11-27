---
name: "fram-variability-screening"
description: "Screens a described FRAM model and produces an agreed, sequenced Must/Should/Could/Would list of functions to take into the variability analysis, with a worklist file for the next skill."
---

# FRAM variability screening (described model in, agreed worklist out)

**Skill version:** 0.2.0 (0.2.0: standard opening; files in `FRAM-<name>/05-screening/`)
**Method reference:** Hollnagel (2012), FRAM, Step 2 "Identify the variability" and Step 3 "Aggregation of variability". The method characterises the variability of *foreground* functions and analyses it through an *instantiation*. It gives no rule for ranking functions. **The ranking rules here are this skill's own screening heuristic, not FRAM doctrine,** and every output says so.

## Opening (every run)

1. **Say what this is, in three lines at most:** "This skill is a step we added before Step 2: it agrees which functions to study for variability first, as an ordered Must/Should/Could/Would list. It needs a network source (`04-network/html-model.json`, or the descriptions and function list) and, for the most useful result, the charter and the other earlier files. It will write `variability-worklist.json`, its readable list and `screening-summary.md` to `FRAM-<name>/05-screening/`."
2. **Find the analysis folder.** The analysis lives in one folder, `FRAM-<name>/`, with one sub-folder per step and the shared `decision-log.md` at the top (map below). If the name is not known from earlier files or the conversation, ask once ("tea" gives `FRAM-tea/`).
   - **Linked to the person's computer** (mcp__remote-devices__ tools are present and a folder is connected): the analysis folder is `<connected folder>/FRAM-<name>/`. Create it and `05-screening/` if they are missing.
   - **Not linked:** use `FRAM-<name>/` in Claude's workspace, and take inputs from attachments.
3. **Confirm the inputs.** Look first in the earlier steps' sub-folders, then in attachments. Show one table: each required and optional input, found or missing, its version and its status. If a required input is missing, say which skill produces it and stop. If one is not agreed, or was built on a different version, say so, ask once whether to go on, and log the answer.
4. **Work in the workspace.** Scripts run in Claude's workspace. Write any script this skill embeds to `fram-tools/`, beside `FRAM-<name>/` and never inside it, and run scripts from this step's sub-folder, giving earlier steps' files by relative path (for example `../00-charter/charter.md`). When the analysis folder is on the person's computer, first copy the inputs this step needs into the same layout in the workspace.
5. **Write outputs to `05-screening/`** and append to `FRAM-<name>/decision-log.md`. Shared files stay where they were first made and are updated there (for example `01-discovery/evidence-register.json`). When linked, copy this step's outputs back to the person's folder at every save point, not only at the end. Never write outside `FRAM-<name>/`, and never copy scripts into it.
6. **Finish.** Linked: say where the files are, in plain words. Not linked: send the files and add one line: "To let the next step read and write your folder directly, open this chat in the Claude desktop app and choose Add folder from the + menu."

| Sub-folder | Skill |
|---|---|
| `00-charter/` | fram-charter |
| `01-discovery/` | fram-function-discovery (evidence copies in `01-discovery/evidence/`) |
| `02-verification/` | fram-function-verification |
| `03-description/` | fram-function-description |
| `04-network/` | fram-network-diagram |
| `05-screening/` | fram-variability-screening |
| `06-potential-variability/` | fram-potential-variability |
| `07-instantiation/` | fram-instantiation |
| `08-aggregation/` | fram-aggregation-auto and fram-aggregation-guided |
| `09-consequences/` | fram-consequences |

## What this skill is for

A FRAM model of any size has more functions than an analyst can characterise in depth. Choosing which to analyse by feel hides the choice. This skill makes the choice visible. It scores each function on how far its variability would travel (structure) and on how likely it is to vary (potential), applies stated rules, and shows the result as an ordered Must, Should, Could, Would list. The analyst then checks every entry and may move any function with a recorded reason. The agreed list is the work plan for the variability skill.

It does **not** characterise variability, assign final phenotypes or aggregate. It proposes *likely* phenotypes only, to guide the next step.

## Roles: who decides what

The analyst decides. Claude asks, computes, proposes and records. The computed structure (cycles, reach, S codes) is a fact about the model and is not argued with; if it looks wrong, the model is wrong and goes back to its owner. Potential features (V codes) are proposals with a stated basis. Claude never moves a function between tiers on its own judgement; it may *suggest* a move, and the analyst decides.

## Inputs

**Minimum (an output can be produced):**
1. One network source: `html-model.json` or `network-model.json` from `fram-network-diagram`, the network HTML page itself (the model is embedded in it), or `function-descriptions.json` with `function-list.json` (the script finds the couplings with the network skill's matching rule).
2. The direction: **forward** (prospective; from the entry functions) or **backward** (retrospective; from a focal outcome function, which must then be named).

With only these, the output is labelled **structure-led: potential features proposed from wording, not confirmed from evidence**.

**Full (the most useful output):**

| Input | Where it comes from | What it improves |
|---|---|---|
| `charter.md` | fram-charter | Purpose decides the direction; the questions point to the focal outcome; deadline and resources set how many functions can be analysed |
| `evidence-register.json` | fram-function-discovery | Shows which functions rest only on how work is *meant* to be done (`basis: imagined`) or on one origin |
| `function-list.json` | fram-function-verification | Who performs each function (V2, and whether it is human, organisational or technological); foreground/background; validation status |
| `function-descriptions.json` | fram-function-description | Control wording (V1, V4), Time items and their `timing` (V3), Resource `kind`, inferred items and accepted open items (confidence), `orphans` (V5) |
| Network outputs and `summary.md` | fram-network-diagram | Couplings with their basis; loose-end decisions (boundary or gap) |
| `decision-log.md` | all | What was decided earlier and why |
| From the analyst, at run time | asked in step 3 | The instantiation; time windows; known dampers; actor counts; capacity; any records of how the work actually varies |

## Where state lives

Files in `FRAM-<name>/05-screening/` (see Opening), written with Write (never Bash heredocs), except the shared files named below:

- `screen_tools.py`: the script at the end of this file, written once per run to `fram-tools/` beside the analysis folder (Opening step 4).
- `screen-model.json`, `structure.json`, `hints.json`, `scores.json`: working files.
- `variability-worklist.json`: **the handoff to the variability skill** (format below).
- `variability-worklist.md`: the readable list.
- `screening-summary.md`: plain-language summary for a reader who has never seen this skill.
- `../decision-log.md`: shared and append only. Read its existing header and table and append rows in the same form (# | AI proposed | Human decision | Reason given). If no log exists, create one with a gate line "Gate G2a (screening for variability)". Quote the analyst; write "None stated" if no reason was given; never rewrite earlier rows.

Never edit the input files. Problems found in them go in a "changes for the model owner" list in the summary.

## Procedure

### 1. Open and ask for the evidence
Say in one sentence what is about to happen. Look in the earlier steps' sub-folders first (Opening step 3), then list what this skill can use: the minimum and the full set above, plus **records of how the work actually varies** (late-submission counts, incident logs, audit findings, moderation changes, the person's own experience). Accept any subset.

Inventory what arrived, in a short table: present or missing, version, and what each missing item will cost (for example "no function list: V2 can only be guessed from function names"). If the minimum is not met, say exactly what is missing and stop. If versions disagree (the descriptions' `based_on_list` is not the list's `list_version`, or the network was built from older descriptions), say so and ask whether to continue; do not reconcile them.

Any new evidence about actual variability: if `evidence-register.json` exists, register it in that file's format before using it (ask about personal data first, record basis and independence group, raise `register_version`). Never copy personal data into any file this skill writes. If there is no register, list it under `inputs.evidence` in the worklist with origin and date.

### 2. The analyst's own expectations first (human first)
Before showing anything computed, ask: "Which functions do you expect to vary most, or to matter most if they vary, and why?" Record the answer in their words. Do not show your own list first; a computed ranking shown early becomes the analyst's view by default. Step 6 compares the two.

### 3. Settle the run-time decisions
Ask one question at a time with AskUserQuestion, neutral wording, **no option marked as recommended** (plain numbered text if the tool is missing). Skip any question the files already answer, and say where the answer came from.

1. **Instantiation.** What scenario is this screen for (an event that happened, a planned change, normal everyday running, a stressed condition)? Record it as a sentence. If the charter's purpose is an incident, propose backward; if risk, change or everyday performance, propose forward; the analyst confirms.
2. **Focal outcome** (backward only): which function's Output is the outcome of interest.
3. **Gaps.** For Inputs and Preconditions that nothing produces and that are *not* recorded as outside the boundary: treat them as available (the run continues and they score V5), or as blocking (functions waiting on them never run). Show the list first. Blocking is often useful once, to show how much of the model depends on gaps.
4. **Time windows.** Pairs of functions whose Time aspects bound a period that other functions must fit into (for example hand-in to hand-in + 20 days). Propose any you can see from Time items; the analyst confirms, edits or adds. Write them to `windows.json` as `[{"from": "P10", "to": "P17", "label": "..."}]`.
5. **Thresholds.** Show the defaults (reach of 3 or more; a long-reach coupling is used 3 or more cycles later) and ask whether to keep them. Record the answer.
6. **Capacity.** How many functions can be analysed in depth in the time the charter allows? Used in step 6 only to warn when Must plus Should exceeds it; it never changes a tier.

Log each answer.

### 4. Compute the structure
Write the script below to `fram-tools/screen_tools.py`, then run, from `05-screening/` (inputs by relative path, for example `--html-model ../04-network/html-model.json`):

```
python3 -I ../../fram-tools/screen_tools.py model --html <page> | --html-model <file> | --descriptions <d> --function-list <l>
python3 -I ../../fram-tools/screen_tools.py compute screen-model.json [--direction backward --focal <id>] [--gaps-block] [--reach-min 3] [--long-reach 3] [--exclude <ids>]
python3 -I ../../fram-tools/screen_tools.py hints screen-model.json structure.json [--windows windows.json]
```

`compute` gives, for every function: its **cycle** (the first step at which all its Input and Precondition couplings have been produced, starting from the entry functions), its **reach** (number of functions downstream), and the **structure codes**:

| Code | Feature | Why it matters |
|---|---|---|
| S1 | Fan-out: its outputs feed two or more functions | variability spreads sideways |
| S2 | Gate: an output is a Precondition elsewhere | can stop a function, not just delay it |
| S3 | Convergence: receives couplings from two or more functions | separate variabilities meet |
| S4 | Long reach: an output is used `long-reach` or more cycles later | variability can go unnoticed for a long time |

It also flags **entry by gap** (a function in cycle 1 only because its Input has no producer; its position is an artefact) and functions that **never run** (blocked or waiting on each other). Report both in plain words before going on. Report the cycles as a short table.

### 5. Propose the potential features
`hints.json` holds what the script can see. Review it against the descriptions and the evidence, then write `scores.json` with your proposals. Each V code needs a **basis** and a **note** saying where it came from:

| Code | Feature | Typical source |
|---|---|---|
| V1 | Judgement as the Control | Control wording |
| V2 | Many people carry it out | `performed_by`, or the function's own wording |
| V3 | Time pressure | a Time item, or inside a confirmed window |
| V4 | Coordination: several people must act together | Control wording |
| V5 | An Input or Precondition that is still a gap | loose ends |
| V6 | Model flag: an aspect looks wrong or something the function names is missing from its aspects | your review of the descriptions |

| Basis | Meaning | Counts for the tier? |
|---|---|---|
| `field` | read from a data field (a Time item, a loose end, a window) | yes |
| `wording` | read from the words of an aspect or the function name | yes |
| `analyst` | stated or confirmed by the analyst | yes |
| `assumption` | Claude's reasonable guess with no text behind it | **no**, until the analyst confirms it (then it becomes `analyst`) |

Rules:
- Inferred items, couplings joined by decision, single-origin or imagined-only support are **confidence notes**, not V codes. They make the model less certain, not the function more variable. Put them in `confidence_notes`.
- Record **dampers** (`damped_by`): functions that check this function's output (review, moderation, verification) before it matters downstream. A damper is shown and never changes the tier by itself; say when the damper is under the same pressure.
- Note the function type when the actor shows it: technological functions tend to be stable until they fail; human functions vary often and quickly; organisational functions vary slowly with long effects. Put it in the note of the relevant V code or in `confidence_notes`; do not invent a code for it.
- If records of actual variability exist for a function, cite them in the note and prefer them to wording.

`scores.json` format: `{"P07": {"v_codes": [{"code": "V3", "basis": "field", "note": "Time: Hand-in date"}], "damped_by": [], "confidence_notes": [], "reason": "", "analyst_decision": "pending"}}`.

### 6. Tier, sequence and show the list
Run `python3 -I ../../fram-tools/screen_tools.py tier screen-model.json structure.json scores.json`. The rules:

1. Three tests: at least one S code; reach at least `reach-min`; at least one counted V code.
2. **Must**: passes all three, and has S2 or two or more S codes.
3. **Should**: passes all three otherwise.
4. **Could**: fails exactly one test and has two or more counted V codes.
5. **Would**: everything else. ("Would analyse if time allows": the not-this-round tier.)
6. **Parked**: entry by gap, or never runs. Re-screen once the gap is closed.
7. **Sequence**: by tier, then by cycle (forward: upstream first, so incoming variability is characterised before the functions that receive it; backward: nearest the focal outcome first). In backward mode only the focal function and its upstream functions are listed.
8. **Likely phenotype**: V3, V4, V5 suggest *too late*; V1, V6 suggest *imprecise*; S2 means a waiting function may see *not at all*; V2 widens whatever it is to "for some of them". These are prompts for Step 2, not findings.

Show the list as a numbered Must/Should/Could/Would/Parked list. Each entry: function, codes, reach, likely phenotype, a one-line reason. Then:
- compare it with the analyst's expectations from step 2: functions they named that the rules rank low, and functions the rules rank high that they did not name;
- name the borderline cases (one test away from a different tier, or holding a tier only because of an assumption);
- warn if Must plus Should exceeds the stated capacity.

### 7. The analyst checks the list
For each function, starting with Must, the analyst **accepts** it or **moves** it (to another tier, or out of the list) with a reason. They may also confirm or reject any V code, which changes its basis to `analyst` or removes it. Group them: ask about up to four at a time with AskUserQuestion, or take free text. A move is recorded in `scores.json` as `"override": {"tier": "Should", "reason": "the analyst's words"}` and `analyst_decision: "moved"`; an acceptance as `analyst_decision: "accepted"`. Re-run `tier` with `--keep-header` after every round so confirmed codes take effect, and show what changed. A function may not be moved without a reason; if none is given, record "None stated" and say so.

Repeat until the analyst says the list is agreed. Do not push for agreement and do not end the loop on your own judgement.

### 8. Gate, save and stop
Run `python3 -I ../../fram-tools/screen_tools.py check variability-worklist.json`. Fill the header (`worklist_version`, `instantiation`, `inputs` with each file's name and version, `status: "agreed"`, and `gate` with the decision, who decided, the date and the reason). Run the check again; it refuses "agreed" while any function is pending. Write `variability-worklist.md` and `screening-summary.md`, append to the decision log, and hand the files over as in Opening step 6.

Say where things stand: the instantiation, how many functions are in each tier, how many tier moves the analyst made, how many V codes rest on assumption or wording only, what is parked and why, and the changes for the model owner. **Then stop.** Offer the next skill, `fram-potential-variability`, which characterises the variability of the agreed list. Do not start characterising variability.

## variability-worklist.json (the handoff)

```json
{
  "worklist_version": "w0.1",
  "status": "draft | agreed",
  "instantiation": {"description": "...", "direction": "forward", "focal": "", "windows": [], "capacity": ""},
  "inputs": {"files": {"function-descriptions.json": "d0.3"}, "evidence": []},
  "rules": {"reach_min": 3, "long_reach": 3, "gaps_block": false, "excluded": []},
  "cycles": {"1": ["P01"]},
  "never_runs": [],
  "functions": [
    {"sequence": 1, "function": "P05", "name": "...", "tier": "Must", "rule_tier": "Must", "rule_reason": "...",
     "override": null, "cycle": 5, "reach": 10, "s_codes": ["S1","S4"], "s_reasons": ["..."],
     "v_codes": [{"code": "V4", "basis": "wording", "note": "..."}], "v_counted": ["V3","V4"],
     "damped_by": [], "confidence_notes": [],
     "phenotypes": {"timing": ["too late"], "precision": [], "notes": []},
     "reason": "", "analyst_decision": "accepted"}
  ],
  "gate": {"decision": "agreed", "by": "analyst name", "date": "", "reason": ""}
}
```

The variability skill reads functions in `sequence` order, tiers Must to Could by default, and treats `phenotypes` as starting prompts only.

## Writing for the reader
`variability-worklist.md` and `screening-summary.md` are read by people who have never seen this skill. Explain codes in words ("its output is a condition that the submission step waits for"), not as S2. Say plainly that the ranking is a screening heuristic, which tests it uses, and that the analyst agreed or changed each entry. Lead with the agreed list, then the reasons, then what is parked, the assumptions, and the changes for the model owner.

## Honesty rules
- The rules are this skill's heuristic. Never present the ranking as what FRAM prescribes.
- Structure is computed; potential is proposed. Every V code carries its basis and source. An assumption never counts until the analyst confirms it.
- A low tier is not a finding that a function is stable. Say so in the summary.
- Missing evidence is stated, not filled. Unknown is not none.
- Never edit the model to improve the ranking. Problems go to the model owner.
- Never copy personal data into any file.

## Common failure modes

| Failure | What to do instead |
|---|---|
| The computed list is shown before the analyst says what they expect | Ask step 2 first |
| An inferred item or an added coupling is scored as variability | Make it a confidence note |
| A function sits in cycle 1 only because its Input has no producer | Park it and ask who produces the Input |
| A guess ("several markers") lifts a function's tier | Mark it `assumption`; it counts only once confirmed |
| A tier is changed because it "looks wrong" | Only the analyst moves a function, with a reason |
| Every gap treated as blocking without saying so, so nothing runs | Ask the gap question; show both runs if useful |
| The skill drifts into characterising variability | Stop at the gate |

## The script

Write this to `fram-tools/screen_tools.py` with Write before step 4. Standard library only.

```python
#!/usr/bin/env python3
"""FRAM variability screening tools.

  model    build model.json from a network HTML page, html-model.json,
           or function-descriptions.json + function-list.json
  compute  cycles, reach and structure codes (S1-S4) -> structure.json
  hints    field- and wording-based proposals for potential codes -> hints.json
  tier     combine structure.json with scores.json -> worklist.json
  check    consistency checks on worklist.json

Only the standard library is used.
"""
import argparse, json, re, sys

ASPECTS = ["input", "precondition", "resource", "control", "time"]
RUN_ASPECTS = ["input", "precondition"]          # what a function waits for
TIER_ORDER = ["Must", "Should", "Could", "Would", "Parked"]
COUNTS = {"field", "wording", "analyst"}          # bases that count for tiering


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(obj, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


# ---------------------------------------------------------------- model
def norm(s):
    s = re.sub(r"\s+", " ", str(s).strip().lower()).rstrip(".")
    out = []
    for w in s.split(" "):
        if len(w) > 3 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 2 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return " ".join(out)


def model_from_html(path):
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"const M=(\{.*?\});const POS0", txt, re.S)
    if not m:
        sys.exit("No embedded model (const M=...) found in the HTML page.")
    return json.loads(m.group(1))


def model_from_descriptions(desc_p, list_p):
    d, l = load(desc_p), load(list_p)
    meta = {f["id"]: f for f in l["functions"]}
    fns, items = [], []
    for f in d["functions"]:
        fid = f["function"]
        mf = meta.get(fid, {})
        fns.append({"id": fid, "name": mf.get("name", fid),
                    "foreground": mf.get("foreground", True),
                    "performed_by": mf.get("performed_by", ""),
                    "status": f.get("status", "")})
        for a, asp in f.get("aspects", {}).items():
            if asp.get("state") != "described":
                continue
            for it in asp.get("items", []):
                timing = it.get("timing", "")
                items.append({"function": fid, "aspect": a, "state": it["label"],
                              "tier": it.get("tier", ""), "kind": it.get("kind", ""),
                              "timing": timing,
                              "timing_only": a == "time" and timing not in ("", "sequence")})
    prod = {}
    for it in items:
        if it["aspect"] == "output":
            prod.setdefault(norm(it["state"]), []).append(it)
    couplings, used = [], set()
    for it in items:
        if it["aspect"] == "output" or it["timing_only"]:
            continue
        for p in prod.get(norm(it["state"]), []):
            basis = "exact" if p["state"] == it["state"] else "matched ignoring case/spacing/plural"
            couplings.append({"state": p["state"], "from": p["function"], "to": it["function"],
                              "aspect": it["aspect"], "basis": basis})
            used.add(norm(it["state"]))
    orph = {norm(o["label"]): o for o in d.get("orphans", [])}
    loose, seen = [], set()
    for it in items:
        k = norm(it["state"])
        if it["timing_only"]:
            continue
        if it["aspect"] != "output" and k not in prod:
            kind = "no producer"
        elif it["aspect"] == "output" and k not in used:
            kind = "no consumer"
        else:
            continue
        key = (k, kind)
        o = orph.get(k, {})
        if key in seen:
            for le in loose:
                if (norm(le["state"]), le["kind"]) == key:
                    le["uses"].append([it["function"], it["aspect"]])
            continue
        seen.add(key)
        disp = o.get("disposition", "open")
        loose.append({"state": it["state"], "kind": kind, "uses": [[it["function"], it["aspect"]]],
                      "reason": (disp + ": " + o.get("reason", "")).strip(": "),
                      "boundary": disp in ("outside_boundary", "assumed_stable", "accepted_edge")})
    return {"title": d.get("title", "FRAM model"), "functions": fns, "items": items,
            "couplings": couplings, "loose_ends": loose,
            "source_versions": {"description_version": d.get("description_version", ""),
                                "list_version": l.get("list_version", "")}}


def cmd_model(a):
    if a.html:
        m = model_from_html(a.html)
    elif a.html_model:
        m = load(a.html_model)
    else:
        if not (a.descriptions and a.function_list):
            sys.exit("Give --html, --html-model, or both --descriptions and --function-list.")
        m = model_from_descriptions(a.descriptions, a.function_list)
    save(m, a.out)
    print(f"model: {len(m['functions'])} functions, {len(m['couplings'])} couplings, "
          f"{len(m['loose_ends'])} loose ends -> {a.out}")


# ---------------------------------------------------------------- compute
def gap_states(m):
    """Input/Precondition states nothing produces and that are not recorded as boundary."""
    out = {}
    for le in m["loose_ends"]:
        if le["kind"] != "no producer" or le.get("boundary"):
            continue
        for fid, asp in le["uses"]:
            if asp in RUN_ASPECTS:
                out.setdefault(fid, []).append({"state": le["state"], "aspect": asp,
                                                "reason": le.get("reason", "")})
    return out


def cmd_compute(a):
    m = load(a.model)
    ids = [f["id"] for f in m["functions"]]
    active = set(ids) - set(a.exclude or [])
    cps = [c for c in m["couplings"] if c["from"] in active and c["to"] in active]
    needs = {f: set() for f in active}           # producers a function waits for
    for c in cps:
        if c["aspect"] in RUN_ASPECTS or (c["aspect"] == "time"):
            needs[c["to"]].add(c["from"])
    gaps = gap_states(m)
    blocked = {f for f in active if a.gaps_block and gaps.get(f)}

    # cycles
    cycle, done, n = {}, set(), 0
    while True:
        n += 1
        ready = [f for f in ids if f in active and f not in done and f not in blocked
                 and needs[f] <= done]
        if not ready:
            break
        for f in ready:
            cycle[f] = n
        done |= set(ready)
    never = [f for f in ids if f in active and f not in cycle]

    # downstream sets
    down = {f: set() for f in active}
    for c in cps:
        down[c["from"]].add(c["to"])
    def reach_of(f):
        seen, stack = set(), list(down[f])
        while stack:
            x = stack.pop()
            if x not in seen and x != f:
                seen.add(x); stack.extend(down[x])
        return seen
    reach = {f: reach_of(f) for f in active}

    # focal function (retrospective): keep the focal function and its ancestors
    scope = set(active)
    if a.direction == "backward":
        if not a.focal or a.focal not in active:
            sys.exit("Backward direction needs --focal with a function id in the model.")
        scope = {f for f in active if a.focal in reach[f]} | {a.focal}

    res = {}
    for f in ids:
        if f not in active:
            continue
        outs = [c for c in cps if c["from"] == f]
        ins = [c for c in cps if c["to"] == f]
        consumers = {c["to"] for c in outs}
        producers = {c["from"] for c in ins}
        codes, why = [], []
        if len(consumers) >= 2:
            codes.append("S1"); why.append("feeds " + ", ".join(sorted(consumers)))
        gate_to = sorted({c["to"] for c in outs if c["aspect"] == "precondition"})
        if gate_to:
            codes.append("S2"); why.append("Precondition for " + ", ".join(gate_to))
        if len(producers) >= 2:
            codes.append("S3"); why.append("receives from " + ", ".join(sorted(producers)))
        longs = [(c["to"], cycle[c["to"]] - cycle[f]) for c in outs
                 if f in cycle and c["to"] in cycle and cycle[c["to"]] - cycle[f] >= a.long_reach]
        if longs:
            codes.append("S4")
            why.append("; ".join(f"used by {t} {d} cycles later" for t, d in sorted(set(longs))))
        has_run_coupling = any(c["aspect"] in RUN_ASPECTS for c in ins)
        entry_by_gap = (f in cycle and cycle[f] == 1 and not has_run_coupling
                        and any(g["aspect"] == "input" for g in gaps.get(f, [])))
        res[f] = {"cycle": cycle.get(f), "reach": len(reach[f]), "downstream": sorted(reach[f]),
                  "in_scope": f in scope, "s_codes": codes, "s_reasons": why,
                  "gaps": gaps.get(f, []), "entry_by_gap": entry_by_gap,
                  "never_runs": f in never}
    out = {"model": a.model, "direction": a.direction, "focal": a.focal or "",
           "rules": {"reach_min": a.reach_min, "long_reach": a.long_reach,
                     "gaps_block": a.gaps_block, "excluded": a.exclude or []},
           "cycles": {str(k): [f for f in ids if cycle.get(f) == k]
                      for k in sorted(set(cycle.values()))},
           "never_runs": never, "functions": res}
    save(out, a.out)
    for k, v in out["cycles"].items():
        print(f"cycle {k}: {', '.join(v)}")
    if never:
        print("never runs:", ", ".join(never))
    for f, r in res.items():
        flag = " ENTRY-BY-GAP" if r["entry_by_gap"] else ""
        print(f"{f}: reach {r['reach']} {'/'.join(r['s_codes']) or '-'}{flag}")


# ---------------------------------------------------------------- hints
JUDGE = re.compile(r"judg(e)?ment|discretion|opinion|assessment by|decides", re.I)
COORD = re.compile(r"same time|together|jointly|both|co-?sign|agree", re.I)


def cmd_hints(a):
    """Field- and wording-based V-code proposals for Claude to review."""
    m, s = load(a.model), load(a.structure)
    win = load(a.windows) if a.windows else []
    hints = {}
    for f in m["functions"]:
        fid = f["id"]
        if fid not in s["functions"]:
            continue
        its = [i for i in m["items"] if i["function"] == fid]
        h = []
        for i in its:
            if i["aspect"] == "control" and JUDGE.search(i["state"]):
                h.append({"code": "V1", "basis": "wording", "note": f"Control: {i['state']}"})
            if i["aspect"] == "control" and COORD.search(i["state"]):
                h.append({"code": "V4", "basis": "wording", "note": f"Control: {i['state']}"})
            if i["aspect"] == "time":
                h.append({"code": "V3", "basis": "field", "note": f"Time: {i['state']}"})
            if i.get("tier") and i["tier"] != "evidenced":
                # model confidence, not variability: reported, never counted
                h.append({"code": "confidence", "basis": "field", "note": f"{i['aspect']} item is {i['tier']}: {i['state']}"})
        for g in s["functions"][fid]["gaps"]:
            h.append({"code": "V5", "basis": "field", "note": f"{g['aspect']} not produced: {g['state']}"})
        cyc = s["functions"][fid]["cycle"]
        for w in win:
            a0, b0 = s["functions"].get(w["from"], {}), s["functions"].get(w["to"], {})
            if cyc and a0.get("cycle") and b0.get("cycle") and a0["cycle"] < cyc < b0["cycle"] \
               and fid in a0["downstream"] and w["to"] in s["functions"][fid]["downstream"]:
                h.append({"code": "V3", "basis": "field", "note": f"inside window: {w.get('label', '')}"})
        if f.get("performed_by"):
            h.append({"code": "V2?", "basis": "check", "note": f"performed by: {f['performed_by']}"})
        hints[fid] = h
    save(hints, a.out)
    for k, v in hints.items():
        print(k, "; ".join(f"{x['code']}({x['basis']}) {x['note']}" for x in v) or "-")


# ---------------------------------------------------------------- tier
def phenotypes(s_codes, v_codes):
    t, p, notes = [], [], []
    if v_codes & {"V3", "V4", "V5"}:
        t.append("too late")
    if v_codes & {"V1", "V6"}:
        p.append("imprecise")
    if "S2" in s_codes:
        notes.append("a function that waits on this as a Precondition may see 'not at all'")
    if "V2" in v_codes:
        notes.append("for some of the people doing it, not all")
    return {"timing": t, "precision": p, "notes": notes}


def cmd_tier(a):
    s, sc, m = load(a.structure), load(a.scores), load(a.model)
    names = {f["id"]: f["name"] for f in m["functions"]}
    rmin = s["rules"]["reach_min"]
    rows = []
    for fid, r in s["functions"].items():
        if not r["in_scope"]:
            continue
        e = sc.get(fid, {})
        v_all = e.get("v_codes", [])
        v_cnt = sorted({v["code"] for v in v_all if v.get("basis") in COUNTS})
        S = r["s_codes"]
        tests = {"structure": bool(S), "reach": r["reach"] >= rmin, "potential": bool(v_cnt)}
        failed = [k for k, ok in tests.items() if not ok]
        if r["entry_by_gap"] or r["never_runs"]:
            tier = "Parked"
            why = ("its position rests on an Input nothing produces" if r["entry_by_gap"]
                   else "it never runs under the current rules")
        elif not failed:
            tier = "Must" if ("S2" in S or len(S) >= 2) else "Should"
            why = "passes all three tests"
        elif len(failed) == 1 and len(v_cnt) >= 2:
            tier, why = "Could", f"fails one test ({failed[0]}) with two or more potential features"
        else:
            tier, why = "Would", "fails " + ", ".join(failed)
        rule_tier = tier
        ov = e.get("override")
        if ov and ov.get("tier"):
            tier = ov["tier"]
        rows.append({"function": fid, "name": names.get(fid, fid), "tier": tier,
                     "rule_tier": rule_tier, "rule_reason": why,
                     "override": ov or None, "cycle": r["cycle"], "reach": r["reach"],
                     "s_codes": S, "s_reasons": r["s_reasons"], "v_codes": v_all,
                     "v_counted": v_cnt, "damped_by": e.get("damped_by", []),
                     "confidence_notes": e.get("confidence_notes", []),
                     "phenotypes": phenotypes(set(S), set(v_cnt)),
                     "reason": e.get("reason", ""),
                     "analyst_decision": e.get("analyst_decision", "pending")})
    back = s["direction"] == "backward"
    def key(x):
        c = x["cycle"] if x["cycle"] is not None else 999
        return (TIER_ORDER.index(x["tier"]), -c if back else c, x["function"])
    rows.sort(key=key)
    for i, x in enumerate(rows, 1):
        x["sequence"] = i
    prev = load(a.out) if a.keep_header else {}
    out = {"worklist_version": prev.get("worklist_version", "w0.1"),
           "status": prev.get("status", "draft"),
           "instantiation": prev.get("instantiation", {}),
           "inputs": prev.get("inputs", {}),
           "rules": dict(s["rules"], direction=s["direction"], focal=s["focal"]),
           "cycles": s["cycles"], "never_runs": s["never_runs"],
           "functions": rows, "gate": prev.get("gate", {"decision": "undecided", "by": "", "date": "", "reason": ""})}
    save(out, a.out)
    for x in rows:
        mark = f"  (rule: {x['rule_tier']})" if x["tier"] != x["rule_tier"] else ""
        print(f"{x['sequence']:>2}. {x['tier']:<6} {x['function']} c{x['cycle']} r{x['reach']} "
              f"{'/'.join(x['s_codes']) or '-'} | {'/'.join(x['v_counted']) or '-'}{mark}")


# ---------------------------------------------------------------- check
def cmd_check(a):
    w = load(a.worklist)
    errs, warns = [], []
    for x in w["functions"]:
        f = x["function"]
        if x["tier"] not in TIER_ORDER:
            errs.append(f"{f}: unknown tier {x['tier']}")
        if x["tier"] != x["rule_tier"] and not (x.get("override") or {}).get("reason"):
            errs.append(f"{f}: moved from {x['rule_tier']} to {x['tier']} with no recorded reason")
        for v in x["v_codes"]:
            if v.get("basis") not in COUNTS | {"assumption"}:
                errs.append(f"{f}: {v.get('code')} has basis '{v.get('basis')}'")
            if not v.get("note"):
                errs.append(f"{f}: {v.get('code')} has no note saying where it came from")
        if x["analyst_decision"] not in ("pending", "accepted", "moved"):
            errs.append(f"{f}: analyst_decision '{x['analyst_decision']}'")
        if any(v.get("basis") == "assumption" for v in x["v_codes"]):
            warns.append(f"{f}: has assumed potential features that do not count until the analyst confirms them")
    pend = [x["function"] for x in w["functions"] if x["analyst_decision"] == "pending"]
    if w.get("status") == "agreed":
        if pend:
            errs.append("status is agreed but these are still pending: " + ", ".join(pend))
        if w["gate"].get("decision") != "agreed":
            errs.append("status is agreed but the gate decision is not")
    if not w.get("instantiation", {}).get("description"):
        warns.append("no instantiation recorded")
    for e in errs:
        print("ERROR", e)
    for e in warns:
        print("WARN ", e)
    print("pending:", ", ".join(pend) if pend else "none")
    print("OK" if not errs else f"{len(errs)} error(s)")
    sys.exit(1 if errs else 0)


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    q = sp.add_parser("model"); q.add_argument("--html"); q.add_argument("--html-model")
    q.add_argument("--descriptions"); q.add_argument("--function-list"); q.add_argument("--out", default="screen-model.json")
    q = sp.add_parser("compute"); q.add_argument("model"); q.add_argument("--out", default="structure.json")
    q.add_argument("--direction", choices=["forward", "backward"], default="forward"); q.add_argument("--focal")
    q.add_argument("--reach-min", type=int, default=3); q.add_argument("--long-reach", type=int, default=3)
    q.add_argument("--gaps-block", action="store_true"); q.add_argument("--exclude", nargs="*")
    q = sp.add_parser("hints"); q.add_argument("model"); q.add_argument("structure")
    q.add_argument("--windows"); q.add_argument("--out", default="hints.json")
    q = sp.add_parser("tier"); q.add_argument("model"); q.add_argument("structure"); q.add_argument("scores")
    q.add_argument("--out", default="variability-worklist.json"); q.add_argument("--keep-header", action="store_true")
    q = sp.add_parser("check"); q.add_argument("worklist")
    a = p.parse_args()
    {"model": cmd_model, "compute": cmd_compute, "hints": cmd_hints, "tier": cmd_tier, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
```