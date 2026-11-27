# Closing pass across the functions

Per-function work cannot show list-level problems. This pass looks at all the descriptions together. Run it when every function is complete or the analyst chooses to stop. The check script lists the candidates and the readable view shows where every state is named.

## 1. Consistency of names

The check flags:
- the same state written more than one way (differences in case, spacing or a leading "the" are folded together, other differences are not);
- near-identical names that may be one state.

For each, ask the analyst: one state or two? If one, pick the name and change it everywhere. If two, make the names clearly distinct. Log each decision. Names must be settled before the completeness check means anything.

## 2. States that occur for one function only

For every state used under Input, Precondition, Resource, Control or sequence-type Time:
- If **no function produces it**, it is "named but not produced". Either a function is missing, or the state is something taken as given.

For every Output:
- If **no function uses it**, it is "produced but not used". Often this is the edge of the scope or the end of the process.

Ask the analyst to decide each, one of:

| Decision | Meaning | Needs |
|---|---|---|
| proposed function | A function is missing. Record it in `proposed_functions` with where it came from. | name, source aspect, reason |
| assumed stable | It is always present and does not vary enough to matter. | reason |
| outside the boundary | It is produced or used outside the scope in the charter. | reason |
| accepted edge | An Output at the end of the process, or an Input arriving from outside. | reason |

Group similar states so the analyst can decide them together, but record each state's decision separately.

## 3. Proposed functions

A proposed function is never added to the approved list from this skill. The analyst decides one of:
- **send back**: it goes through `fram-function-verification`, which raises the list version. Then descriptions touched by the change are checked again here;
- **assumed stable**;
- **out of scope**.

Each needs a reason. Say plainly that a sent-back function changes the approved list, so the descriptions are not final until it has been through verification.

## 4. Stop rule

The method's own stop rule is to continue until there is no unexplained variability, which is a later step. Here, stop when the analyst says the descriptions are complete enough to go on. Say what remains open, record it, and stop.
