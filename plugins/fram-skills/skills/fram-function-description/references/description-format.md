# function-descriptions.json

```json
{
  "description_version": "d0.1",
  "based_on_list": "f0.2",
  "register_version": 2,
  "functions": [ ... ],
  "proposed_functions": [ ... ],
  "orphans": [ ... ],
  "gate": {"decision": "undecided", "date": "", "note": ""}
}
```

`based_on_list` must equal the `list_version` of `function-list.json`. `register_version` must equal the register's. The check treats a mismatch as an error.

## functions

```json
{
  "function": "F02",
  "status": "in_progress",
  "analyst_complete": false,
  "aspects": {
    "input":        {"state": "described", "items": [ ... ]},
    "output":       {"state": "described", "items": [ ... ]},
    "precondition": {"state": "not_defined", "reason": "No source names a condition."},
    "resource":     {"state": "described", "items": [ ... ]},
    "control":      {"state": "described", "items": [ ... ]},
    "time":         {"state": "assumed_stable", "reason": "..."}
  },
  "open_items": [
    {"aspect": "control", "note": "What Claude thinks is still open", "disposition": "open", "reason": ""}
  ],
  "rounds": [
    {"n": 1, "proposal_summary": "...", "analyst_said": "the analyst's words", "reflection": "what changed and why", "changes": "what changed in the file"}
  ]
}
```

- `status`: `not_started`, `in_progress`, `complete`. `complete` and `analyst_complete: true` go together and are set only on the analyst's word.
- `state` per aspect: `described`, `not_defined`, `assumed_stable`, `not_applicable`. Anything other than `described` has no items and needs a `reason`.
- All six aspects must be present once the function has been started.
- `open_items`: what Claude thinks is still open. Disposition `open`, `accepted` or `resolved`. A complete function cannot have an `open` item. `accepted` and `resolved` need a reason ("None stated" if none was given).
- `rounds`: every round, in order, numbered from 1. Every field is required. Write "None stated" or "No change" if that is the fact. A complete function needs at least one round.

## items

```json
{
  "label": "Competence to recognise damage",
  "tier": "inferred",
  "inferred_reason": "A visual check needs someone able to judge damage.",
  "support": [{"source": "E002", "location": "section 3", "note": ""}],
  "kind": "execution_condition",
  "timing": "LFT"
}
```

- `label`: a noun phrase naming a state or thing.
- `tier`: `evidenced` (needs at least one `support`) or `inferred` (needs `inferred_reason`).
- `support`: source id from the register (active only), a location, and an optional note.
- `kind` (Resource only): `consumed`, `execution_condition`, `unclear`.
- `timing` (Time only): `EST`, `LST`, `EFT`, `LFT`, `sequence`, `duration`, `clock`, `other`. Only `sequence` is matched against another function's Output.

## orphans (list-level decisions)

```json
{"label": "Lending policy", "kind": "no_producer", "disposition": "assumed_stable", "reason": "..."}
```

`kind`: `no_producer` or `no_consumer`. `disposition`: `open`, `proposed_function` (also set `proposed_function` to an id in `proposed_functions`), `assumed_stable`, `outside_boundary`, `accepted_edge`. Anything other than `open` needs a reason. The check recomputes which states qualify and reports ones with no decision, and warns about records that no longer match.

## proposed_functions

```json
{"id": "X01", "name": "Provide competence in condition checking", "from_function": "F02", "from_aspect": "resource",
 "label": "Competence to recognise damage", "background": true, "disposition": "send_back", "reason": "..."}
```

`disposition`: `open`, `send_back`, `assumed_stable`, `out_of_scope`. Anything other than `open` needs a reason. `send_back` means the approved list must change through `fram-function-verification`.
