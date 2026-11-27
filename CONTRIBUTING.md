# Testing and feedback

Thank you for testing the FRAM skills. Reports from real use are how they get better.

## Before you start

- Turn on code execution in Claude (Settings > Capabilities).
- Choose a subject without personal data. An everyday process, such as making tea or borrowing a library book, is ideal for a first run.
- Note which version of each skill you are using. It is on the `Skill version` line near the top of each `SKILL.md`.

## Keep a test log

Write one entry each time something breaks, surprises you, or slows you down:

| Field | What to write |
|---|---|
| Date | When it happened |
| Skill and version | For example `fram-variability-screening 0.2.0` |
| Step | Which step of the skill you were in, if you know |
| What you did | What you asked or answered |
| What happened | What Claude did, or which file it wrote |
| What you expected | What you thought should happen instead |
| Severity | Blocks the analysis / wrong but workable / wording or annoyance |

Things that are especially useful to report:

- a question asked twice, or asked when the files already answered it;
- a file read from, or written to, the wrong place;
- Claude making a decision that should have been the analyst's;
- a gap filled with something plausible instead of being recorded as unknown;
- wording that a newcomer to FRAM could not follow;
- anything the check script let through that it should have stopped.

## How to report

Open an issue in this repository using the **Test report** template. Attach files from your analysis folder only if they contain no personal data.

## Proposing changes

Changes to a skill are new versions. If you propose an edit to a `SKILL.md`, say what problem it fixes and run `python3 tools/check_skills.py` before you open a pull request.
