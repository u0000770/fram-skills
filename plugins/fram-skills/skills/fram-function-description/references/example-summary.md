# Function descriptions: returning library items (hypothetical example)

**Version:** d0.1
**Status:** Approved by the analyst, with one function returned for the list to change
**Date:** 2026-10-29
**Based on:** Approved function list f0.2 and the charter for the returns process review, v0.2 (hypothetical example)

*This is an invented example, written to show the intended style of the summary. It describes no real library.*

## What was done and why

Each of the eight approved functions was described by what starts it, what it produces, what must be true first, what it needs, what controls it and when it must happen. These descriptions let the later steps work out how the functions can be related. The analyst checked every description and decided when each one was complete.

## The functions described

All eight functions were described, and all are in the foreground. Three are at the returns desk (scan returned items, check item condition, clear the loan record), three are about shelving (sort items for shelving, collect full trolleys, re-shelve items), and two are about overdue items (calculate the overdue fine, notify the borrower). The full frames are in `function-descriptions.md`.

## How each description was reached

For each function, Claude proposed all six aspects from the evidence. The analyst said what to change, Claude reflected on it and revised, and this was repeated until the analyst judged the function complete. Every function was complete after a single round. The analyst completed one function, notifying the borrower, while a point Claude had raised remained open: the evidence does not say what governs when notices are sent. That point is recorded as accepted and is to be picked up when variability is looked at.

## What the descriptions rest on

Most items come directly from the evidence. Three are inferred: the competence needed to recognise damage, the shelf position information used when re-shelving, and the calculated fine as the trigger for an overdue notice. Five of the controls are the lending policy or the returns desk procedure, which show how the work is meant to be done and not how it is done. The report should not claim that staff follow them.

The overdue notice function rests only on the analyst's own account, and the analyst also completed it. It therefore has no independent confirmation.

## What was left undefined or assumed

Where the evidence was silent, preconditions and times were left as not defined. This applies to most functions. Nothing in the evidence says what governs sorting items or collecting trolleys, so those controls are also left undefined. The scanner, the library system, trolleys, the shelving team, the email system, shelf marks, the returns desk procedure and the lending policy are all assumed to be available and stable. The report can say these were assumed. It cannot say they were shown to be stable.

## Consistency and gaps across the functions

The state names were already consistent. Eleven states were named for a function but are not produced by any function, and three are produced but not used. The analyst decided each. Items being handed in and the due date being set are outside the scope. The end of the shelving and overdue processes are accepted edges, and condition records feed damaged-item handling, which is outside the scope. Competence to recognise damage was judged to point to a missing function.

## Functions the descriptions suggest

One function was proposed: providing competence in condition checking. The analyst wants it in the model. It has been returned so that the approved list can change, and the descriptions are not final until the list has been checked again.

## Decisions

All eight functions are complete. The analyst approved the descriptions on 29 October 2026.

## Next step

The descriptions are ready for the potential variability of each function to be examined. The skill for that step is not yet built. The list change for the proposed function, and the open question about when overdue notices are sent, are still to be dealt with.

## Appendix: record of these descriptions

- **Versions and status:** descriptions d0.1, on function list f0.2, register version 2 and charter v0.2. Approved by the analyst on 29 October 2026.
- **Produced with:** fram-function-description skill v0.1.0. The full frames are in `function-descriptions.md`, the record of every round is in `function-descriptions.json`, and each decision is in the decision log.
- **Where the items came from:** the library's policy and procedure, the interview with the returns desk assistant, and the system log. The overdue notice function rests only on the analyst's own account.
