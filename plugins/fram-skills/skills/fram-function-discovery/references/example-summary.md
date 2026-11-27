# Prototype function list: returning library items (hypothetical example)

**Version:** p0.1
**Status:** Prototype, accepted by the analyst for checking
**Date:** 2026-10-29
**Based on:** Charter for the returns process review, v0.2 (hypothetical example)

*This is an invented example, written to show the intended style of the summary. It describes no real library.*

## What this work covers

The work looks at how items borrowed from a library are returned and dealt with afterwards. Four parts of the process are in scope: the returns desk, shelving, overdue handling and damaged items.

## What the evidence is

The list rests on four sources. Two are documents from the library management, a lending policy and a returns desk procedure, and both show how the work is meant to be done. Because they come from the same body, they are counted as one origin, not two. The other two show how the work is actually done: notes from an interview with a returns desk assistant, which is one person's account, and an extract from the returns system log. The log contains borrower identifiers, so only counts and field names have been used and no identifiers have been stored.

## The prototype functions

The list uses a medium level of detail, so each function is a task within a part of the process. It has seven functions.

- **Returns desk:** scan returned items, check item condition, and clear the loan record.
- **Shelving:** sort items for shelving, and re-shelve items.
- **Overdue handling:** calculate the overdue fine, and notify the borrower of an overdue item.
- **Damaged items:** none yet.

The full table, with the source and location for each function, is in `prototype-function-list.md`.

## What the evidence does and does not tell us

The returns desk and shelving are reasonably well covered. Scanning items, clearing the loan record and re-shelving items are each described by more than one origin, and the interview and the log show something of how they are done in practice. The sources disagree on one point: the procedure says each item is scanned individually, while the assistant describes scanning in batches when the desk is busy. This difference has been kept as it is and not resolved.

The evidence is thinner elsewhere:

- Checking item condition and calculating fines are known only from the library's own documents, which show how the work is meant to be done. Nothing yet shows how it is done.
- Sorting items for shelving, checking item condition and calculating fines each rest on one origin only.
- Notifying the borrower of an overdue item is inferred, not described. The policy mentions a notice being sent, but no source says who sends it or how.
- Nothing describes what happens to a damaged item.

## Decisions about the gaps

- **Damaged items:** the scope is to be narrowed. Damaged items are handled by a separate team, so the analyst will ask for the charter to be changed. Until then, the report will make no claim about damaged items.
- **Overdue notice:** not yet decided.
- **Functions resting on one origin:** accepted as a limit for the prototype. The analyst will test them when the list is checked.
- **Functions known only from documents:** more evidence is to be supplied. The analyst will ask the returns desk assistant how fines and condition checks are done in practice.

## Next step

The list is a prototype. The next step is to check it, first against the evidence and the rules, and then against what the analyst knows of practice. The decision about the overdue notice is still open.

## Appendix: record of this list

- **Version and status:** p0.1, 29 October 2026. The analyst has accepted it as a prototype for checking. It has not been verified or validated.
- **Produced with:** fram-function-discovery skill v0.1.0. The evidence register is `evidence-register.md`, the full list is `prototype-function-list.md`, and each decision is recorded in the decision log.
- **Where the entries came from:** Three functions are described by more than one origin. Three are described by a single origin. One, the overdue notice, was inferred from a reference in the policy.
