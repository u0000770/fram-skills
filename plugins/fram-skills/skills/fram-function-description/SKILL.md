---
name: fram-function-description
description: Interactive, function-by-function description of the approved functions in a FRAM (Functional Resonance Analysis Method) analysis through the six aspects (Input, Output, Precondition, Resource, Control, Time), the last part of Step 1. For each approved function Claude proposes all six aspects from the evidence, the analyst checks them and gives feedback, Claude reflects on the feedback and revises, and this repeats until the analyst decides the function is complete, which may be before Claude thinks it is. A closing pass then checks state names and states that occur for one function only, and the analyst decides what each means. Use this whenever the person has an approved function list from the verification step and wants to describe, characterise or "amplify" the functions, fill in a FRAM frame or the six aspects, or asks what comes after verification, even if they do not name the aspects. Also use it to revise a function's description after evidence changes.
---

# FRAM function description (approved list in, six-aspect descriptions out)

**Skill version:** 0.2.0 (0.2.0: standard opening; files in `FRAM-<name>/03-description/`)
**Method reference:** Hollnagel (2012), FRAM, Chapter 5, "The Six Aspects" and "Issues in the Description of Functions". The next skill is `fram-network-diagram`, which links the described functions.

## Opening (every run)

1. **Say what this is, in three lines at most:** "This skill is the last part of Step 1: it describes each approved function through its six aspects (Input, Output, Precondition, Resource, Control, Time), one function at a time, with you deciding. It needs the charter, `02-verification/function-list.json` (approved) and `01-discovery/evidence-register.json`. It will write `function-descriptions.json`, its readable view and `description-summary.md` to `FRAM-<name>/03-description/`."
2. **Find the analysis folder.** The analysis lives in one folder, `FRAM-<name>/`, with one sub-folder per step and the shared `decision-log.md` at the top (map below). If the name is not known from earlier files or the conversation, ask once ("tea" gives `FRAM-tea/`).
   - **Linked to the person's computer** (mcp__remote-devices__ tools are present and a folder is connected): the analysis folder is `<connected folder>/FRAM-<name>/`. Create it and `03-description/` if they are missing.
   - **Not linked:** use `FRAM-<name>/` in Claude's workspace, and take inputs from attachments.
3. **Confirm the inputs.** Look first in the earlier steps' sub-folders, then in attachments. Show one table: each required and optional input, found or missing, its version and its status. If a required input is missing, say which skill produces it and stop. If one is not agreed, or was built on a different version, say so, ask once whether to go on, and log the answer.
4. **Work in the workspace.** Scripts run in Claude's workspace. Write any script this skill embeds to `fram-tools/`, beside `FRAM-<name>/` and never inside it, and run scripts from this step's sub-folder, giving earlier steps' files by relative path (for example `../00-charter/charter.md`). When the analysis folder is on the person's computer, first copy the inputs this step needs into the same layout in the workspace.
5. **Write outputs to `03-description/`** and append to `FRAM-<name>/decision-log.md`. Shared files stay where they were first made and are updated there (for example `01-discovery/evidence-register.json`). When linked, copy this step's outputs back to the person's folder at every save point, not only at the end. Never write outside `FRAM-<name>/`, and never copy scripts into it.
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

The approved list says which functions exist. This skill describes each one by up to six aspects, so that how the functions can be related is stated in the model and not assumed. The result is a frame for each function in the form of Hollnagel's Table 5.2, plus a record of how each description was reached.

The work is done **one function at a time**. For each function Claude proposes all six aspects together from the evidence. The analyst checks them and gives feedback. Claude reflects on the feedback and revises. This repeats until **the analyst** decides the function is complete. The analyst may decide that before Claude thinks it is complete, and that is allowed provided what Claude still thinks is open is recorded.

This skill describes. It does not describe variability, draw couplings or order the functions. The method derives the potential relations from matching the aspect descriptions, and order is only meaningful in an instantiation.

## Roles: who decides what

The analyst decides. Claude proposes from evidence, reflects, records and checks. Claude never fills an aspect to make a frame look finished, never declares a function complete, and never adds, removes or renames a function in the approved list.

## Preconditions

- An accepted charter (`00-charter/charter.md`) and the decision log.
- `02-verification/function-list.json` from `fram-function-verification`, with a logged gate at which functions were approved, and `01-discovery/evidence-register.json`. If there is no approved list, offer the verification skill and stop.
- Only functions with disposition `approved` are described. Held and rejected functions are not.
- If a description file exists and its `based_on_list` is not the current list version, say the descriptions are stale and ask the analyst how to proceed. Do not edit silently.

## Where state lives

Files in `FRAM-<name>/03-description/` (see Opening), written with Write (never Bash heredocs), except the shared files named below:

- `function-descriptions.json`: the descriptions, every round, the cross-function decisions and the gate (formats in `references/description-format.md`)
- `../01-discovery/evidence-register.json`: shared, and updated where it is. If the analyst's knowledge adds evidence, register it as testimony (origin "Analyst", independence group `analyst`) and raise `register_version` first, then cite it.
- `function-descriptions.md`: readable view, generated by `scripts/description_tools.py views`. Run the skill's script from `03-description/`: `python3 -I <skill folder>/scripts/description_tools.py check ../01-discovery/evidence-register.json ../02-verification/function-list.json function-descriptions.json`; `views` takes the same three files
- `description-summary.md`: the plain-language summary (template in `references/summary-template.md`)
- `../decision-log.md`: shared, append only (format in `references/decision-log-format.md`)

## Procedure

### 1. Open and set up
Say in one sentence what is about to happen. Read the charter, register, approved list and log. Create `function-descriptions.json` with one entry per approved function, status `not_started`. Tell the analyst: any function can go first; the usual choice is a function central to the charter's objectives; foreground functions need at least an Input and an Output, and background functions may be described more lightly. Ask which function to start with and the order they want, defaulting to the list order. Read `references/aspect-guide.md` before the first proposal.

### 2. One function at a time

**a. Open the function.** Say its name, whether it is foreground, who performs it, and what evidence the list cites for it. Re-read those sources for this function and do not rely on the list's notes. If the function is thinly evidenced (inferred, one origin only, not validated, or only the analyst's own account), ask the analyst one open question **before** showing any proposal: "What do you already know about what starts this, what it produces, and what it needs?" Record the answer. If the function is well evidenced, go straight to the proposal.

**b. Propose all six aspects together** in the frame (`references/proposal-format.md`). Every described item has a short noun-phrase name for a state or thing, a source and location, and an `inferred` mark if no source describes it. Where the sources are silent, say "Not defined initially" and give the reason. Do not fill a cell to complete the frame. Reuse the exact name of a state already used for another function when it is the same state. Flag a borderline classification at most once, with the test from the guide (Input or Precondition; consumed Resource or Execution Condition). Mention when a Control rests only on sources that show how the work is meant to be done.

**c. The analyst gives feedback**, aspect by aspect, in their own words. Record it as said.

**d. Reflect.** Say what you changed and why. Say which other aspects or functions the feedback affects, for example a renamed state used elsewhere. If the feedback conflicts with the evidence, say so once, plainly, and then follow the analyst's decision and record the conflict. If the feedback adds knowledge of how the work is done, register it as testimony first and cite it. Update the file, record the round (`proposal_summary`, `analyst_said`, `reflection`, `changes`), run `scripts/description_tools.py check`, and show the revised frame.

**e. Repeat c and d until the analyst says the function is complete.** At each round, list what you think is still open, in a few plain lines. Do not push for completion and do not stop early on your own judgement. If the analyst completes the function while items you flagged are open, record each as an open item with disposition `accepted` and the reason they gave ("None stated" if none). Then set `status: complete` and `analyst_complete: true`.

**f. Save and move on.** Confirm the function is saved, then ask which function is next.

### 3. Closing pass across the functions
When every approved function is complete (or the analyst chooses to stop), run the check and read `references/closing-pass-guide.md`. Report in plain words:
1. state names written more than one way, and near-identical names that may be one state;
2. states named for only one function: **named but not produced** by any function (a candidate missing function, or something taken as stable), and **produced but not used** by any function (often an edge of the model).

Ask the analyst for a decision on each (AskUserQuestion, up to four at a time, no option recommended): a proposed function, assumed stable, outside the boundary, or an accepted edge, each with a reason. A proposed function goes in `proposed_functions`. If the analyst wants it in the model it is **returned to verification**: the approved list must change there, with a new list version, and this skill never adds it. Descriptions then need rechecking against the new version.

### 4. Gate
Ask the analyst to approve the set of descriptions, hold it, or leave it undecided, and record the answer. Run the check and report gate readiness, which lists exactly what is incomplete. Generate the readable view, write `description-summary.md`, run the check again, and hand the files over as in Opening step 6.

### 5. Save and stop
Say where things stand: how many functions are described, how many were completed with items left open, how many items are inferred, how many Controls rest only on how the work is meant to be done, the functions proposed and where they went. **Then stop.** Offer the next step, `fram-network-diagram`, which links the functions into a network. Do not start it.

## Changes after approval
Changing evidence, a function, or a description after the gate is a change request. State what changes and which descriptions it affects, raise the description version, repeat the loop for the affected functions, and log it. Never edit an approved description silently.

## Honesty rules

- An empty aspect is a result. Fabricating plausible cells makes the model look complete and is not allowed.
- Inferred items are marked as inferred and given a reason. They are never promoted to described without a source.
- Disagreement between sources is kept visible and not resolved.
- A Control taken from a procedure shows how the work is meant to be done, not how it is done. Say so.
- The analyst's own account is evidence, recorded as one person's testimony. When it is the only support and the analyst also completes the function, say that nothing independent confirms it.
- The analyst can complete a function while Claude's flagged items are open. That is the analyst's call and is recorded, not blocked.
- Never copy personal data into any file.

## Writing for the reader
`description-summary.md` and the readable view are read by people who have never seen this skill. Use plain headings and prose, and keep codes and internal vocabulary out of the summary. The JSON files and the decision log are the internal record. `references/example-summary.md` shows the intended result.

## Common failure modes

| Failure | What to do instead |
|---|---|
| Six cells filled because the frame looks bare | Write "Not defined initially" with the reason |
| An activity written as an aspect ("Scan the item") | Name the state or thing ("Item registered as returned") |
| Time spent debating Input versus Precondition | Flag once with the test, take the analyst's call, move on |
| The same state named two ways in two functions | Reuse one name; the check flags near-matches |
| Claude says a function is complete | Only the analyst can; record their words |
| A missing function added to the list from here | Record a proposed function and return it to verification |
| Feedback that conflicts with the evidence is silently absorbed | Say so once, follow the analyst, record both |
| Variability, couplings or order slipped into the description | Leave them for the later steps |

## Reference files

- `references/aspect-guide.md`: what each aspect is, the tests between near-neighbours, naming, foreground and background, when to leave an aspect empty
- `references/proposal-format.md`: how to present a function's frame and a reflection
- `references/closing-pass-guide.md`: consistency and states that occur for one function only
- `references/description-format.md`: the JSON format
- `references/summary-template.md`, `references/example-summary.md`
- `references/decision-log-format.md`: the shared decision log format
- `examples/`: the three JSON files for the hypothetical example
- `scripts/description_tools.py`: `check` and `views`