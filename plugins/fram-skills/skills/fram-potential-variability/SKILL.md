---
name: "fram-potential-variability"
description: "Characterise the potential variability of functions in a described FRAM model (Step 2), function by function: Claude proposes, the analyst confirms. Use after screening or when asked to identify FRAM variability or apply guide words."
---

# FRAM potential variability (described model in, characterised Outputs out)

**Skill version:** 0.1.0
**Method reference:** Hollnagel (2012), *FRAM*, Chapter 6, "The Identification of Variability (Step 2)". Where this skill departs from the chapter it says so, in the record and in every summary.

## What this skill is for

For each function the analyst chooses, it characterises how the function's **Output** could vary, judged against what each **receiving function** needs. Internal and external sources are analysed here. Upstream sources (variability arriving from other functions) are listed and handed to Step 3.

This is **potential** variability: what could happen, not tied to a scenario. The chapter advises starting here so the analysis is not narrowed by a specific case. Actual variability in an instantiation, propagation and resonance belong to later skills. This skill does not start them.

## Roles: who decides what

The analyst decides. Claude proposes, responds to feedback and records. For each function Claude goes first with a full proposal, the analyst gives feedback, Claude responds, and this repeats until **the analyst confirms** the function. Claude never declares a function complete and never adds anything to the model.

## Inputs

**Required**

| Id | Input | What is used |
|---|---|---|
| I1 | `function-descriptions.json` (fram-function-description) | Each function's Output and six aspects |
| I2 | `function-list.json` (fram-function-verification) | Foreground or background; `performed_by` (function type) |
| I3 | Couplings: who receives each Output and as which aspect | Derived from I1 by the script, using the network skill's matching rule |
| I4 | Mode: **prospective** or **retrospective** | Asked at the start, or read from the charter or the worklist's `direction` (forward = prospective, backward = retrospective); the analyst confirms |
| I5 | Retrospective only: **known actual variability** (what actually happened), by function, with its source | From the evidence register or the analyst's own account |

**Optional:** `variability-worklist.json` (fram-variability-screening; order, starting prompts, dampers); `evidence-register.json`; `charter.md`; `decision-log.md`; the network skill's `couplings.md` (for couplings the analyst joined by decision, which the script cannot find by matching).

With only the required inputs, the summary says that no worklist or evidence register was used. Never edit an input file. Problems found in the inputs go in a "changes for the model owner" list.

## Where state lives

Files in the analysis folder (the working directory unless the person names another), written with Write:

- `pv_tools.py`: the script at the end of this file, written out once per run.
- `potential-variability.json`: the record, the single source of truth (format below).
- `potential-variability.md`: readable tables, written by `pv_tools.py render`.
- `potential-variability-summary.md`: plain-language summary for a reader who has never seen this skill.
- `decision-log.md`: shared and append only. Read its header and table and append rows in the same form (# | AI proposed | Human decision | Reason given). If none exists, create one with the gate line "Gate G4 (potential variability)". Quote the analyst; write "None stated" if no reason was given; never rewrite earlier rows.

## Procedure

### 1. Open and take stock
Say in one sentence what is about to happen. Ask for the analysis folder or the files. Inventory what arrived in a short table (present or missing, version, what a missing item costs). If I1 or I2 is missing, say exactly what is missing and stop. If versions disagree (the descriptions' `based_on_list` is not the list's `list_version`), say so and ask whether to continue; do not reconcile them.

Settle the **mode** (I4). In retrospective mode, ask for **known actual variability** (I5): what varied, in which function, and the source. Record each as `known_actual` K01, K02... Never copy personal data into any file. If the analyst has none, record their reason in `known_actual_none_reason`.

If the worklist (or the analyst) gives an **instantiation**, record it and say plainly that it will not be used to narrow the judgements; it is kept for the actual-variability skill.

### 2. Prepare and agree the function checklist
Write `pv_tools.py`, then run:

```
python3 -I pv_tools.py prepare function-descriptions.json function-list.json --mode <prospective|retrospective> [--worklist variability-worklist.json]
```

Show the analyst the checklist: **every** function, background functions flagged, each with its pre-fill and why.
- With a worklist: Must, Should and Could ticked; Would and anything moved out unticked; background unticked. Work follows the worklist's `sequence`.
- Without a worklist: foreground ticked, background unticked; work follows model order unless the analyst sets another.

The analyst ticks or unticks any function. Record a reason for every change from the pre-fill ("None stated" if none). If any background function stays excluded, add the departure `background_excluded` ("Background functions X, Y are excluded. Hollnagel (2012) Ch. 6 says background functions should be considered."). Record `checklist_confirmed` with who and when, and log the checklist decisions. If `couplings.md` from the network skill records couplings joined by the analyst's decision, add them to `couplings` with `"basis": "joined_by_decision"` and say so.

### 3. For each ticked function, in order

Run `python3 -I pv_tools.py start potential-variability.json function-descriptions.json <id>`. It creates the record with each Output and its receivers. Then prepare **one full proposal** covering steps a to h, show it, and enter the loop (step 4).

**a. Function type.** Technological, human or organisational, read from `performed_by` or the function's wording (`type_basis`).

**b. Near-constant?** If the Output would not vary in any way that matters to its receivers, propose `near_constant` with a reason and stop there for this function. Technological functions are assumed stable unless there is reason to think otherwise; say what the reason is if you think otherwise.

**c. Sources.** Use these prompts for the function's type (Ch. 6, Tables 6.1 and 6.2), and the function's own aspects (what if this Resource is thin, this Control unclear?) to find where variability can enter:

| Type | Internal prompts | External prompts |
|---|---|---|
| Technological | not fully understood workings (especially software); wear and tear | maintenance; ambient conditions beyond design; sensor problems; overload; use for another purpose |
| Human | physiological: fatigue, stress and workload, circadian rhythm, illness, needs; psychological: habits, biases, heuristics, problem-solving and cognitive style | the technology; the organisation (expectations, demands, pressures, policies); social factors (group pressure, implicit norms) |
| Organisational | communication; authority gradient; trust; organisational memory; culture | the physical, legislative and commercial environment; customer demands; availability of resources; regulation and scrutiny; weather |

Record each source as internal, external or upstream with an id (S1, S2...). **Upstream** sources name the function they come from and are not analysed here. Use the worklist's `v_codes`, `phenotypes`, `damped_by` and `confidence_notes` as starting prompts only.

**d. Missing information.** Ask: *Does this function have everything it needs to produce the right Output? If not, where would it come from?* Record the answer. Where needed information is not available to the function, record an **external** source for it and a **proposed aspect or coupling** (kind `aspect` or `coupling`, sent to fram-function-description), for example "F00 needs the cohort's registered code, as a Precondition or Resource". Never add it to the model.

**e. Known actual variability** (retrospective). Start from any K entries for this function and cite them in `known_actual_used`, then look wider. What happened is one case of what could happen, not the whole of it.

**f. Simple guide words.** For **each Output and each receiving function**, judge all seven: too early, on time, too late, not at all; precise, acceptable, imprecise. Each is **plausible or not plausible only** (no likelihoods; this is a recorded departure). For plausible: what it means **for that receiver**, given the aspect it arrives as (a late Input delays the start; an imprecise Control misguides how the work is done), and the source ids. *On time* and *precise* need a meaning but no source. For not plausible: a reason.

Judge precision against what the receiver actually needs, not what it can detect. An Output that is wrong but looks complete may seem precise to its receiver; say so when you see it.

**g. Unusual and beneficial.** Record in `considered` any out-of-range variability, and any variability that would help the receiver, or "None identified".

**h. Transmission.** If an Output could reach its receiver late because of how it travels (handover, email, a shared folder), propose transmission as a function in its own right (kind `function`, sent to fram-function-verification). Never add it.

### 4. The loop
Show the proposal in readable tables (one per Output-to-receiver pair), not JSON. Then:
- **Detailed look.** Ask the analyst whether to apply any elaborate group for this function: timing and duration; force, distance and direction; wrong object (neighbouring, similar or unrelated object); sequence (omission, jumping, repetition, reversal, wrong part). A detailed look adds more categories judged the same way; it is not a rating of significance. You may point out which groups seem to fit the Output (for example, wrong object when the Output is chosen from a set of similar items), but the analyst decides. Record `detailed_look` with the analyst's words, then judge every item of each chosen group for every receiver.
- The analyst gives feedback. Respond: say what changed, what else it touches, and, once, if the feedback conflicts with the evidence. The analyst's decision stands.
- Repeat until the analyst confirms. Record every round (`proposal_summary`, `analyst_said`, `response`, `changes`). Set `status: confirmed` and `analyst_confirmed: true` only on the analyst's word. Anything Claude still has flagged is recorded as `accepted` with the analyst's reason.
- Run `check`; it reports work in progress as "not ready", not as an error. Log the confirmation.

### 5. Background safety net
When a source traces back to an **excluded background function**, mark it `traces_to_background` and ask the analyst to reconsider that function: **keep** (with a reason), **qualify** (stays background, noted as a source of variability), or **promote** (a model change, returned to the earlier skills). Record it in `background_reviews` and log it. Do not continue past the function until it is decided, or record it as open.

### 6. Gate, save and stop
When every ticked function is confirmed, and every proposal and background review is decided, run:

```
python3 -I pv_tools.py check potential-variability.json --descriptions function-descriptions.json --function-list function-list.json
python3 -I pv_tools.py render potential-variability.json
```

Ask the analyst to accept the set. Record `gate` (decision, who, date, reason) and `status: agreed`, run `check` again (it refuses "agreed" while anything is not ready), write the summary, append to the decision log and send the files. Then **stop**. Offer the next step (actual variability in an instantiation, then propagation) and do not start it.

## potential-variability.json (the record)

```json
{
  "pv_version": "pv0.1", "status": "draft | agreed",
  "mode": "prospective | retrospective",
  "inputs": {"function-descriptions.json": "d0.3", "function-list.json": "f0.2", "variability-worklist.json": "w0.1"},
  "instantiation": {"description": "", "used_for_judgements": false},
  "departures": [{"id": "likelihood", "what": "..."}, {"id": "background_excluded", "what": "..."}],
  "checklist_confirmed": {"by": "", "date": "", "note": ""},
  "checklist": [{"function": "F01", "name": "", "foreground": true, "prefill": true, "prefill_reason": "", "included": true, "analyst_reason": "", "sequence": 1}],
  "couplings": [{"from": "F01", "output": "", "to": "F02", "aspect": "input", "basis": "exact | normalised | joined_by_decision"}],
  "known_actual": [{"id": "K01", "function": "F01", "what": "", "source": ""}],
  "known_actual_none_reason": "",
  "functions": [{
    "function": "F01", "status": "in_progress | confirmed", "analyst_confirmed": false,
    "type": "human", "type_basis": "performed_by: ...",
    "near_constant": {"is": false, "reason": ""},
    "sources": {"internal": [{"id": "S1", "text": "", "prompt": "workload"}],
                "external": [{"id": "S2", "text": "", "traces_to_background": "B1"}],
                "upstream": [{"id": "S3", "text": "", "from": "F00"}]},
    "missing_information": {"asked": true, "answer": "", "items": [{"text": "", "source_id": "S2", "proposed_id": "PA01"}]},
    "known_actual_used": ["K01"],
    "considered": {"unusual": "", "beneficial": ""},
    "outputs": [{"output": "", "no_receiver_reason": "", "receivers": [{"to": "F02", "aspect": "input",
        "simple": {"too_late": {"plausible": true, "meaning": "", "sources": ["S1"], "reason": ""}},
        "elaborate": {"wrong_object": {"similar": {"plausible": true, "meaning": "", "sources": ["S2"], "reason": ""}}}}]}],
    "detailed_look": {"asked": true, "groups": ["wrong_object"], "analyst_said": ""},
    "flags": [{"note": "", "disposition": "open | accepted | resolved", "reason": ""}],
    "rounds": [{"n": 1, "proposal_summary": "", "analyst_said": "", "response": "", "changes": ""}]
  }],
  "proposed": [{"id": "PA01", "kind": "aspect | coupling | function", "from_function": "F01", "aspect": "", "text": "",
                "send_to": "fram-function-description | fram-function-verification", "disposition": "open | send_back | declined", "reason": ""}],
  "background_reviews": [{"function": "B1", "cause_from": "F01", "source_id": "S2", "decision": "open | keep | qualify | promote", "reason": ""}],
  "gate": {"decision": "undecided | agreed", "by": "", "date": "", "reason": ""}
}
```

Guide-word keys: simple `too_early, on_time, too_late, not_at_all, precise, acceptable, imprecise`; elaborate `timing_duration` (too_short, too_long, too_fast, too_slow), `force_distance_direction` (too_little, too_much, not_far_enough, too_far, wrong_direction, wrong_type), `wrong_object` (neighbouring, similar, unrelated), `sequence` (omission, jumping, repetition, reversal, wrong_part). An Output with no receiver needs `no_receiver_reason` (for example, it leaves the model's boundary).

## Writing for the reader
`potential-variability-summary.md` is read by people who have never seen FRAM or this skill. Lead with what was analysed and the main plausible variations in plain words ("the scan may be late when the queue is long, and the loan record then waits"). Then: what was left out and why; the departures from the book (plausible only, background functions excluded); proposed changes to the model and where they went; background functions reconsidered; upstream sources handed to the next step; the known actual variability used. Say that the judgements were proposed by Claude and confirmed by the analyst, and that "plausible" is not "likely" and not a finding that something will happen.

## Honesty rules
- Plausible means could happen, not will happen. Never rank or rate significance here; that belongs to Step 3.
- Every plausible variation names its source. Unknown is not none: if no source can be named, say so and raise it.
- Departures from the book are stated in every output.
- Never add a function, aspect or coupling. Proposals go back to the skill that owns them.
- Do not let a known incident or a named scenario narrow what is judged plausible.
- Never copy personal data into any file.

## Common failure modes

| Failure | What to do instead |
|---|---|
| The Output is judged in the abstract | Judge it per receiver, by the aspect it arrives as |
| Upstream variability analysed here | List it as an upstream source for Step 3 |
| "Imprecise" given for a wrong but tidy Output | Say precision is judged against the true need; offer wrong object |
| A detailed look applied, or skipped, without asking | Ask the analyst every time |
| A missing piece of information becomes a vague "external" source only | Also record the proposed aspect or coupling |
| A cause reaches an excluded background function and the analysis moves on | Stop and ask: keep, qualify or promote |
| Only the known incident is characterised | Start from it, then look wider |
| Claude says a function is done | Only the analyst confirms |

## The script

Write this to `pv_tools.py` with Write before step 2. Standard library only.

```python
#!/usr/bin/env python3
"""FRAM potential variability tools (Step 2, potential variability).

  prepare   build potential-variability.json: couplings, start checklist, header
  start     add a function record (outputs, receivers, empty guide words)
  check     structure and completeness checks; reports errors, warnings, gate readiness
  render    write potential-variability.md (readable tables, upstream handover)

Standard library only. The checks are mechanical: they never judge whether a
judgement is right, only whether the record is complete and consistent.
"""
import argparse, json, re, sys

ASPECTS = ["input", "precondition", "resource", "control", "time"]
SIMPLE = ["too_early", "on_time", "too_late", "not_at_all",
          "precise", "acceptable", "imprecise"]
NOMINAL = {"on_time", "precise"}          # no source needed when plausible
ELABORATE = {
    "timing_duration": ["too_short", "too_long", "too_fast", "too_slow"],
    "force_distance_direction": ["too_little", "too_much", "not_far_enough",
                                 "too_far", "wrong_direction", "wrong_type"],
    "wrong_object": ["neighbouring", "similar", "unrelated"],
    "sequence": ["omission", "jumping", "repetition", "reversal", "wrong_part"],
}
TYPES = {"technological", "human", "organisational"}
WORDS = {k: k.replace("_", " ") for k in SIMPLE}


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
    outs = []
    for fn in desc.get("functions", []):
        for it in items(fn, "output"):
            outs.append((fn["function"], it.get("label", "")))
    res = []
    for fn in desc.get("functions", []):
        for asp in ASPECTS:
            for it in items(fn, asp):
                if asp == "time" and it.get("timing") not in (None, "", "sequence"):
                    continue
                lab = it.get("label", "")
                for (src, olab) in outs:
                    if norm(olab) == norm(lab):
                        res.append({"from": src, "output": olab, "to": fn["function"],
                                    "aspect": asp, "basis": "exact" if olab == lab else "normalised"})
    return res


# ---------------------------------------------------------------- prepare
def cmd_prepare(a):
    desc, flist = load(a.descriptions), load(a.function_list)
    wl = load(a.worklist) if a.worklist else None
    tiers, seq, wl_moved = {}, {}, set()
    if wl:
        for e in wl.get("functions", []):
            tiers[e["function"]] = e.get("tier", "")
            seq[e["function"]] = e.get("sequence")
            if e.get("override") and e["override"].get("tier") not in ("Must", "Should", "Could", "Would"):
                wl_moved.add(e["function"])
    checklist = []
    for f in flist.get("functions", []):
        if f.get("disposition", "approved") != "approved":
            continue
        fid, fg = f["id"], f.get("foreground", True)
        if not fg:
            pre, why = False, "background function: excluded by default"
        elif wl:
            t = tiers.get(fid)
            if t in ("Must", "Should", "Could") and fid not in wl_moved:
                pre, why = True, f"worklist tier {t}"
            elif t == "Would":
                pre, why = False, "worklist tier Would"
            else:
                pre, why = False, "not in the worklist, or moved out of it"
        else:
            pre, why = True, "foreground function (no worklist)"
        checklist.append({"function": fid, "name": f.get("name", ""), "foreground": fg,
                          "performed_by": f.get("performed_by", ""),
                          "prefill": pre, "prefill_reason": why,
                          "included": pre, "analyst_reason": "",
                          "sequence": seq.get(fid)})
    inst = (wl or {}).get("instantiation", {}).get("description", "") if wl else ""
    rec = {
        "pv_version": "pv0.1",
        "status": "draft",
        "mode": a.mode,
        "inputs": {
            "function-descriptions.json": desc.get("description_version", ""),
            "function-list.json": flist.get("list_version", ""),
            "variability-worklist.json": (wl or {}).get("worklist_version") if wl else None,
            "evidence-register.json": None, "charter.md": None,
            "couplings_from": "derived from function-descriptions.json (network matching rule)",
        },
        "instantiation": {"description": inst, "used_for_judgements": False},
        "departures": [
            {"id": "likelihood", "what": "Each guide word is judged plausible or not plausible only. "
             "Hollnagel (2012) Ch. 6 gives default likelihoods by function type (Tables 6.1 to 6.4); "
             "they are not used, for simplicity (analyst decision)."}],
        "checklist_confirmed": {"by": "", "date": "", "note": ""},
        "checklist": checklist,
        "couplings": derive_couplings(desc),
        "known_actual": [],
        "known_actual_none_reason": "",
        "functions": [],
        "proposed": [],
        "background_reviews": [],
        "gate": {"decision": "undecided", "by": "", "date": "", "reason": ""},
    }
    save(rec, a.out)
    inc = sum(1 for c in checklist if c["included"])
    print(f"Wrote {a.out}: {len(checklist)} functions on the checklist ({inc} pre-ticked), "
          f"{len(rec['couplings'])} couplings derived.")


# ---------------------------------------------------------------- start
def empty_entry():
    return {"plausible": None, "meaning": "", "sources": [], "reason": ""}


def cmd_start(a):
    rec, desc = load(a.record), load(a.descriptions)
    fid = a.function
    if any(f["function"] == fid for f in rec["functions"]):
        sys.exit(f"{fid} already has a record.")
    cl = {c["function"]: c for c in rec["checklist"]}
    if fid not in cl or not cl[fid]["included"]:
        sys.exit(f"{fid} is not ticked on the checklist.")
    dfn = next((f for f in desc["functions"] if f["function"] == fid), None)
    if dfn is None:
        sys.exit(f"{fid} is not in the descriptions.")
    outputs = []
    for it in items(dfn, "output"):
        recv = [{"to": c["to"], "aspect": c["aspect"],
                 "simple": {k: empty_entry() for k in SIMPLE}, "elaborate": {}}
                for c in rec["couplings"] if c["from"] == fid and norm(c["output"]) == norm(it["label"])]
        outputs.append({"output": it["label"], "receivers": recv, "no_receiver_reason": ""})
    rec["functions"].append({
        "function": fid, "status": "in_progress", "analyst_confirmed": False,
        "type": "", "type_basis": "",
        "near_constant": {"is": False, "reason": ""},
        "sources": {"internal": [], "external": [], "upstream": []},
        "missing_information": {"asked": False, "answer": "", "items": []},
        "known_actual_used": [],
        "considered": {"unusual": "", "beneficial": ""},
        "outputs": outputs,
        "detailed_look": {"asked": False, "groups": [], "analyst_said": ""},
        "flags": [], "rounds": []})
    save(rec, a.record)
    n = sum(len(o["receivers"]) for o in outputs)
    print(f"Started {fid}: {len(outputs)} output(s), {n} output-to-receiver pair(s).")


# ---------------------------------------------------------------- check
def cmd_check(a):
    rec = load(a.record)
    E, W, NR = [], [], []           # errors, warnings, not ready for the gate
    desc = load(a.descriptions) if a.descriptions else None
    flist = load(a.function_list) if a.function_list else None

    if rec.get("mode") not in ("prospective", "retrospective"):
        E.append("mode must be 'prospective' or 'retrospective'.")
    if desc and rec["inputs"].get("function-descriptions.json") != desc.get("description_version"):
        E.append("inputs: function-descriptions.json version does not match the file.")
    if flist and rec["inputs"].get("function-list.json") != flist.get("list_version"):
        E.append("inputs: function-list.json version does not match the file.")
    if rec.get("instantiation", {}).get("used_for_judgements") is not False:
        E.append("instantiation.used_for_judgements must be false: potential variability is not narrowed by a scenario.")
    deps = {d.get("id") for d in rec.get("departures", [])}
    if "likelihood" not in deps:
        E.append("departures: the 'likelihood' departure (plausible / not plausible only) must be stated.")

    # checklist
    cl = {c["function"]: c for c in rec.get("checklist", [])}
    if flist:
        for f in flist.get("functions", []):
            if f.get("disposition", "approved") == "approved" and f["id"] not in cl:
                E.append(f"checklist: {f['id']} is in the function list but not on the checklist.")
    for c in cl.values():
        if c["included"] != c["prefill"] and not c.get("analyst_reason"):
            E.append(f"checklist: {c['function']} was changed from its pre-fill without a reason "
                     "(write 'None stated' if none was given).")
    bg_out = [c["function"] for c in cl.values() if not c["foreground"] and not c["included"]]
    if bg_out and "background_excluded" not in deps:
        E.append("departures: background functions are excluded (" + ", ".join(bg_out) +
                 ") but the 'background_excluded' departure is not stated.")
    if not rec.get("checklist_confirmed", {}).get("by"):
        NR.append("The analyst has not confirmed the start checklist.")

    included = {f for f, c in cl.items() if c["included"]}
    recs = {f["function"]: f for f in rec.get("functions", [])}
    for fid in recs:
        if fid not in included:
            E.append(f"{fid}: has a record but is not ticked on the checklist.")
    for fid in sorted(included):
        if fid not in recs:
            NR.append(f"{fid}: ticked but not yet started.")

    # known actual variability
    ka = {k["id"]: k for k in rec.get("known_actual", [])}
    if rec.get("mode") == "retrospective" and not ka and not rec.get("known_actual_none_reason"):
        E.append("Retrospective mode needs known actual variability, or known_actual_none_reason.")
    for k in ka.values():
        for fld in ("function", "what", "source"):
            if not k.get(fld):
                E.append(f"known_actual {k.get('id')}: '{fld}' is empty.")

    prop = {p["id"]: p for p in rec.get("proposed", [])}
    for p in prop.values():
        kind = p.get("kind")
        if kind not in ("aspect", "coupling", "function"):
            E.append(f"proposed {p['id']}: kind must be aspect, coupling or function.")
        want = "fram-function-verification" if kind == "function" else "fram-function-description"
        if p.get("send_to") != want:
            E.append(f"proposed {p['id']}: a proposed {kind} goes to {want}.")
        if p.get("disposition") not in ("open", "send_back", "declined"):
            E.append(f"proposed {p['id']}: disposition must be open, send_back or declined.")
        elif p["disposition"] == "open":
            NR.append(f"proposed {p['id']}: awaiting the analyst's decision.")
        elif not p.get("reason"):
            E.append(f"proposed {p['id']}: decided without a reason (write 'None stated').")

    bgr = {}
    for b in rec.get("background_reviews", []):
        bgr.setdefault(b.get("function"), []).append(b)
        if b.get("decision") not in ("open", "keep", "qualify", "promote"):
            E.append(f"background review of {b.get('function')}: decision must be open, keep, qualify or promote.")
        elif b["decision"] == "open":
            NR.append(f"background review of {b.get('function')}: awaiting the analyst's decision.")
        elif not b.get("reason"):
            E.append(f"background review of {b.get('function')}: decided without a reason.")

    for fid, fr in recs.items():
        P = f"{fid}: "
        confirmed = fr.get("status") == "confirmed"
        if confirmed != bool(fr.get("analyst_confirmed")):
            E.append(P + "status 'confirmed' and analyst_confirmed must go together (set only on the analyst's word).")
        if fr.get("status") not in ("in_progress", "confirmed"):
            E.append(P + "status must be in_progress or confirmed.")
        if not confirmed:
            NR.append(P + "not yet confirmed by the analyst.")
        if fr.get("type") not in TYPES:
            E.append(P + "type must be technological, human or organisational.")
        if not fr.get("type_basis"):
            E.append(P + "type_basis is empty (say what the type was read from).")
        for fl in fr.get("flags", []):
            d = fl.get("disposition")
            if d not in ("open", "accepted", "resolved"):
                E.append(P + "flag disposition must be open, accepted or resolved.")
            elif confirmed and d == "open":
                E.append(P + "confirmed with a flag still 'open' (record it as accepted with the analyst's reason).")
            elif d in ("accepted", "resolved") and not fl.get("reason"):
                E.append(P + "flag closed without a reason (write 'None stated').")
        rounds = fr.get("rounds", [])
        for i, r in enumerate(rounds, 1):
            if r.get("n") != i:
                E.append(P + "rounds must be numbered 1, 2, 3 in order.")
                break
            for fld in ("proposal_summary", "analyst_said", "response", "changes"):
                if not r.get(fld):
                    E.append(P + f"round {i} has an empty '{fld}' (write 'None stated' or 'No change').")
        if confirmed and not rounds:
            E.append(P + "confirmed with no recorded round.")

        for kid in fr.get("known_actual_used", []):
            if kid not in ka:
                E.append(P + f"cites known actual variability {kid}, which does not exist.")
        if confirmed:
            for k in ka.values():
                if k.get("function") == fid and k["id"] not in fr.get("known_actual_used", []):
                    E.append(P + f"known actual variability {k['id']} is for this function but is not used.")

        nc = fr.get("near_constant", {})
        if nc.get("is"):
            if not nc.get("reason"):
                E.append(P + "marked near-constant without a reason.")
            continue

        src = fr.get("sources", {})
        ids = {}
        for kind in ("internal", "external", "upstream"):
            for s in src.get(kind, []):
                if s.get("id") in ids:
                    E.append(P + f"source id {s.get('id')} is used twice.")
                ids[s.get("id")] = (kind, s)
                if not s.get("text"):
                    E.append(P + f"source {s.get('id')} has no text.")
                if kind == "upstream" and not s.get("from"):
                    E.append(P + f"upstream source {s.get('id')} must name the function it comes from.")
                bg = s.get("traces_to_background")
                if bg:
                    if bg in cl and cl[bg]["foreground"]:
                        W.append(P + f"source {s['id']} traces to {bg}, which is a foreground function.")
                    elif bg in cl and not cl[bg]["included"] and bg not in bgr:
                        E.append(P + f"source {s['id']} traces to excluded background function {bg}, "
                                 "but there is no background review (safety net).")

        mi = fr.get("missing_information", {})
        if not mi.get("asked") or not mi.get("answer"):
            E.append(P + "the missing-information question has not been asked and answered.")
        for it in mi.get("items", []):
            sid, pid = it.get("source_id"), it.get("proposed_id")
            if ids.get(sid, ("",))[0] != "external":
                E.append(P + f"missing information '{it.get('text', '')}' must be recorded as an external source.")
            if pid not in prop or prop[pid].get("kind") not in ("aspect", "coupling"):
                E.append(P + f"missing information '{it.get('text', '')}' needs a proposed aspect or coupling.")

        cons = fr.get("considered", {})
        for k in ("unusual", "beneficial"):
            if not cons.get(k):
                E.append(P + f"considered.{k} is empty (write 'None identified' if that is the finding).")

        dl = fr.get("detailed_look", {})
        if not dl.get("asked"):
            (E if confirmed else NR).append(P + "the analyst has not been asked about a detailed look.")
        for g in dl.get("groups", []):
            if g not in ELABORATE:
                E.append(P + f"unknown elaborate group '{g}'.")

        if desc:
            dfn = next((f for f in desc["functions"] if f["function"] == fid), None)
            labels = {norm(i["label"]) for i in items(dfn, "output")} if dfn else set()
            have = {norm(o["output"]) for o in fr.get("outputs", [])}
            for miss in labels - have:
                E.append(P + f"output '{miss}' in the descriptions is not characterised.")
        for o in fr.get("outputs", []):
            O = P + f"output '{o['output']}': "
            exp = {(c["to"], c["aspect"]) for c in rec.get("couplings", [])
                   if c["from"] == fid and norm(c["output"]) == norm(o["output"])}
            got = {(r["to"], r["aspect"]) for r in o.get("receivers", [])}
            for (t, asp) in exp - got:
                E.append(O + f"receiver {t} ({asp}) has no entry.")
            for (t, asp) in got - exp:
                E.append(O + f"receiver {t} ({asp}) is not a coupling in the record.")
            if not o.get("receivers") and not o.get("no_receiver_reason"):
                E.append(O + "has no receiver and no no_receiver_reason.")
            for r in o.get("receivers", []):
                R = O + f"to {r['to']} ({r['aspect']}): "
                groups = [("simple", SIMPLE, r.get("simple", {}))]
                for g in dl.get("groups", []):
                    groups.append((g, ELABORATE.get(g, []), r.get("elaborate", {}).get(g, {})))
                for gname, keys, block in groups:
                    for k in keys:
                        e = block.get(k)
                        lab = f"{gname}/{k}" if gname != "simple" else k
                        if not e or e.get("plausible") is None:
                            (E if confirmed else NR).append(R + f"'{lab.replace('_', ' ')}' not yet judged.")
                            continue
                        if e["plausible"] is True:
                            if not e.get("meaning"):
                                E.append(R + f"'{lab}' is plausible but has no meaning for the receiver.")
                            if k not in NOMINAL and not e.get("sources"):
                                E.append(R + f"'{lab}' is plausible but names no source.")
                            for s in e.get("sources", []):
                                if s not in ids:
                                    E.append(R + f"'{lab}' cites source {s}, which this function does not list.")
                        elif e["plausible"] is False:
                            if not e.get("reason"):
                                E.append(R + f"'{lab}' is not plausible but has no reason.")
                        else:
                            E.append(R + f"'{lab}': plausible must be true or false.")
                for g in r.get("elaborate", {}):
                    if g not in dl.get("groups", []):
                        W.append(R + f"elaborate group '{g}' is filled in but not in detailed_look.groups.")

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
    names = {c["function"]: c["name"] for c in rec["checklist"]}
    L = [f"# Potential variability ({rec['pv_version']}, {rec['status']})", "",
         f"Mode: {rec['mode']}. Judgements are plausible / not plausible only "
         "(see departures). Method: Hollnagel (2012), Ch. 6.", "", "## Departures from the book", ""]
    for d in rec["departures"]:
        L.append(f"- {d['what']}")
    L += ["", "## Functions analysed", "", "| Function | Included | Why |", "|---|---|---|"]
    for c in rec["checklist"]:
        why = c["analyst_reason"] or c["prefill_reason"]
        L.append(f"| {c['function']} {c['name']} | {'yes' if c['included'] else 'no'} | {why} |")
    up = []
    for fr in rec["functions"]:
        fid = fr["function"]
        L += ["", f"## {fid} {names.get(fid, '')}", "",
              f"Type: {fr['type']} ({fr['type_basis']}). Status: {fr['status']}."]
        if fr["near_constant"]["is"]:
            L.append(f"Output treated as near-constant: {fr['near_constant']['reason']}")
            continue
        L += ["", "**Sources**", ""]
        for kind in ("internal", "external", "upstream"):
            for s in fr["sources"][kind]:
                extra = f" (from {s['from']})" if kind == "upstream" else ""
                L.append(f"- {s['id']} {kind}{extra}: {s['text']}")
                if kind == "upstream":
                    up.append((fid, s))
        for o in fr["outputs"]:
            for r in o["receivers"]:
                L += ["", f"**{o['output']}** → {r['to']} {names.get(r['to'], '')} (as {r['aspect']})", "",
                      "| Guide word | Plausible? | Meaning for the receiver / reason | Source |", "|---|---|---|---|"]
                rows = [(WORDS[k], r["simple"].get(k, {})) for k in SIMPLE]
                for g in fr["detailed_look"]["groups"]:
                    for k in ELABORATE[g]:
                        rows.append((f"{g.replace('_', ' ')}: {k.replace('_', ' ')}",
                                     r.get("elaborate", {}).get(g, {}).get(k, {})))
                for lab, e in rows:
                    p = {True: "plausible", False: "not plausible"}.get(e.get("plausible"), "not judged")
                    txt = e.get("meaning") if e.get("plausible") else e.get("reason", "")
                    L.append(f"| {lab} | {p} | {txt} | {', '.join(e.get('sources', []))} |")
            if not o["receivers"]:
                L.append(f"\n**{o['output']}**: no receiver. {o['no_receiver_reason']}")
        L += ["", f"Unusual variability: {fr['considered']['unusual']}",
              f"Beneficial variability: {fr['considered']['beneficial']}"]
    L += ["", "## Handover to Step 3: upstream sources", "",
          "| At function | From function | Source |", "|---|---|---|"]
    for fid, s in up:
        L.append(f"| {fid} | {s['from']} | {s['text']} |")
    L += ["", "## Proposed changes to the model (not made here)", "",
          "| Id | Kind | From | Proposal | Goes to | Decision |", "|---|---|---|---|---|---|"]
    for p in rec["proposed"]:
        L.append(f"| {p['id']} | {p['kind']} | {p.get('from_function', '')} | {p['text']} | "
                 f"{p['send_to']} | {p['disposition']}: {p.get('reason', '')} |")
    L += ["", "## Background functions reconsidered", ""]
    for b in rec["background_reviews"]:
        L.append(f"- {b['function']} (cause from {b.get('cause_from', '')}): {b['decision']}. {b.get('reason', '')}")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote {a.out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    q = sp.add_parser("prepare")
    q.add_argument("descriptions"); q.add_argument("function_list")
    q.add_argument("--worklist"); q.add_argument("--mode", required=True, choices=["prospective", "retrospective"])
    q.add_argument("--out", default="potential-variability.json")
    q = sp.add_parser("start")
    q.add_argument("record"); q.add_argument("descriptions"); q.add_argument("function")
    q = sp.add_parser("check")
    q.add_argument("record"); q.add_argument("--descriptions"); q.add_argument("--function-list")
    q = sp.add_parser("render")
    q.add_argument("record"); q.add_argument("--out", default="potential-variability.md")
    a = ap.parse_args()
    {"prepare": cmd_prepare, "start": cmd_start, "check": cmd_check, "render": cmd_render}[a.cmd](a)


if __name__ == "__main__":
    main()
```