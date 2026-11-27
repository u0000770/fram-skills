# Format of the two JSON files

Both files are written with Write and checked with `scripts/discovery_tools.py check evidence-register.json prototype-functions.json`. Keep them valid JSON. Never put personal data in either file.

## evidence-register.json

```json
{
  "register_version": 1,
  "charter_version": "v0.4",
  "sources": [
    {
      "id": "E001",
      "title": "Short name of the source",
      "kind": "document",
      "basis": "imagined",
      "origin": "Who wrote or holds it (a person's role or a body)",
      "independence_group": "short-label-for-the-origin",
      "date": "2026-03-01",
      "version": "v2",
      "how_obtained": "attached",
      "location_note": "File name, or where it is held",
      "scope_areas": ["setting", "marking"],
      "recorded": true,
      "reliability_concerns": "Written concerns, or empty",
      "personal_data": "none",
      "handling": "",
      "status": "active",
      "withdrawn_reason": ""
    }
  ]
}
```

### Fields

- **kind**: `document` (procedures, policies, guidance, reports), `record` (completed forms, logs, outputs of the work), `testimony` (a person's account, including the analyst's own knowledge), `observation` (what someone saw being done), `diagram`, `data` (extracts, counts).
- **basis**: `imagined` (how the work is meant to be done), `done` (how it is actually done), `mixed`. Kind is a guide, not the answer. A procedure is normally `imagined`; a completed form or a person describing what they do is normally `done`; a report that compares the two may be `mixed`. Ask the person how they know when it is not obvious.
- **independence_group**: a short label for the origin. Sources written by the same person or body share a label and are counted as one origin. A diagram and the procedure derived from it share one.
- **recorded**: for testimony, `false` if it is not written down anywhere. Say so in the summary.
- **reliability_concerns**: written concerns such as "may be out of date", "describes the policy not the practice", "one person's account". Do not score.
- **personal_data**: `none` or `present`. `unknown` is not accepted by the check, because personal data has to be assessed before a source is registered. If `present`, `handling` states what is stored (reference and paraphrase only, aggregated, anonymised).
- **status**: `active` or `withdrawn`. Withdraw with a reason; never delete.

Do not register anything Claude wrote. Claude's inferences belong in the function list as inferred functions.

## prototype-functions.json

```json
{
  "list_version": "p0.1",
  "charter_version": "v0.4",
  "register_version": 1,
  "granularity": "Medium: a task within a stage",
  "scope_areas": ["setting", "marking", "moderation", "feedback"],
  "functions": [
    {
      "id": "P01",
      "name": "Set the assessment",
      "description": "One line on what the activity is.",
      "scope_area": "setting",
      "foreground": true,
      "performed_by": "Module leader",
      "tier": "evidenced",
      "support": [
        {"source": "E001", "location": "section 3.2", "note": "Paraphrase of what it shows."}
      ],
      "implied_reason": "",
      "contradictions": [],
      "possible_merge_with": [],
      "status": "proposed"
    }
  ],
  "gaps": [
    {
      "id": "G01",
      "type": "silent_area",
      "about": "feedback",
      "covers": [],
      "description": "What is missing, in plain words.",
      "disposition": "open",
      "reason": ""
    }
  ]
}
```

### Functions

- **name**: a short activity, a verb phrase, ten words at most. A function is something done, not a person, system or document.
- **scope_area**: one of the charter's scope areas, copied into `scope_areas` at the top.
- **foreground**: `false` only for a background function, which needs a stated reason in the description.
- **tier**: `evidenced` means a source shows the activity being done or required, and `support` is not empty. `inferred` is written as `implied`: no source describes it, `support` may be empty, and `implied_reason` says what points to it (for example an input that nothing produces). Never promote an implied function to evidenced without a source.
- **support**: every item needs a registered, active source, an exact location (page, section, sheet and row, timestamp) and a one-line paraphrase.
- **contradictions**: plain sentences saying where sources disagree. Do not resolve them.
- **possible_merge_with**: ids of functions that may be the same. Never merge them yourself.
- **status**: `proposed`, `held` (parked by the person), or `dropped`. Dropped functions stay in the file with the reason in the decision log.

### Gaps

The check requires these to be reported, so nothing thin is hidden:

| type | Required for | Fields |
|---|---|---|
| `silent_area` | A scope area with no live functions | `about` is the scope area |
| `implied_only` | Each function marked as inferred | `about` is the function id |
| `single_source` | Each function whose support comes from one independence group | `covers` lists the function ids; `about` is free text |
| `no_work_as_done` | Each function supported only by `imagined` sources | `covers` lists the function ids; `about` is free text |
| `other` | Anything else the person or Claude raises | free |

**disposition**: `open` (not yet decided), `fill` (more evidence will be supplied), `accept` (a stated limit), `narrow_scope` (the charter will be changed). `accept` and `narrow_scope` need a `reason`. Group related functions in one gap so the person is not asked about forty separate gaps.

## Versions

Raise `register_version` whenever a source is added or withdrawn, and set the same number in the function list's `register_version` once the list has been rechecked against it. The check reports a mismatch so a stale list is never mistaken for a current one. Raise `list_version` whenever functions or gaps change after the checkpoint.
