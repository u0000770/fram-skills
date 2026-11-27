---
name: fram-charter
description: Interactive intake that captures, challenges and records the charter (purpose, sponsor, questions, scope, audience, constraints) for a FRAM (Functional Resonance Analysis Method) analysis, and keeps it as a versioned file with a decision log. Use this whenever the user is starting a FRAM analysis, scoping or commissioning an investigation or risk assessment, doing "Step 0", writing terms of reference, or asks what a FRAM analysis should cover, even if they do not say "charter". Also use it to resume or amend an existing charter, because scope changes must be controlled.
---

# FRAM charter (Step 0 intake and keeper)

**Skill version:** 0.3.1 (0.3.1: the example charter is a made-up example; 0.3.0: standard opening; files in `FRAM-<name>/00-charter/`)
**Method reference:** Hollnagel (2012), FRAM, Step 0 "Determine purpose and scope of the analysis" (the four triggers below come from there).

## Opening (every run)

1. **Say what this is, in three lines at most:** "This skill is the first step of a FRAM analysis: it agrees why the analysis is being done, what it must answer and what it covers, and keeps that as a versioned charter. It needs nothing to start (a brief or commissioning email helps). It will write `charter.md` to `FRAM-<name>/00-charter/`, and start the shared `decision-log.md` at the top of `FRAM-<name>/`."
2. **Find the analysis folder.** The analysis lives in one folder, `FRAM-<name>/`, with one sub-folder per step and the shared `decision-log.md` at the top (map below). If the name is not known from earlier files or the conversation, ask once ("tea" gives `FRAM-tea/`).
   - **Linked to the person's computer** (mcp__remote-devices__ tools are present and a folder is connected): the analysis folder is `<connected folder>/FRAM-<name>/`. Create it and `00-charter/` if they are missing.
   - **Not linked:** use `FRAM-<name>/` in Claude's workspace, and take inputs from attachments.
3. **Confirm the inputs.** Look first in the earlier steps' sub-folders, then in attachments. Show one table: each required and optional input, found or missing, its version and its status. If a required input is missing, say which skill produces it and stop. If one is not agreed, or was built on a different version, say so, ask once whether to go on, and log the answer.
4. **Work in the workspace.** Scripts run in Claude's workspace. Write any script this skill embeds to `fram-tools/`, beside `FRAM-<name>/` and never inside it, and run scripts from this step's sub-folder, giving earlier steps' files by relative path (for example `../00-charter/charter.md`). When the analysis folder is on the person's computer, first copy the inputs this step needs into the same layout in the workspace.
5. **Write outputs to `00-charter/`** and append to `FRAM-<name>/decision-log.md`. Shared files stay where they were first made and are updated there (for example `01-discovery/evidence-register.json`). When linked, copy this step's outputs back to the person's folder at every save point, not only at the end. Never write outside `FRAM-<name>/`, and never copy scripts into it.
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

Every later FRAM skill reads the charter: it says why the analysis exists, what it must answer, where its boundary lies and who the report is for. If the charter lives only in conversation, scope drifts silently and nobody can later check whether the report delivered what the sponsor asked for. So this skill does two jobs: it helps the person work out and state the charter, and it keeps the result as a versioned file that is changed only through a recorded decision.

This skill is generic. It works for any subject. The questions and rules below are the skill; the answers belong to the charter file for one project.

## Roles: who decides what

The person is the analyst and the decision-maker. Claude proposes, drafts, challenges and records. Nothing counts as part of the charter until the person has accepted it, and every acceptance is logged with who decided and why. Claude never fills a gap with a plausible guess. An unknown stays visibly unknown.

## Where state lives

Two files in the analysis folder (see Opening): `00-charter/charter.md`, and the shared `decision-log.md` at the top of `FRAM-<name>/`:

- `charter.md`: the current charter (template in `references/charter-template.md`)
- `decision-log.md`: every proposal and decision (format in `references/decision-log-format.md`)

Conversation memory is not reliable across a long, gated process, so the files are the record. Use Write to create them (never Bash heredocs), and hand them over as in Opening step 6.

## Writing the charter: for a reader who has never seen this skill

The charter is a document the sponsor and their colleagues will read without knowing how it was made. It has to make sense on its own, and it should read as a statement of what the work is, not a list of what is missing.

- Use the headings in the template. Open the main sections with plain statements: "The aim of this work is to...", "As currently understood, the objectives are...", "The scope, as currently understood, is...", "The outputs will be...".
- Write plain prose in the third person. Say what the work will do. Lead each section with what is known.
- Keep the skill's internal vocabulary out of the body: no "GAP", no source labels such as "Human (open answer)", no reference to the challenge pass or to gates, and no template or instruction text. The Approach section may say that AI supports the analysis and that a named analyst decides at each stage.
- Unknowns are not hidden, but they live in one place. Where something is undecided, say so in a short plain phrase ("to be agreed") and list it under "Points still to be agreed", worded as a decision the reader can make ("Whether moderation and second marking are included"), not as something that failed to be captured.
- Keep the person's own wording for the objectives and for key terms, because the sponsor must recognise their own request. Where a proposed rewording is undecided, the person's wording stands and the Appendix says so.
- Provenance goes in the Appendix and in the decision log: who supplied what, which entries are AI proposals the person accepted, and the version history. Every entry still has a recorded source; it is not repeated on every line of the body.

**Reader test.** Before presenting a draft, read it as a sponsor who has never heard of FRAM or this skill. Can they say what the work is for, what it covers, what it leaves out, what they will receive, and what they still need to decide? If not, rewrite it. `references/example-charter.md` shows the intended result.

## Procedure

### 0. Check for an existing charter
Look for `00-charter/charter.md` in the analysis folder. If one exists, read it with its decision log and treat the session as a resume or an amendment (see "Change control"). Do not start a second charter alongside it.

### 1. Open and collect what already exists
Say in one sentence what is about to happen. Ask whether the person has anything that already states the request: a commissioning email, terms of reference, a brief. If they attach something, extract a draft of the factual fields and mark each one "from document" or "not found". If nothing exists, go straight to step 2.

### 2. Structured round (facts with a known shape)
Use AskUserQuestion, at most four questions per round, grouped by theme. If that tool is not available, ask the same questions in plain text as a short numbered list. Cover:

1. **Purpose**, using the four triggers from Step 0 of the method: investigate an incident or accident; assess risk (look ahead); understand everyday performance; assess the effect of a change (design, innovation, remedial action). The person may pick one and, in the next step, say it is a combination.
2. **Audience**: just the analyst; a named sponsor; sponsor plus a wider group; public or external.
3. **Report format**: short briefing; full technical report; briefing plus appendix; not decided.
4. **Sensitivity** of the material: public sources only; internal; sensitive (personal, commercial, safety-critical); unknown.

Do not mark any option as recommended. These answers shape the whole analysis, and nudging them defeats the point. Record each answer with source "Human, structured question".

### 3. Open round (judgement and intent): human first
Ask these in plain conversation. **Do not offer your own reading, examples of good answers, or suggested wording until the person has answered.** Showing a polished draft first makes people accept the AI's framing as their own, which is the main way this process can quietly fail.

1. Who is the sponsor, and what decision or action should the report support?
2. What questions must the analysis answer? List as many as you have, in any order.
3. What would a useful answer look like to the sponsor (for example a ranked list, a go/no-go judgement, a set of recommendations with rationale)?
4. Are there pressures or interests that could bear on the findings, such as a wish to show something is robust, a deadline, a reputational stake? These are recorded neutrally as context for reviewers.
5. What is the deadline, and what resources (time, people) are available?
6. Where does the subject begin and end: what is in scope, and what is deliberately out?

If an answer is cut off, ask for the missing part. Keep it on the list of points still to be agreed until it arrives.

Record answers in the person's own words. Where the person says "not known", record that it has not been assessed, which is different from "none". Where the person says there are none, record it as their statement.

### 4. Challenge pass
Only now give Claude's reading. Work through `references/challenge-checklist.md` and report the points found, numbered, each marked **blocking** (the charter would be wrong or unusable without a decision) or **non-blocking**. Raise only what is real; an empty pass is a valid result. Keep the person's wording intact and propose changes separately, never by silently rewriting.

Typical outcomes are a reframed question, a missing criterion, a boundary that needs defining, or a purpose that does not match the questions. A reframe is a proposal. It enters the charter only if the person accepts it, and the log records it as an AI reframe, accepted or rejected.

### 5. Draft the charter
Fill `references/charter-template.md`, following "Writing the charter" above. Every section is filled from what the person said, a document they supplied, or a proposal they accepted. Nothing is invented. Where something is undecided or unknown, say so in plain words in the relevant section and list it under "Points still to be agreed". Record the sources in the Appendix and the decision log, and note the skill version and today's date.

Apply the reader test, then run the skill's `scripts/check_charter.py` on `00-charter/charter.md` and report the result. The script checks that the sections are present and filled, that no template text or internal vocabulary has leaked into the body, and that undecided items are listed. It does not judge the quality of the content.

### 6. Gate
This is a two-part gate. Ask the person for a disposition on the draft: **accept**, **modify** or **reject**, and ask for a one-line reason. If they accept without giving a reason, record "none stated" and say a reason can be added later.

- Part 1, analyst: the person accepts the charter as workable.
- Part 2, sponsor: the sponsor confirms it matches their need. Ask who confirms and record it. If the sponsor is not available, mark the confirmation "pending". That is a valid, visible state and not a failure.

If the disposition is modify, change only what they asked, raise the version number, log it, and ask again.

### 7. Save and stop
Write `charter.md` and `decision-log.md` (Opening step 5), hand them over (Opening step 6), and say plainly what state the gate is in (analyst accepted or not, sponsor confirmed or pending, gaps carried forward). **Then stop at this gate.** Offer the next step (assessing whether the evidence is sufficient to build a function list) but do not start it, and do not begin gathering or listing evidence unless the person asks. Drifting past the gate is how scope and assurance get lost.

## Change control (after acceptance)

Any change to the purpose, questions, scope, criteria, audience or deadline is a change request, not an edit:

1. State the proposed change and what in the existing charter it replaces.
2. Say which downstream work it may invalidate (function lists, variability judgements, findings). List it; do not re-run it.
3. Get the person's disposition and reason, and the sponsor's agreement where the change affects what was commissioned.
4. Increment the version, log the change, and keep the earlier version.

## Evidence and honesty rules

- Mark the source of every entry. If you cannot say where something came from, it does not go in.
- Unknown is not none. Something never given or never examined is "to be agreed" or "not yet assessed" in the charter, and is listed under "Points still to be agreed". Never write "none" for something nobody has looked at.
- Do not resolve a contradiction between the person's answers silently. Show both and ask.
- Do not soften or reword the person's questions so that they become easier for the method to answer. If the method fits them badly, say so in the challenge pass.
- Never ask the person to share anything beyond what the charter needs. If sensitivity is "sensitive" or "unknown", record that personal data needs assessing before any evidence is gathered, and stop short of collecting it.

## Common failure modes

| Failure | What to do instead |
|---|---|
| Claude shows a draft before the person answers the open questions | Hold it back until the open round is complete |
| The person approves quickly with no reason | Log "none stated"; do not treat speed as confirmation |
| The questions are phrased as "find the flaws" | Raise it in the challenge pass as a fit problem with the method and propose a variability-based reframe |
| An undefined word carries the scope ("significant", "in-course") | Ask for a definition and a source, and log both |
| The charter drifts after acceptance | Use change control |
| The session runs on into evidence-gathering | Stop at the gate |
| The charter reads like an internal record: labels such as "GAP", source tags on every line, a list of what is missing | Rewrite it for a sponsor who has never seen this skill; move provenance to the Appendix and unknowns to "Points still to be agreed" |
| Template or instruction text is left in the finished file | Remove it; the checker script flags square-bracket placeholders |

## Reference files

- `references/charter-template.md`: the charter structure to fill
- `references/example-charter.md`: a finished charter in the intended reader-facing style, for illustration only. Never copy its content into another project.
- `references/decision-log-format.md`: how to log proposals and decisions
- `references/challenge-checklist.md`: the points to check in the challenge pass
- `references/worked-example.md`: how one run went, for illustration only
- `scripts/check_charter.py`: structure and readability check of a charter file