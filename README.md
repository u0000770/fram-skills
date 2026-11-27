# FRAM skills for Claude

Ten skills that support an analyst through a **FRAM (Functional Resonance Analysis Method)** analysis, from agreeing the charter to deciding how to respond to the findings. Claude proposes, checks and records. **The analyst decides**, at a gate at the end of every step, and every decision is logged.

> **Status: research prototypes, shared for learning and testing.** The skills are calibrated against worked examples, not validated against published analyses. Use them to learn FRAM and to test the approach, not to produce safety evidence on their own.

## What is FRAM?

FRAM models a system as a set of **functions** (what people, technology and organisations do), each described by six aspects: Input, Output, Precondition, Resource, Control and Time. Functions are coupled where one function's Output becomes another's aspect. The analysis looks at how everyday **variability** in those functions can combine, or *resonate*, to produce unexpected outcomes, and where it helps things go right.

The method is set out in: Hollnagel, E. (2012). *FRAM: The Functional Resonance Analysis Method. Modelling Complex Socio-technical Systems.* Ashgate. Each skill names the chapter it follows, and states in every output where it departs from the book.

## What is a skill?

A skill is a written procedure that an AI agent reads and follows for one kind of task. It is closer to a work instruction than to software: it does not retrain the model, and anyone can open it and read exactly what the agent was told to do.

Each skill here is a folder with a `SKILL.md` file (a name, a description of when to use it, then the procedure), plus optional reference files and check scripts. This follows the [Agent Skills](https://agentskills.io) format, an open standard originally developed by Anthropic and adopted by a growing number of agent products, so the folders could in principle run in other tools.

## The skills

| Skill | FRAM step | What it does |
|---|---|---|
| `fram-charter` | 0 Purpose and scope | Agrees why the analysis is being done, what it must answer and what it covers, and keeps the charter under change control |
| `fram-function-discovery` | 1 Identify functions | Registers the evidence and builds a prototype list of functions, each traced to a source |
| `fram-function-verification` | 1 Check the list | Checks the prototype list (with an independent second pass where possible); the analyst approves, rejects or holds each function |
| `fram-function-description` | 1 Describe functions | Describes each approved function through the six aspects, one function at a time |
| `fram-network-diagram` | 1 Couplings | Finds the couplings by matching Outputs to other functions' aspects; draws the network and exports an FMV file |
| `fram-variability-screening` | Before Step 2 | Proposes a Must / Should / Could / Would list of the functions to study first (the skill's own heuristic, not FRAM doctrine) |
| `fram-potential-variability` | 2 Variability | Characterises how each chosen function's Output could vary, judged against what each receiving function needs |
| `fram-instantiation` | 3 Instances | Proposes concrete instances of the model (who does what, in which order, under which conditions); the analyst picks |
| `fram-aggregation-auto` | 3 Aggregation | Follows variability along the couplings in each instance and reports resonance, dampers and unknowns, for one review at the end |
| `fram-consequences` | 4 Consequences | Turns the findings into an agreed story: problems, monitoring, damping, then other remedies, each with an owner and a success measure |

An interactive map of how each skill relates to the book is in [`docs/fram-book-to-skills.html`](docs/fram-book-to-skills.html).

## How they work together

Every skill reads the files the earlier skills wrote, writes its own, and **stops at a gate**, offering the next skill without starting it. The whole analysis lives in one folder:

```
FRAM-<name>/
├── decision-log.md            shared, append only: what the AI proposed, what the analyst decided, and why
├── 00-charter/                fram-charter
├── 01-discovery/              fram-function-discovery
├── 02-verification/           fram-function-verification
├── 03-description/            fram-function-description
├── 04-network/                fram-network-diagram
├── 05-screening/              fram-variability-screening
├── 06-potential-variability/  fram-potential-variability
├── 07-instantiation/          fram-instantiation
├── 08-aggregation/            fram-aggregation-auto
└── 09-consequences/           fram-consequences
```

## Design principles

- **The analyst answers first.** Judgement questions are asked before Claude offers any view, so a polished AI draft does not become the analyst's view by default.
- **Claude proposes, the analyst decides.** Claude never accepts its own work. Every gate records who decided, when and why ("None stated" if no reason was given).
- **Generation is kept apart from checking.** Each skill carries a deterministic check script that refuses a gate while anything is not ready. The scripts check structure and completeness, not whether a judgement is right.
- **Unknown is not none.** Missing evidence is recorded as missing, never filled with something plausible.
- **Departures are stated.** Where a skill uses its own rules because the book gives none, or departs from the book for simplicity, every output says so.

## Install

The skills need **code execution** turned on in Claude (Settings > Capabilities, "Code execution and file creation").

**In Claude on the web or desktop, as one plugin (recommended).** Open **Customize** in the sidebar, go to the **Plugins** tab, click **+** in the Personal plugins section and choose **Add marketplace**, then **Add from a repository** and enter `u0000770/fram-skills`. Install `fram-skills` from that marketplace.

**In Claude, one skill at a time.** Download the ZIPs from [`dist/`](dist/). Go to **Customize > Skills**, click **+**, choose **Create skill**, then **Upload a skill**, and upload each ZIP.

**In Claude Code.**

```
/plugin marketplace add u0000770/fram-skills
/plugin install fram-skills@fram-skills
```

**In other agents** that support Agent Skills, copy the folders from [`plugins/fram-skills/skills/`](plugins/fram-skills/skills/). The instructions mention some Claude-specific tools (for example, asking multiple-choice questions, or working in a folder linked from the user's computer) and fall back to plain conversation where those are missing, but expect to adapt them.

## Try it

Start a new conversation and say, for example:

> Start a FRAM analysis of making a cup of tea for four people.

The charter skill should start. Answer its questions, accept or change its proposals, and when it reaches its gate it will offer the next skill. A small everyday subject like this is the best way to learn the workflow before trying a real one.

**Do not put personal data into an analysis** (names, student or staff records, anything identifying). The skills ask about personal data before registering evidence, but the safest course is not to supply it.

## Testing and feedback

Testers are very welcome. Please keep a short test log as you go and report what you find; [`CONTRIBUTING.md`](CONTRIBUTING.md) explains what to record. The most useful reports say which skill and step you were in, what you did, what happened, and what you expected.

## Known limitations

- These are early versions (0.x). Expect rough edges and changes between versions; see [`CHANGELOG.md`](CHANGELOG.md).
- The check scripts test structure and completeness. They cannot tell whether a judgement is right.
- The skills have not yet been compared with a published FRAM analysis.
- The screening ranking, the propagation and resonance rules in aggregation, and the structure of the consequences story are the skills' own rules, because the book gives none. Each output says so.
- `fram-instantiation` reads a field (`rules.not_waited_on`) from the screening worklist that `fram-variability-screening` does not yet write.
- Several skills refer to a guided version of aggregation (`fram-aggregation-guided`), in which the analyst judges each step. It is planned but not included yet.
- Five of the `SKILL.md` files are longer than the 500 lines the Agent Skills specification recommends, mainly because their check scripts are embedded.

## Learning materials

The [`docs/`](docs/) folder holds pages you can open in any browser:

- [`fram-book-to-skills.html`](docs/fram-book-to-skills.html): an interactive map from the book's five steps to the skills
- [`screening-skill-reference.html`](docs/screening-skill-reference.html): the screening skill's purpose, inputs and outputs
- [`screening-skill-slides.html`](docs/screening-skill-slides.html): slides on the screening skill (arrow keys to move, F for full screen)

## Repository layout

```
.claude-plugin/marketplace.json      makes this repository a plugin marketplace
plugins/fram-skills/                 the plugin: its manifest and the ten skills
dist/                                one ZIP per skill, for uploading to Claude
docs/                                learning materials
tools/check_skills.py                checks every skill against the Agent Skills format
tools/build_zips.py                  rebuilds dist/ from the skill folders
```

## Licence

[MIT](LICENSE). FRAM itself is Erik Hollnagel's method; the skills cite his book and quote short, attributed extracts from it where they follow it closely.
