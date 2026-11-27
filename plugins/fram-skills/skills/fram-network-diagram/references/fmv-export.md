# FMV export (FRAM Model Visualiser, Community Edition)

Read this before writing `fram-network.xfmv`. The script is `scripts/export_fmv.py`.

## What FMV does with the file

An `.xfmv` file is the XML document FMV keeps in memory, written out unchanged. When FMV opens a file it **rebuilds the couplings itself**: every Output is matched to every Input, Precondition, Resource, Control and Time whose text is **identical** (exact, case-sensitive), and a coupling is drawn for each match. It also draws the curves and sets the unconnected flags. So the file carries only the functions and the six item lists. The script does not write curves.

This differs from the skill's own matching, which also treats case, spacing, a trailing full stop and a regular plural as the same state. FMV does not. The rule below closes that gap.

## The wording rule

For every coupling in the table, whatever its match basis (exact, ignoring case/spacing/plural, or joined by the user's decision), write the **producer's wording** for the state on both sides. Items that are not in any coupling keep their own wording. Two items the user chose **not** to join must end up with different text; if they would end up identical, stop and tell the user.

Every rewording is shown to the user in the summary (see below). It exists only in the FMV file; the input files are never changed.

A state name must not contain a double quote (FMV's lookup breaks); the script refuses it. A `|` is the separator in FMV's coupling names and is untested in a name; the script warns.

## `network-model.json`

Written by Claude after every decision (functions included, tier decision, near-match joins, loose ends) is settled. Include only functions that are in the network.

```json
{
  "functions": [
    {"id": "F1", "name": "Boil water", "description": "text from function-list.json",
     "scope_area": "Prepare", "foreground": true}
  ],
  "items": [
    {"function": "F1", "aspect": "output", "state": "Water boiled", "tier": "evidenced"},
    {"function": "F2", "aspect": "input", "state": "Water boiled", "tier": "evidenced"},
    {"function": "F2", "aspect": "time", "state": "Steep", "timing": "3 minutes", "timing_only": true}
  ],
  "couplings": [
    {"state": "Water boiled", "from": "F1", "to": "F2", "aspect": "input"}
  ]
}
```

- `aspect` is one of `input`, `output`, `precondition`, `resource`, `control`, `time`.
- `state` is the wording to write (after the wording rule). It is the item's `label` from `function-descriptions.json`, or the producer's wording where the rule changed it.
- `timing_only: true` is for a Time item whose `timing` is a duration or clock/limit value. These are not couplings. The script writes them as `state (timing)`, so FMV shows the duration at the function and flags it as unconnected. That flag is expected.
- `tier` is copied from the description; anything other than `evidenced` is noted in the function's description in FMV.
- `couplings` is exactly the coupling table (real functions only). The script compares it with what FMV will form and stops if they differ.
- `externals` (optional) lists the loose ends the user chose to draw as externals:

```json
"externals": [
  {"id": "X1", "kind": "source", "state": "Kettle", "note": "recorded: outside the boundary: household items"},
  {"id": "X2", "kind": "sink",   "state": "Tea served", "note": "recorded: outside the boundary"}
]
```

  `kind` is `source` (nothing inside produces the state) or `sink` (nothing inside uses it). `state` must be written exactly as the other side writes it: the consumers' wording for a source, the producer's wording for a sink. `note` is the recorded disposition and reason, or what the user said in this run. `name` is optional; the default is "External source: <state>" or "External sink: <state>". The script refuses an external for a state that already has a producer (source) or consumer (sink), or that nothing would connect to.

## Externals

FMV draws a background function (`FunctionType` 2) as a grey rounded box with one circle: on the right for a function with no Input, on the left for one with an Input. Models such as Cup Noodles use these for the outside of the system. Without them, every state with no producer or consumer gets a red ring on the function that has it.

An external is a drawing device for a boundary decision already recorded, and is not a function from the descriptions. In the file it is a background function named "External source: …" or "External sink: …", with a Description that says it is outside the boundary, quotes the note, and says it is not from the description files. It sits in its own band, "(outside the boundary)", one column before its first consumer (source) or after its last producer (sink), so the real functions do not move. One external is drawn per state: the exporter does not group states, because that would be a claim about the outside that nobody made.

## What goes where in FMV

| In the skill | In the FMV file |
|---|---|
| Function name | `IDName` |
| Function description | `Description`, followed by a "Scope area" line |
| `foreground: true / false` | `FunctionType` 0 / 2 (foreground / background) |
| Scope area | position only: one horizontal band per area. FMV Community Edition has no function groups. `--colour-by-scope` also colours each area (off by default; colours not checked on screen) |
| Item `tier` other than evidenced | a "Not evidenced (tier)" line in that function's `Description` |
| Resource `kind`, item `timing` other than as above | not carried; stays in `couplings.md` |
| Function id (e.g. F1) | not stored by FMV; the `.id-map.json` the script writes maps FMV's numbers back to ids |

Position is a starting layout: columns by how far a function is along the coupling chains (a cycle is cut where it closes), bands by scope area. The person is expected to drag things around in FMV.

## What the script checks

It reads back the file it wrote and repeats FMV's matching, then stops unless the couplings equal the model's. The matching rule was checked against the stored couplings of the 11 sample models in the FMV repository (all agreed). It has not been checked by opening a generated file in FMV.

## The FMV file section of `summary.md`

Add these, in plain language:

1. **Names reworded for FMV**: each item whose wording was changed (function, aspect, original, written). If none, say so.
2. **What FMV will show as unconnected** (red rings): the script's `marked_unconnected_in_fmv`. It should equal the loose ends not drawn as externals plus the Time items shown on the function only; say which are which. If the numbers differ, find out why before sending.
2a. **Externals drawn**: each one (name, source or sink, state, the recorded note). Say plainly that they are stand-ins for the outside of the system, drawn because the user chose it, and are not functions from the descriptions. If none, say the loose ends are left as red rings, or that there were none.
3. **Not evidenced items** (if any) and where they are marked.
4. **Layout**: starting layout by scope area; colours on or off.
5. **Not tested in FMV**: the file has been checked by re-reading it, not opened in FMV from here. Tell the person to open it in the FMV Community Edition (its file-open command) and report anything that looks wrong.
