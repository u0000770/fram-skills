---
name: "fram-consequences"
description: "Gated FRAM Step 4: turns aggregation findings into a plain story: problems, when they arise, monitoring (visibility, comprehension, controllability), damping, then other remedies, each with owner and success measure."
---

# FRAM consequences, gated (aggregation findings in, an agreed story of problems and responses out)

**Skill version:** 0.1.0
**Method reference:** Hollnagel (2012), *FRAM*, Chapter 8 (the consequences of the analysis: elimination, prevention, protection and facilitation; monitoring; damping). The book prescribes no output for Step 4. This skill's story structure, its order and its monitoring framing are its own, are listed as departures, and are stated in the story.

## What this skill is for

It produces one agreed **story** in five parts, plus a close:

1. **Problems**: specific variations of particular functions that can lead to the outcome the charter is about (P1, P2...).
2. **When they arise**: the key aspects of the instances (conditions, loop states, practice gaps) that switch the problems on (K1, K2...).
3. **Monitoring**: for each problem, can it be **seen** (visibility), **understood** for what it leads to (comprehension), and **acted on in time** (controllability)? Plus what to watch (M1, M2...).
4. **Damping**: making the variation smaller where it starts, or protecting what already damps it (D1, D2...).
5. **Where damping is not enough**: facilitation, protection, prevention, elimination, in that order (R1, R2...).
- **Close**: an answer to each charter question; what the analysis does not cover.

Every response links to numbered problems, and every damping or remedy has an owner, a success measure ("how we will know it helped") and what it might disturb elsewhere. Chapter 8's warning applies: a partial fix has side effects.

It **does not** change the model or the aggregation results, and does not write the full report (a later report skill assembles that).

## Roles: who decides what

The analyst decides at every gate. Claude proposes first, with evidence from the files, responds to feedback and records. Claude never confirms an item itself. Owners and existing adaptations are always marked **proposed** until the analyst confirms or names them, because Claude cannot know who owns what, or how people absorb variation in practice.

## Inputs

**Required** (stop without them):

| File | Produced by | Used for |
|---|---|---|
| `charter.md` | fram-charter | The questions to answer; "How significance is judged" (ranking); audience and format of the output; points still to be agreed |
| `aggregation-integration.json` and every `aggregation-<I>.json` | fram-aggregation (auto or guided) | Starting variations, routes, meeting points, time order, dampers, unknown breaks |
| `instantiations.json` | fram-instantiation | Conditions, loop states and roles of each instance |
| `potential-variability.json` | fram-potential-variability | Why each variation happens (sources), function type, beneficial variability |
| `function-descriptions.json` | fram-function-description | Controls, Resources and Preconditions: what could be changed, who knows what |

**Optional:** `function-list.json` (who performs each function), `variability-worklist.json` (dampers named at screening), `evidence-register.json` (evidence to cite), `decision-log.md`.

Nothing else is read. Readable summaries and working files from earlier skills duplicate these.

## Where state lives

Files in the analysis folder. Copy attached inputs there first.

- `cons_tools.py`: the script at the end of this file, written out once per run with Write.
- `candidates.json`: evidence gathered by the script for Claude's proposals. It proposes nothing by itself.
- `consequences.json`: **the record**, the single source of truth (format below). Claude writes proposals and the analyst's decisions into it with Edit or Write.
- `consequences-story.md`: the story, written by `render`.
- `decision-log.md`: shared and append only, rows in the same form (# | AI proposed | Human decision | Reason given) under the gate line "Gate G7 (consequences)". Quote the analyst; "None stated" if no reason; never rewrite earlier rows.

## Procedure

### G0. Inputs
Say in one sentence what is about to happen. Write `cons_tools.py`, then run `python3 -I cons_tools.py inventory --folder .` and show its table.
- **Missing (exit 2):** say what, which skill produces it, and **stop**.
- **Something to ask about (exit 1):** aggregation results not accepted, charter not accepted, or versions out of step. Ask **once** whether to go on. If the analyst goes on, record it in `start_conditions` so the story opens with it. Never reconcile versions yourself.
- Then run `candidates` and `init`, and record G0: `python3 -I cons_tools.py gate G0 --decision accept --by "<name>" --reason "<their words>"`.

### G1. Problems
Read `candidates.json`. Propose a numbered, ranked list of problems. Each one is **a specific variation of a particular function** (or a Precondition that is not produced), not a general theme. For each:
- `title` in plain words; `function`; `variation` (how it varies, from the guide words selected in aggregation, in plain words);
- `why`: the sources from potential variability and the conditions behind the selection;
- `significance`: the specific point in the charter's "How significance is judged" that it threatens. If none, say so; it may not belong in the list;
- `instances` and `recurs`.

**Rank** by: threat to the charter's standard first, then recurrence across instances, then the number of meeting points fed (`feeds_meeting_at`). Look at intended unmet Preconditions (`intended_in`) too: intended in practice can still fall short of the charter's standard. Do not merge distinct functions into one problem. Do not drop a candidate silently: list any you leave out, with the reason.

Show the list and ask the analyst to confirm, change, drop, add, merge or re-rank. Record each decision in the item (`status`: confirmed, changed, dropped, added; `analyst_reason`; "None stated" if none given). Ranks of kept problems run 1..n. Record G1.

### G2. When the problems arise
Propose key aspects from `key_aspects` in the candidates: the conditions, loop states and practice gaps that switch the problems on. Say what each adds compared with the baseline (`effect`). Link each one to problems. The analyst confirms or changes them. Record G2.

### G3. Responses, one problem at a time, in rank order
For each kept problem, propose and agree in turn:

**a. Monitoring** (one `monitoring` response per problem):
- **Visibility**: can anyone see this variation when it happens? Use `visibility_evidence`: who receives the Output, and whether any receiver takes it as a Control or Precondition, where a check could notice it.
- **Comprehension**: would whoever sees it understand what it leads to downstream? Use the receiving functions' Controls (`receiving_function_controls`) and what they are for.
- **Controllability**: can someone act in time, before the routes meet? Use `controllability_evidence`: steps between the problem and each meeting point, and the functions in between. Zero steps means no time to act.
- Give each a level (good, partial, poor, unknown) and a basis, then the `indicator`: what to watch, and where.

**b. Damping**: reduce the variation at its source (`reduce_upstream`), or keep what already damps it (`protect_existing`), using `damper_leads`: uncredited dampers from aggregation, dampers in the baseline, dampers named at screening, beneficial variability. Place it where controllability allows.

**c. Where damping is not enough**: facilitation first, then protection, prevention, elimination. Propose these only where damping cannot reach, or the consequence is too serious to leave to damping.

Every damping action and remedy has `action`, `owner` (`owner_basis`: proposed, or analyst), `success_measure`, `may_disturb`, and links to one or more problems. One response may serve several problems. Loop on each problem until the analyst says it is done, then go on to the next. Record G3 when every kept problem has monitoring and at least one damping action or remedy (`check` enforces this).

### G4. Close and sign-off
Propose an answer to each charter question (`close.charter_answers`), drawn only from the agreed parts. Then list in `close.unknowns` and `close.limitations`:
- unstudied functions that pass variation on;
- pending model changes;
- the charter's points still to be agreed;
- whether the instances are observed, reconstructed or hypothetical.

Write `title` and a three-sentence `summary` for a reader who has never seen FRAM. Then run `check`, fix every error, `render`, and send `consequences-story.md`. Ask the analyst to accept, modify or reject, with a one-line reason, and record it with `gate G4`. Re-render so the story shows the decision. Append the decision-log rows (one per gate, quoting the analyst), and **stop**. Offer the report skill as the next step; do not start it.

**Changing an earlier gate** after a later one is decided: `gate <G> ... --reopen`. Later gates return to undecided and must be passed again.

## consequences.json (the record)

```json
{
  "cons_version": "c0.1", "skill": "fram-consequences", "skill_version": "0.1.0", "status": "draft | accepted | rejected",
  "title": "", "summary": "", "start_conditions": [""], "inputs": {}, "charter_title": "", "charter_questions": [""],
  "departures": [{"id": "", "what": ""}],
  "problems": [{"id": "P1", "rank": 1, "title": "", "function": "F11", "variation": "", "why": "", "significance": "",
                "instances": ["I1"], "recurs": true, "status": "proposed | confirmed | changed | dropped | added", "analyst_reason": ""}],
  "key_aspects": [{"id": "K1", "what": "", "effect": "", "problems": ["P2"], "instances": ["I2"], "status": "", "analyst_reason": ""}],
  "responses": [
    {"id": "M1", "part": "monitoring", "problems": ["P1"], "status": "",
     "visibility": {"level": "good | partial | poor | unknown", "basis": ""}, "comprehension": {"level": "", "basis": ""},
     "controllability": {"level": "", "basis": ""}, "indicator": ""},
    {"id": "D1", "part": "damping", "kind": "reduce_upstream | protect_existing", "problems": ["P2"], "status": "",
     "action": "", "owner": "", "owner_basis": "proposed | analyst", "success_measure": "", "may_disturb": ""},
    {"id": "R1", "part": "remedy", "category": "facilitation | protection | prevention | elimination", "problems": ["P1"], "status": "",
     "action": "", "owner": "", "owner_basis": "", "success_measure": "", "may_disturb": ""}],
  "close": {"charter_answers": [{"question": "", "answer": "", "status": ""}], "unknowns": [""], "limitations": [""]},
  "gates": {"G0": {"decision": "undecided | accept | modify | reject", "by": "", "date": "", "reason": ""}}
}
```

## Writing for the reader

The story goes to the charter's audience; for a public briefing, write for a general reader. Plain words, function names before ids, no FRAM jargon in titles or actions. Actions are things a person can do ("write each order down"), not principles ("improve communication"). Keep each item short. The story always opens with any `start_conditions`, and always ends with what it does not cover and the departures.

## Honesty rules

- Every problem traces to a starting variation, or an unmet Precondition, in the aggregation results. Never invent one the analysis did not find; if the analyst adds one, mark it `added` with their reason.
- Significance cites the charter's own test. Do not import a different standard.
- Owners are `proposed` until the analyst names or confirms them.
- Say where unstudied functions or pending changes limit a response.
- Uncredited dampers from aggregation are leads, not proven dampers. Say so when building on one.
- Never change an input file. Never copy personal data into any file.

## Common failure modes

| Failure | What to do instead |
|---|---|
| Problems as themes ("communication") | A specific variation of a particular function |
| Jumping to remedies before monitoring and damping | Follow the order: monitoring, damping, then remedies only where damping is not enough |
| A response with no problem, or a problem with no response | Link every response; `check` enforces coverage |
| Owner stated as fact | Mark `proposed` until the analyst confirms |
| Success measure that cannot be observed | Say what someone would see or count |
| Ignoring side effects | Fill `may_disturb`; "None expected" only after thinking about it |
| Re-deciding an earlier gate silently | Use `--reopen`; later gates must be passed again |

## The script

Write this to `cons_tools.py` with Write at G0. Standard library only.

```python
#!/usr/bin/env python3
"""FRAM consequences tools (Step 4: managing performance variability), gated version.

  inventory   list the inputs, versions and status; exit 2 if a required input is missing
  candidates  gather evidence for Claude's proposals into candidates.json (problems, key aspects,
              monitoring evidence, damper leads, charter questions); proposes nothing by itself
  init        write consequences.json, the record, from candidates.json (all items 'proposed')
  check       completeness, linking and coverage checks on consequences.json
  render      write consequences-story.md (the five-part story) from consequences.json
  gate        record the analyst's decision at a gate (G0 to G4)

Standard library only. Claude proposes the content, the analyst decides at each gate; the script
gathers evidence, keeps the numbering and links straight, checks coverage and writes the story.
"""
import argparse, json, os, re, sys
from datetime import date

SKILL_VERSION = "0.1.0"
GATES = ["G0", "G1", "G2", "G3", "G4"]
REMEDY_CATS = ["facilitation", "protection", "prevention", "elimination"]
STATUSES = ["proposed", "confirmed", "changed", "dropped", "added"]
KEPT = ("confirmed", "changed", "added")
VCC = ["visibility", "comprehension", "controllability"]
LEVELS = ["good", "partial", "poor", "unknown"]

DEPARTURES = [
    {"id": "structure", "what": "Hollnagel (2012) prescribes no output for Step 4. This skill's story (problems, key aspects of the "
     "instances, monitoring, damping, then elimination, prevention, protection and facilitation) is its own design."},
    {"id": "order", "what": "Chapter 8 lists the conventional responses first. This skill leads with monitoring and damping, following "
     "Chapter 8's argument that performance variability should be managed, mainly by damping, rather than eliminated."},
    {"id": "vcc", "what": "Monitoring is assessed as visibility, comprehension and controllability. This framing is the skill's own; "
     "the book speaks of monitoring and indicators, and of knowing the current state and having a means of intervention."},
    {"id": "remedy_order", "what": "Conventional responses are listed facilitation, protection, prevention, elimination (least to most "
     "disruptive); the book lists elimination first."},
    {"id": "ranking", "what": "Problems are ranked by the charter's test of significance first, then recurrence across instances, then "
     "the number of meeting points they feed. The book gives no ranking."},
    {"id": "qualitative", "what": "No scores or likelihoods. Assessments are qualitative (good, partial, poor, unknown)."},
]

# --------------------------------------------------------------------------- helpers

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(obj, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def readtext(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def charter_parts(text):
    """Pull the title, status, objectives, significance and outputs sections from charter.md."""
    def section(name):
        m = re.search(rf"^##\s+{name}[^\n]*\n(.*?)(?=^##\s|\Z)", text, re.S | re.M | re.I)
        return m.group(1).strip() if m else ""
    title = (re.search(r"^#\s+(.+)$", text, re.M) or [None, ""])[1]
    status = (re.search(r"\*\*Status:\*\*\s*(.+)", text) or [None, ""])[1].strip()
    version = (re.search(r"\*\*Version:\*\*\s*(.+)", text) or [None, ""])[1].strip()
    obj = section("Objectives")
    questions = [re.sub(r"\s+", " ", q).strip() for q in re.findall(r"^\s*\d+\.\s+(.+?)(?=^\s*\d+\.|\Z)", obj, re.S | re.M)]
    return {"title": title, "status": status, "version": version, "questions": questions,
            "significance": section("How significance is judged"), "outputs": section("Outputs"),
            "scope": section(r"Scope"), "to_be_agreed": section("Points still to be agreed")}


def fnames(desc, flist=None):
    names, who = {}, {}
    if flist:
        for f in flist.get("functions", []):
            fid = f.get("id") or f.get("function")
            if fid:
                names[fid] = f.get("name", "")
                who[fid] = f.get("performed_by", "")
    for f in desc.get("functions", []):
        names.setdefault(f["function"], f.get("name", ""))
    return names, who


def label(fid, names):
    return f"{fid} {names.get(fid, '')}".strip()


def split_cp(cid):
    m = re.match(r"(.+?)>(.+?):(\w+):(.*)", cid)
    return (m.group(1), m.group(2), m.group(3), m.group(4)) if m else (cid, "", "", "")


# --------------------------------------------------------------------------- inventory

REQUIRED = [("charter.md", "fram-charter", "the questions to answer and how significance is judged"),
            ("aggregation-integration.json", "fram-aggregation", "findings across instances"),
            ("instantiations.json", "fram-instantiation", "conditions, switches and loop states of each instance"),
            ("potential-variability.json", "fram-potential-variability", "why each variation happens (sources), function type, beneficial variability"),
            ("function-descriptions.json", "fram-function-description", "Controls, Resources and Preconditions: what can be changed and who knows what")]
OPTIONAL = [("function-list.json", "who performs each function (visibility, owners)"),
            ("variability-worklist.json", "dampers named at screening"),
            ("evidence-register.json", "evidence to cite in recommendations"),
            ("decision-log.md", "append this run's rows")]


def agg_files(folder):
    integ = load(os.path.join(folder, "aggregation-integration.json"))
    return integ, {i: load(os.path.join(folder, f"aggregation-{i}.json")) for i in integ["instances"]
                   if os.path.exists(os.path.join(folder, f"aggregation-{i}.json"))}


def cmd_inventory(a):
    f = a.folder
    missing, ask = [], []
    print("| File | Status | Note |\n|---|---|---|")
    for name, by, why in REQUIRED:
        ok = os.path.exists(os.path.join(f, name))
        print(f"| `{name}` | {'found' if ok else 'MISSING'} | {'' if ok else f'from {by}; needed for {why}'} |")
        if not ok:
            missing.append(name)
    if os.path.exists(os.path.join(f, "aggregation-integration.json")):
        integ, recs = agg_files(f)
        for i in integ["instances"]:
            ok = i in recs
            print(f"| `aggregation-{i}.json` | {'found, ' + recs[i]['status'] if ok else 'MISSING'} | |")
            if not ok:
                missing.append(f"aggregation-{i}.json")
        if integ.get("status") != "accepted" or any(r.get("status") != "accepted" for r in recs.values()):
            ask.append("the aggregation results are not accepted by the analyst (status: "
                       + ", ".join(sorted({integ.get('status')} | {r.get('status') for r in recs.values()})) + ")")
        if os.path.exists(os.path.join(f, "potential-variability.json")):
            pv = load(os.path.join(f, "potential-variability.json"))
            if integ["inputs"].get("potential-variability.json") != pv.get("pv_version"):
                ask.append(f"aggregation was built on potential variability {integ['inputs'].get('potential-variability.json')}, "
                           f"the file is {pv.get('pv_version')}")
        for key, fname, vkey in (("instantiations.json", "instantiations.json", "inst_version"),
                                 ("function-descriptions.json", "function-descriptions.json", "description_version")):
            if os.path.exists(os.path.join(f, fname)):
                v = load(os.path.join(f, fname)).get(vkey)
                if integ["inputs"].get(key) != v:
                    ask.append(f"aggregation was built on {key} {integ['inputs'].get(key)}, the file is {v}")
        if integ.get("pending_proposals"):
            print(f"\nPending model changes (named in the story): {', '.join(integ['pending_proposals'])}")
    if os.path.exists(os.path.join(f, "charter.md")):
        ch = charter_parts(readtext(os.path.join(f, "charter.md")))
        print(f"\nCharter: {ch['title']} ({ch['version']}, {ch['status']}); {len(ch['questions'])} questions")
        if "accept" not in ch["status"].lower():
            ask.append(f"the charter is '{ch['status']}', not accepted")
        if not ch["significance"]:
            ask.append("the charter has no 'How significance is judged' section: problems will be ranked by recurrence only")
        if ch["to_be_agreed"]:
            print("Charter points still to be agreed are carried into the story's limitations.")
    for name, why in OPTIONAL:
        print(f"| opt `{name}` | {'found' if os.path.exists(os.path.join(f, name)) else 'not supplied'} | {why} |")
    if ask:
        print("\nTo ask about once before starting:")
        for x in ask:
            print(f"- {x}")
    if missing:
        print(f"\nREQUIRED INPUT MISSING: {', '.join(missing)}. Do not start.")
        sys.exit(2)
    sys.exit(1 if ask else 0)


# --------------------------------------------------------------------------- candidates

def pv_function(pv, fid):
    for f in pv.get("functions", []):
        if f["function"] == fid:
            return f
    return {}


def pv_receiver(pvf, output, to):
    for o in pvf.get("outputs", []):
        if o.get("output", "").strip().lower() == output.strip().lower():
            for r in o.get("receivers", []):
                if r.get("to") == to:
                    return r
    return {}


def cmd_candidates(a):
    f = a.folder
    integ, recs = agg_files(f)
    inst = load(os.path.join(f, "instantiations.json"))
    pv = load(os.path.join(f, "potential-variability.json"))
    desc = load(os.path.join(f, "function-descriptions.json"))
    flist = load(os.path.join(f, "function-list.json")) if os.path.exists(os.path.join(f, "function-list.json")) else None
    wl = load(os.path.join(f, "variability-worklist.json")) if os.path.exists(os.path.join(f, "variability-worklist.json")) else None
    ch = charter_parts(readtext(os.path.join(f, "charter.md")))
    names, who = fnames(desc, flist)
    dmap = {d["function"]: d for d in desc.get("functions", [])}
    baseline = integ.get("baseline")
    # ---- problems: starting variations grouped by (function, output), or by unmet Precondition
    groups = {}
    for iid, rec in recs.items():
        sel = {e["coupling"]: e for e in rec["actual"]}
        order = {fn: int(s) for s, fs in (rec.get("order") or {}).items() for fn in fs}
        conv = rec["results"]["converging"]
        for seed in rec["results"]["seeds"]:
            src, to, asp, out = split_cp(seed)
            if src == "(unmet)":
                u = next((x for x in rec["unmet_preconditions"] if x["function"] == to), {})
                key = ("unmet", to, u.get("precondition", out))
                kind, fn, output = "unmet_precondition", to, u.get("precondition", out)
            else:
                e = sel.get(seed, {})
                key = ("var", src, e.get("output", out))
                kind, fn, output = "variation", src, e.get("output", out)
            g = groups.setdefault(key, {"kind": kind, "function": fn, "output": output, "receivers": [], "instances": {},
                                        "feeds_meeting_at": {}, "loops": [], "controllability": []})
            e = sel.get(seed, {})
            g["receivers"].append({"instance": iid, "to": to, "aspect": asp, "timing": e.get("timing", "not produced"),
                                   "precision": e.get("precision", "not produced"), "basis": e.get("basis", ""),
                                   "conditions": [rec["conditions"][c] for c in e.get("conditions_used", [])
                                                  if isinstance(c, int) and c < len(rec["conditions"])],
                                   "confidence": e.get("confidence", "")})
            g["instances"].setdefault(iid, rec.get("role", ""))
            for c in conv:
                if seed in c["seeds"]:
                    g["feeds_meeting_at"].setdefault(c["function"], []).append(iid)
                    for rt in c["routes"]:
                        if rt["seed"] == seed:
                            path_fns = []
                            for cid in rt["path"]:
                                s2, t2, _, _ = split_cp(cid)
                                path_fns.append(t2)
                            o_from = order.get(fn if kind == "variation" else to)
                            o_to = order.get(c["function"])
                            g["controllability"].append({"instance": iid, "meeting_at": c["function"],
                                                         "steps_between": (o_to - o_from) if (o_from is not None and o_to is not None) else None,
                                                         "functions_between": [x for x in path_fns[:-1]]})
            for la in rec["results"].get("loop_amplification", []):
                if any(r["seed"] == seed for r in la["routes"]):
                    g["loops"].append({"instance": iid, "function": la["function"]})
    # intended unmet Preconditions are not starting variations, but they may still fall short of the
    # charter's standard; show them so Claude can judge them against it
    for iid, rec in recs.items():
        for u in rec.get("unmet_preconditions", []):
            if not u.get("counted"):
                key = ("unmet", u["function"], u["precondition"])
                g = groups.setdefault(key, {"kind": "unmet_precondition", "function": u["function"], "output": u["precondition"],
                                            "receivers": [], "instances": {}, "feeds_meeting_at": {}, "loops": [], "controllability": []})
                g["receivers"].append({"instance": iid, "to": u["function"], "aspect": "precondition", "timing": "not produced",
                                       "precision": "not produced", "basis": f"intended at instantiation: {u.get('analyst_note','')}",
                                       "conditions": [], "confidence": ""})
                g.setdefault("intended_in", []).append(iid)
                g["instances"].setdefault(iid, rec.get("role", ""))
    problems = []
    for key, g in groups.items():
        seen_c = set()
        g["controllability"] = [c for c in g["controllability"]
                                if not ((c["instance"], c["meeting_at"]) in seen_c or seen_c.add((c["instance"], c["meeting_at"])))]
        fn = g["function"]
        pvf = pv_function(pv, fn) if g["kind"] == "variation" else {}
        sources = pvf.get("sources") or {}
        rec_meanings = []
        for r in g["receivers"]:
            pr = pv_receiver(pvf, g["output"], r["to"]) if pvf else {}
            for w in (r["timing"], r["precision"]):
                m = ((pr.get("simple") or {}).get(w) or {})
                if m and w not in ("on_time", "precise"):
                    rec_meanings.append({"to": r["to"], "word": w, "meaning": m.get("meaning", ""), "sources": m.get("sources", [])})
        # visibility evidence: who receives this Output, and as which aspect
        receivers_model = sorted({(r["to"], r["aspect"]) for r in g["receivers"]})
        checks = [{"function": t, "aspect": asp, "note": "receives it as a Control or Precondition, so a check could notice it"}
                  for t, asp in receivers_model if asp in ("control", "precondition")]
        problems.append({
            "key": "|".join(key), "kind": g["kind"], "intended_in": g.get("intended_in", []), "function": fn, "function_name": names.get(fn, ""),
            "output": g["output"], "performed_by": who.get(fn, ""),
            "function_type": pvf.get("type", ""), "instances": g["instances"],
            "in_baseline": baseline in g["instances"], "recurs": len(g["instances"]) > 1,
            "receivers": g["receivers"], "meanings": rec_meanings,
            "sources": {k: v for k, v in sources.items() if v} if isinstance(sources, dict) else sources,
            "feeds_meeting_at": g["feeds_meeting_at"], "loops": g["loops"],
            "visibility_evidence": {"receivers": [{"function": t, "aspect": asp} for t, asp in receivers_model], "checks": checks},
            "controllability_evidence": g["controllability"],
            "receiving_function_controls": {t: [i.get("label") for i in ((dmap.get(t, {}).get("aspects") or {}).get("control") or {}).get("items", [])]
                                            for t, _ in receivers_model}})
    problems.sort(key=lambda p: (not p["recurs"], -len(p["feeds_meeting_at"]), p["function"]))
    # ---- key aspects of the instances
    aspects = []
    inst_by = {i["id"]: i for i in inst.get("instances", [])}
    for iid, rec in recs.items():
        for n, c in enumerate(rec.get("conditions", [])):
            drives = sorted({p["key"] for p in problems for r in p["receivers"] if r["instance"] == iid and c in r["conditions"]})
            aspects.append({"instance": iid, "role": rec.get("role", ""), "kind": "condition", "what": c, "drives_problems": drives})
        for lp, v in (rec.get("loops") or {}).items():
            aspects.append({"instance": iid, "role": rec.get("role", ""), "kind": "loop", "what": f"{lp}: {v.get('resolution')}",
                            "drives_problems": sorted({p["key"] for p in problems if any(l["instance"] == iid for l in p["loops"])})})
        for u in rec.get("unmet_preconditions", []):
            aspects.append({"instance": iid, "role": rec.get("role", ""), "kind": "unmet_precondition",
                            "what": f"{u['function']} runs without '{u['precondition']}'"
                                    + (f" (analyst note: {u['analyst_note']})" if u.get("analyst_note") else " (no analyst note)"),
                            "drives_problems": [p["key"] for p in problems if p["kind"] == "unmet_precondition" and p["function"] == u["function"]
                                                and iid in p["instances"]]})
        i = inst_by.get(iid, {})
        if i.get("switches"):
            aspects.append({"instance": iid, "role": rec.get("role", ""), "kind": "switches", "what": json.dumps(i["switches"], ensure_ascii=False), "drives_problems": []})
    # ---- damper leads
    leads = []
    for iid, rec in recs.items():
        for n in rec.get("claude_notes", []):
            if n.get("kind") == "potential_damper":
                leads.append({"source": f"aggregation {iid}: uncredited damper", "function": n.get("ref"), "text": n.get("text")})
    for c in integ.get("dampers_all", []):
        leads.append({"source": "aggregation: damps in every instance", "function": split_cp(c)[1], "text": c})
    if baseline:
        for l in recs.get(baseline, {}).get("results", {}).get("damping_links", []):
            leads.append({"source": f"aggregation: damps in baseline {baseline}", "function": split_cp(l)[1], "text": l})
    if wl:
        for fw in wl.get("functions", []):
            for d in fw.get("damped_by", []) or []:
                leads.append({"source": "screening: damped_by", "function": fw.get("function"), "text": str(d)})
    for fw in pv.get("functions", []):
        ben = (fw.get("considered") or {}).get("beneficial", "")
        if ben and ben.lower() not in ("none identified", "none"):
            leads.append({"source": "potential variability: beneficial variability", "function": fw["function"], "text": ben})
    unknowns = {"unstudied_passing_up": integ.get("unknown_passing_up", {}),
                "pending_model_changes": integ.get("pending_proposals", []),
                "charter_points_to_be_agreed": ch["to_be_agreed"]}
    out = {"generated": date.today().isoformat(), "skill_version": SKILL_VERSION,
           "inputs": {**integ.get("inputs", {}), "aggregation-integration.json": integ.get("status"), "charter": f"{ch['version']} {ch['status']}"},
           "charter": ch, "baseline": baseline, "instances": {i: {"name": r.get("name"), "role": r.get("role"), "conditions": r.get("conditions")} for i, r in recs.items()},
           "problems": problems, "key_aspects": aspects, "damper_leads": leads,
           "hubs": integ.get("hubs", []), "unknowns": unknowns, "function_names": names}
    save(out, os.path.join(f, "candidates.json"))
    print(f"wrote candidates.json: {len(problems)} candidate problems "
          f"({sum(1 for p in problems if p['recurs'])} recur across instances), {len(aspects)} instance aspects, "
          f"{len(leads)} damper leads, {len(ch['questions'])} charter questions")


# --------------------------------------------------------------------------- init

def cmd_init(a):
    f = a.folder
    cand = load(os.path.join(f, "candidates.json"))
    if os.path.exists(os.path.join(f, "consequences.json")) and not a.force:
        print("consequences.json exists; use --force to start again (the old record is kept as consequences.prev.json)")
        sys.exit(1)
    if os.path.exists(os.path.join(f, "consequences.json")):
        os.replace(os.path.join(f, "consequences.json"), os.path.join(f, "consequences.prev.json"))
    rec = {"cons_version": "c0.1", "skill": "fram-consequences", "skill_version": SKILL_VERSION, "status": "draft",
           "title": "", "inputs": cand["inputs"], "charter_title": cand["charter"]["title"],
           "charter_questions": cand["charter"]["questions"],
           "departures": DEPARTURES, "start_conditions": [],
           "problems": [], "key_aspects": [], "responses": [],
           "close": {"charter_answers": [{"question": q, "answer": "", "status": "proposed"} for q in cand["charter"]["questions"]],
                     "unknowns": [], "limitations": []},
           "gates": {g: {"decision": "undecided", "by": "", "date": "", "reason": ""} for g in GATES}}
    save(rec, os.path.join(f, "consequences.json"))
    print("wrote consequences.json (empty record). Claude now proposes the problems at G1.")


# --------------------------------------------------------------------------- check

def cmd_check(a):
    rec = load(os.path.join(a.folder, "consequences.json"))
    E, W = [], []
    P = {p["id"]: p for p in rec["problems"]}
    kept = {i for i, p in P.items() if p.get("status") in KEPT}
    ids = [p["id"] for p in rec["problems"]]
    if len(ids) != len(set(ids)):
        E.append("problem ids are not unique")
    for p in rec["problems"]:
        if p.get("status") not in STATUSES:
            E.append(f"{p['id']}: status '{p.get('status')}' is not one of {STATUSES}")
        for k in ("title", "function", "variation", "why", "significance"):
            if not (p.get(k) or "").strip():
                (E if p.get("status") in KEPT else W).append(f"{p['id']}: '{k}' is empty")
        if p.get("status") in ("changed", "dropped", "added") and not (p.get("analyst_reason") or "").strip():
            E.append(f"{p['id']}: {p['status']} without a reason from the analyst ('None stated' if none given)")
    ranks = sorted(p.get("rank") for p in rec["problems"] if p.get("status") in KEPT)
    if ranks and ranks != list(range(1, len(ranks) + 1)):
        E.append(f"ranks of kept problems should run 1..{len(ranks)}; found {ranks}")
    for k in rec["key_aspects"]:
        if not k.get("problems"):
            W.append(f"{k['id']}: key aspect linked to no problem")
        for pid in k.get("problems", []):
            if pid not in P:
                E.append(f"{k['id']}: links to unknown problem {pid}")
    covered = {}
    for r in rec["responses"]:
        rid = r.get("id", "?")
        part = r.get("part")
        if part not in ("monitoring", "damping", "remedy"):
            E.append(f"{rid}: part must be monitoring, damping or remedy")
        for pid in r.get("problems", []):
            if pid not in P:
                E.append(f"{rid}: links to unknown problem {pid}")
            elif r.get("status") in KEPT:
                covered.setdefault(pid, set()).add(part)
        if not r.get("problems"):
            E.append(f"{rid}: linked to no problem")
        if r.get("status") not in STATUSES:
            E.append(f"{rid}: status '{r.get('status')}' is not valid")
        if r.get("status") in ("changed", "dropped", "added") and not (r.get("analyst_reason") or "").strip():
            E.append(f"{rid}: {r['status']} without a reason from the analyst")
        if part == "monitoring":
            for v in VCC:
                x = r.get(v) or {}
                if x.get("level") not in LEVELS:
                    E.append(f"{rid}: {v} level must be one of {LEVELS}")
                if not (x.get("basis") or "").strip():
                    E.append(f"{rid}: {v} has no basis")
            if not (r.get("indicator") or "").strip():
                E.append(f"{rid}: no indicator (what to watch, where)")
        else:
            if part == "remedy" and r.get("category") not in REMEDY_CATS:
                E.append(f"{rid}: category must be one of {REMEDY_CATS}")
            if part == "damping" and r.get("kind") not in ("reduce_upstream", "protect_existing"):
                E.append(f"{rid}: damping kind must be reduce_upstream or protect_existing")
            for k in ("action", "owner", "success_measure", "may_disturb"):
                if not (r.get(k) or "").strip():
                    (E if r.get("status") in KEPT else W).append(f"{rid}: '{k}' is empty")
            if r.get("owner") and r.get("owner_basis") not in ("proposed", "analyst"):
                E.append(f"{rid}: owner_basis must be 'proposed' or 'analyst'")
    for pid in kept:
        parts = covered.get(pid, set())
        if "monitoring" not in parts:
            E.append(f"{pid}: no kept monitoring assessment")
        if not parts & {"damping", "remedy"}:
            E.append(f"{pid}: no kept damping or remedy: every problem needs a response")
    for n, c in enumerate(rec["close"]["charter_answers"], 1):
        if not (c.get("answer") or "").strip():
            (E if rec["gates"]["G4"]["decision"] != "undecided" else W).append(f"charter question {n} has no answer yet")
    for g in GATES:
        d = rec["gates"][g]
        if d["decision"] != "undecided" and not d.get("by"):
            E.append(f"{g}: decision recorded without who decided")
    order_ok = all(GATES.index(g) == 0 or rec["gates"][GATES[GATES.index(g) - 1]]["decision"] not in ("undecided", "reject")
                   for g in GATES if rec["gates"][g]["decision"] not in ("undecided",))
    if not order_ok:
        E.append("a gate was decided before the gate before it")
    if rec["status"] == "accepted" and E:
        E.append("marked accepted while errors remain")
    for e in E:
        print("ERROR  " + e)
    for w in W:
        print("warn   " + w)
    print(f"{len(E)} errors, {len(W)} warnings")
    sys.exit(1 if E else 0)


# --------------------------------------------------------------------------- render

def cmd_render(a):
    f = a.folder
    rec = load(os.path.join(f, "consequences.json"))
    cand = load(os.path.join(f, "candidates.json")) if os.path.exists(os.path.join(f, "candidates.json")) else {}
    names = cand.get("function_names", {})
    iname = {i: (v.get("name") or i) for i, v in (cand.get("instances") or {}).items()}
    kept_p = sorted([p for p in rec["problems"] if p.get("status") in KEPT], key=lambda p: p.get("rank", 99))
    resp = [r for r in rec["responses"] if r.get("status") in KEPT]
    st = rec["status"]
    g4 = rec["gates"]["G4"]
    L = [f"# {rec.get('title') or 'What could go wrong, and what to do about it'}", "",
         f"**Status: {st.upper()}.**" + (f" Accepted by {g4['by']} on {g4['date']}." if st == "accepted"
                                         else " Proposals by Claude; the analyst's decisions so far are recorded at each gate."), ""]
    if rec.get("start_conditions"):
        L += ["**Read with care:** " + " ".join(rec["start_conditions"]), ""]
    if rec.get("summary"):
        L += [rec["summary"], ""]
    L += ["## 1. Problems", "", "Specific ways particular steps vary that can lead to the outcome the analysis is about.", ""]
    for p in kept_p:
        L += [f"**{p['id']}. {p['title']}**", "",
              f"- *Where:* {label(p['function'], names)}. *How it varies:* {p['variation']}",
              f"- *Why it happens:* {p['why']}",
              f"- *Why it matters:* {p['significance']}"]
        if p.get("instances"):
            L.append(f"- *Seen in:* {'; '.join(iname.get(i, i) for i in p['instances'])}" + (" (every situation examined)" if p.get("recurs") else ""))
        L.append("")
    L += ["## 2. When these problems arise", "", "The conditions in the situations examined that switch the problems on.", ""]
    for k in [k for k in rec["key_aspects"] if k.get("status") in KEPT]:
        L.append(f"- **{k['id']}. {k['what']}**: {k.get('effect', '')} (problems {', '.join(k.get('problems', []))})")
    L += ["", "## 3. Monitoring: can the problem be seen, understood and acted on in time?", ""]
    for p in kept_p:
        for r in [r for r in resp if r["part"] == "monitoring" and p["id"] in r["problems"]]:
            L += [f"**{p['id']}. {p['title']}**", "",
                  f"- *Visibility ({r['visibility']['level']}):* {r['visibility']['basis']}",
                  f"- *Comprehension ({r['comprehension']['level']}):* {r['comprehension']['basis']}",
                  f"- *Controllability ({r['controllability']['level']}):* {r['controllability']['basis']}",
                  f"- *What to watch:* {r['indicator']}", ""]
    def resp_block(rs):
        out = []
        for r in rs:
            tag = r.get("category") or ("protect what already works" if r.get("kind") == "protect_existing" else "make the step less variable")
            owner = r["owner"] + (" (proposed)" if r.get("owner_basis") == "proposed" else "")
            out += [f"**{r['id']}. {r['action']}** ({tag}; for {', '.join(r['problems'])})", "",
                    f"- *Owner:* {owner}",
                    f"- *How we will know it helped:* {r['success_measure']}",
                    f"- *What it might disturb:* {r['may_disturb']}", ""]
        return out
    L += ["## 4. Damping: making the variation smaller where it starts", ""]
    L += resp_block([r for r in resp if r["part"] == "damping"]) or ["None proposed.", ""]
    L += ["## 5. Where damping is not enough: facilitation, protection, prevention, elimination", ""]
    rem = sorted([r for r in resp if r["part"] == "remedy"], key=lambda r: REMEDY_CATS.index(r.get("category", "elimination")))
    L += resp_block(rem) or ["None needed beyond damping.", ""]
    L += ["## Answers to the questions this work set out to answer", ""]
    for n, c in enumerate(rec["close"]["charter_answers"], 1):
        L += [f"**{n}. {c['question']}**", "", c.get("answer") or "*Not yet answered.*", ""]
    if rec["close"].get("unknowns") or rec["close"].get("limitations"):
        L += ["## What this does not cover", ""]
        L += [f"- {u}" for u in rec["close"].get("unknowns", []) + rec["close"].get("limitations", [])]
        L.append("")
    L += ["## How this was produced", "",
          "Functional Resonance Analysis Method (Hollnagel, 2012). Claude proposed each part; the analyst decided at each stage "
          "and every decision is in the decision log. Departures from the book:", ""]
    L += [f"- {d['what']}" for d in rec["departures"]]
    with open(os.path.join(f, "consequences-story.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print(f"wrote consequences-story.md: {len(kept_p)} problems, {len([r for r in resp if r['part'] != 'monitoring'])} responses")


# --------------------------------------------------------------------------- gate

def cmd_gate(a):
    p = os.path.join(a.folder, "consequences.json")
    rec = load(p)
    i = GATES.index(a.gate)
    if i > 0 and rec["gates"][GATES[i - 1]]["decision"] in ("undecided", "reject"):
        print(f"refused: {GATES[i - 1]} has not been passed")
        sys.exit(1)
    later = [g for g in GATES[i + 1:] if rec["gates"][g]["decision"] != "undecided"]
    if later and not a.reopen:
        print(f"refused: later gates {', '.join(later)} are already decided; use --reopen to reset them (they must be passed again)")
        sys.exit(1)
    for g in later:
        rec["gates"][g] = {"decision": "undecided", "by": "", "date": "", "reason": f"reopened when {a.gate} was decided again"}
        rec["status"] = "draft"
    rec["gates"][a.gate] = {"decision": a.decision, "by": a.by, "date": a.date or date.today().isoformat(),
                            "reason": a.reason or "None stated"}
    if a.gate == "G4":
        rec["status"] = {"accept": "accepted", "modify": "draft", "reject": "rejected"}[a.decision]
    save(rec, p)
    print(f"{a.gate}: {a.decision} by {a.by}; record status {rec['status']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    for c in ("inventory", "candidates", "check", "render"):
        p = sp.add_parser(c); p.add_argument("--folder", default=".")
    p = sp.add_parser("init"); p.add_argument("--folder", default="."); p.add_argument("--force", action="store_true")
    p = sp.add_parser("gate"); p.add_argument("gate", choices=GATES); p.add_argument("--decision", choices=["accept", "modify", "reject"], required=True)
    p.add_argument("--by", required=True); p.add_argument("--reason", default=""); p.add_argument("--date"); p.add_argument("--folder", default=".")
    p.add_argument("--reopen", action="store_true")
    a = ap.parse_args()
    {"inventory": cmd_inventory, "candidates": cmd_candidates, "init": cmd_init, "check": cmd_check,
     "render": cmd_render, "gate": cmd_gate}[a.cmd](a)


if __name__ == "__main__":
    main()
```