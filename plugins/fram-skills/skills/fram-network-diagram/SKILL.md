---
name: fram-network-diagram
description: Build a FRAM (Functional Resonance Analysis Method) network from a set of functions that already have their six aspects described (Input, Output, Precondition, Resource, Control, Time). Finds couplings by matching an Output's state name to another function's Input, Precondition, Resource, Control or Time, then produces a coupling table, a plain summary of what is not connected and why, and, as the user chooses, an HTML network diagram in FRAM hexagon notation, a project file (.xfmv) that opens in the FRAM Model Visualiser (FMV) Community Edition, or both. Use whenever the user mentions FRAM couplings, a FRAM network, FRAM hexagons, linking function descriptions, function-descriptions.json, or asks which functions connect to which, even if they do not say "diagram". Does not describe variability.
---

# FRAM network from function descriptions

Turn described functions into a network. The job is to **show what the descriptions already say**, not to make the network look finished. An empty or sparse result is a valid result. Never invent a coupling, a function, or a state name to fill a gap. The one exception is an *external* in the FMV file (Step 4): a labelled stand-in for the outside of the system, drawn only for a loose end and only when the user chooses it. The user decides when the network is complete; do not call it complete yourself.

Do not describe variability. That is a separate step.

## Rules that shape every step

- **Do not edit the input files.** Problems found in them (a misspelt state, a missing scope area, a function absent from one file) go in a *changes for the description owner* list, written for whoever owns those files.
- **Exact names only.** A coupling exists only where an Output name is the same state as another function's item (see "Matching"). Similar names are listed for the user to decide and are never joined silently, because a wrong join creates a coupling that nobody described.
- **Ask one question at a time, with no option recommended.** Use AskUserQuestion with a single question, neutral wording, no "(Recommended)" label, and options in no preferred order. Where the user would benefit from seeing the facts first (a list of near-matches, say), show the list in a message, then ask about one item.
- Decisions made in conversation apply to that run only. Nothing is stored between runs.

## Inputs and what is read from each

Ask for the folder if the files are not obvious. Two files are required; stop and say what is missing if either is absent.

**`function-descriptions.json`** (required)
- `functions[]`: `function` (id), `status`, `analyst_complete`, and `aspects`.
- `aspects.<input|output|precondition|resource|control|time>`: `state` is `described`, `not_defined` or `assumed_stable`. Only `described` aspects have `items[]`; the others have a `reason`.
- Each item: `label` (the state name used for matching), `tier`, and optionally `kind` (Resource: `consumed` or `execution_condition`) and `timing` (Time: `duration`, `LFT` or another clock/limit value).
- `proposed_functions[]` and `orphans[]`: recorded decisions about functions not yet in the list and about states with no producer or no consumer (`label`, `kind` = `no_producer`/`no_consumer`, `disposition`, `reason`).
- Ignore `rounds`, `support`, `gate` for the network (the gate may be quoted in the summary if asked).

**`function-list.json`** (required): for each `functions[]` entry, `id`, `name`, `description`, `scope_area`, `foreground` (false means a background function). Names and scope areas come only from here.

**`evidence-register.json`** (optional): read only if the user asks which source supports something.

Before matching, check the two files agree: every id in one is in the other, every function has all six aspects, every `described` aspect has items with a non-empty `label`. Record each mismatch as a change for the owner. Carry on with what can be used.

## Step 1: Settle what goes in (ask only if needed)

1. **Functions whose `status` is not `complete`.** If there are any, list them and ask whether to include them. Ask each run; do not assume. If included, mark the hexagon and list them in the summary.
2. **Items whose `tier` is not `evidenced`.** If any exist, list them and ask what the tiers mean and whether couplings that rest on them should be shown. Ask each run. Whatever is decided, mark such couplings in the table and the diagram so they cannot be mistaken for evidenced ones. If there are none (as in the tea example), say nothing about it.
3. **Time items with an unfamiliar `timing` value.** `duration` and clock/limit values (`LFT` and the like) are shown on the function only (see Step 4). A Time item with no `timing`, or with a sequence meaning, is a state name and is matched like the others. If a value is neither, ask.

## Step 2: Matching

Collect every Output item of every included function, and every item in the Input, Precondition, Resource, Control and Time (sequence) aspects. Two names are **the same state** when they are identical after: lower-casing, trimming and collapsing spaces, dropping a trailing full stop, and treating a regular plural as its singular (cup/cups, battery/batteries). Nothing else, so "Tea ready" and "Tea is ready" are *not* the same.

- If two names are the same only because of that normalising (not character-for-character), the coupling is made and marked "matched ignoring case/spacing/plural" in the table, so the user can see the rule at work.
- A function's Output matching its own aspect is a coupling from the function to itself. Keep it, and list it under changes for the owner as worth checking.
- Only items in `described` aspects take part. `not_defined` and `assumed_stable` aspects create nothing.

**Near-matches.** After exact matching, look for names that are *close but not the same* between an Output and an item in another aspect that has no producer (or between two otherwise-unmatched names): same words in a different order, one name contained in the other, one or two words different, small spelling differences. List them all in a message: both names, both functions, the aspect, and why they look close. Then ask about them **one at a time**: join or do not join. A "join" is a coupling marked "joined by your decision" in the table; a "do not join" leaves both names unconnected. Either way add a line to the changes list suggesting the owner align the names. If there are no near-matches, say so in one line. Do not stretch to find some.

## Step 3: Build the model

For every state name that appears (use the form written by the producer, or if none, the first consumer):

- **producers**: functions with it as an Output.
- **consumers**: function plus aspect, for each use.
- A **coupling** is one producer → one consumer-with-aspect. A state with 2 producers and 1 consumer gives 2 couplings; with 1 producer and 3 consumers, 3.
- A state with producers and consumers is **connected**. A state with consumers but no producer is **no producer**. An Output with no consumer is **no consumer**.

Background functions (`foreground: false`) are ordinary functions; nothing about them changes the matching.

**Loose ends.** For every no-producer and no-consumer state, look it up in `orphans[]` (match by the same name rule) and quote its `disposition` and `reason`. If a loose end is **not** on the recorded list, **stop and ask the user** what to do with it, one state at a time, before finishing the summary. Do not write a reason for it yourself. If an `orphans[]` entry turns out to have a producer or consumer after all, do not call it unconnected; put it under changes for the owner. `proposed_functions[]` are not in the network: do not draw them, but name them in the summary with their recorded reason.

**Loops.** Do not list or mark loops unless the user asks. If asked, report each as the ordered chain of functions and states that returns to its start.

## Step 4: Choose the network output, then produce the files

**Ask which network output the user wants**, once the model is built and every loose end is settled. Use AskUserQuestion with one question and these three options in this order, with no recommendation: *HTML diagram*, *FMV file*, *Both*. Ask each run. If the user's request already named one, use it and do not ask. `couplings.md` and `summary.md` are written whichever is chosen, because they are the evidence behind the network.

Write the files to a folder beside the inputs named `fram-network/` (or where the user says) and send them. Never write into the input folder's own files. Read `references/diagram-spec.md` before writing the HTML diagram and `references/fmv-export.md` before writing the FMV file.

**Externals (only when the FMV file is chosen, and only if there are loose ends).** FMV rings any unconnected aspect in red. Many FMV models instead draw the outside of the system as a background function: a grey box that feeds a state in (*source*) or takes it away (*sink*). Offer that as a drawing choice. First show the loose ends in a message, each with its state, whether nothing produces it or nothing uses it, and its recorded `disposition` and `reason` (or what the user said about it in this run), so the choice is informed. Then ask one question with these options in this order, no recommendation: *Draw each as an external*, *Leave them as red rings*, *Let me choose*. For *Let me choose*, ask about each loose end in turn: *External* or *Red ring*. Rules:
- An external is **not** a function from the descriptions. It carries no description of its own beyond the recorded boundary note, and the script labels it as drawn by the exporter. Say so in the summary; never describe what the outside does.
- Only a state that is a real loose end can have one: a source for a state nothing inside produces, a sink for a state nothing inside uses. Never for a Time item shown on the function only.
- If a loose end's recorded disposition says it is a gap or still to be described, say so beside it in the list; draw it as an external only if the user chooses that.
- Leave the `externals` list empty or out if the user chose red rings. Decisions apply to this run only.

1. **`couplings.md`** — the coupling table: one row per coupling with state, from function (id and name), to function (id and name), aspect (Input, Precondition, Resource, Control, Time), match basis (exact / ignoring case-spacing-plural / joined by your decision), and for Resource rows the `kind`. Then a short table of **Time items shown on the function only** (function, text, timing type): these are not couplings.
2. **`fram-network.html`** (when *HTML diagram* or *Both*) — one self-contained, interactive HTML file in FRAM hexagon notation: Time top-left, Control top-right, Input left, Output right, Precondition bottom-left, Resource bottom-right. One junction per state. Write `html-model.json` (layout in `references/diagram-spec.md`) once every decision is settled, then run `scripts/build_html.py html-model.json --out fram-network/fram-network.html`. The page lets the person drag hexagons and junctions, pan and zoom, click a function for its six aspects, hover to highlight couplings, search, toggle labels, save/load a layout and export SVG. Items recorded as outside the boundary get a blue ring with the state's name; every other unconnected item gets a red ring; couplings made by the user's decision are dashed; Time durations and clock times are text at the Time corner with no line; background functions have a dashed outline; a table of unconnected items with their recorded reasons sits under the diagram. The script draws only what the model says: never add a coupling or a reason in the model.
3. **`fram-network.xfmv`** (when *FMV file* or *Both*) — a project file for the FRAM Model Visualiser (FMV) Community Edition. Write `network-model.json` into the folder (its layout is in `references/fmv-export.md`), then run `scripts/export_fmv.py network-model.json --out fram-network/fram-network.xfmv`. The script stops with an error if FMV would form any coupling that is not in the table, or miss one that is. Do not work around an error by editing the output by hand; fix the model. Keep `network-model.json` and the `.id-map.json` the script writes in the folder; send them only if asked.
4. **`summary.md`** — plain language: how many functions, states, and couplings; then what is not connected and why (each loose end with its recorded reason); near-match decisions; functions left out and why; the *changes for the description owner*. When an FMV file was written, add the **FMV file** section described in `references/fmv-export.md`.

Keep the language plain. Say "nothing produces *Kettle*; the file records it as outside the boundary: household items" rather than quoting field names.

## Step 5: Check, then hand over

Before sending, check the work against the model rather than by eye: every coupling row appears once in the table and, when the HTML diagram was made, once as a line through its junction; every function in the list is a hexagon (HTML) or a function in the FMV file, or is named as excluded; every loose end is in the summary; counts in the summary equal the table. Open the HTML in a browser, check there are no console errors, drag one hexagon and confirm the lines follow, and look at it. For the FMV file, confirm the script's check passed and that the number it reports as `marked_unconnected_in_fmv` equals the loose ends not drawn as externals plus the Time items shown on the function only. You cannot open FMV from here, so say plainly that the file has not been opened in FMV and that the person should open it there. Then re-read the input files' modification times or checksums, and confirm they are unchanged.

Finish with the counts, the files written, and the open questions for the user (undecided near-matches, loose ends without a recorded reason). Do not say the network is complete or finished. Ask nothing further unless a decision is genuinely needed; the user decides when the network is complete.
