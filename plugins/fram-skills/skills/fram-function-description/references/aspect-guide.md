# The six aspects: a working guide

Paraphrased from Hollnagel (2012), FRAM, Chapter 5. Read this before the first proposal.

## What a function and an aspect are

- A **function** is an activity, or set of activities, needed to produce a result. Its name is a **verb phrase**: "Scan returned items".
- An **aspect** names a **state or thing**, a **noun phrase**: "Item registered as returned". The result of a function is always a state.
- The description is of the activity as it is done, not only as it was specified. Where the evidence shows only how work is meant to be done, say so.
- A function is described in words, not by drawing arrows. Order and links are not stated. The potential links appear later, when the same state is named under two functions.

## The six aspects

| Aspect | What it is | Ask |
|---|---|---|
| **Input** | What the function processes or transforms, and what **starts** it. It is a change of state: something arriving, a signal. | What arrives or changes so that this begins? What does it work on? |
| **Output** | The result: a thing produced or a state changed. It may be the signal that starts another function. | What is true afterwards that was not before? |
| **Precondition** | A state that must be true **before** the function can be carried out. It does not start the function. | What has to be in place first, without being the trigger? |
| **Resource** | What is needed while it runs: matter, energy, information, competence, software, tools, people. Two kinds, below. | What does it need to keep going? |
| **Control** | What supervises or regulates it: plan, schedule, procedure, guideline, instruction, expectation. External or internal (self-regulation). | What tells those doing it what to do or look out for? |
| **Time** | Temporal conditions on the function: start, finish, duration, or sequence relative to another function. | Does it have to start, finish or last in a certain time or order? |

## Near-neighbours: tests to apply once

- **Input or Precondition.** An Input can start the function; a Precondition must be true first but does not start it. Example: a clearance to take off starts the take-off (Input); a completed checklist must be done first but does not start it (Precondition). The method says it is **not critical** which is chosen, as long as the state is in the model. Flag a borderline case once and take the analyst's choice.
- **Consumed Resource or Execution Condition.** If there is less of it as the function is carried out, it is a Resource (fuel, stock, a budget). If it only has to be present or available and is not used up (tool, system, competence, information), it is an Execution Condition. Record this as `kind` on the item. Both go under Resource.
- **Time.** Use it for start, finish, duration or sequence. The four ordinal relations (earliest or latest start, earliest or latest finish) need no figures. A time limit can instead be written as a Resource or Precondition, but the method treats Time as its own aspect.
- **Control.** Only the **external origin** needs describing: the procedure, the guideline, the instruction. Detailed internal control of how a person carries out each step need not be. Social control and expectations also count. A procedure is usually evidence of how the work is meant to be done.

## When to leave an aspect out

Not every aspect needs describing. Each aspect gets one state:

| State | Use when | Needs |
|---|---|---|
| described | The evidence names at least one state or thing | items, each with source and location, or marked inferred with a reason |
| not defined initially | The sources are silent and nothing is known | a reason |
| assumed stable, left out | It is always there and does not vary enough to matter, such as light to see by | a reason |
| not applicable | It does not apply to this function | a reason |

A **foreground** function must have at least an Input and an Output described, or a reason why not. A **background** function may be described more lightly, sometimes by its Output only. Take-for-granted Resources and Conditions need not be included, because otherwise the model would have to cover the whole world, but every omission is an assumption and is recorded as one.

## Naming and consistency

- Write a state the same way every time it appears. "Harbour stations are manned" and "Harbour stations have been manned" must be settled as one state or made clearly distinct.
- Use a short noun phrase in the present or past participle: "Item registered as returned", not "Registering the item", not "Item must be registered".
- The names are what link functions, so reuse an existing name when the state is the same, and use a different name when it is not.
- Do not put variability into the name or the description (late, wrong, missing). That is the next step.

## Where every state must come from

Any state named as an Input, Precondition, Resource, Control or Time should be the Output of some function, and any Output should be used somewhere or be an accepted edge of the model. A state that fails the first test suggests a missing function, often a background function. That is handled in the closing pass, not by adding a function here.
