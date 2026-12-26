---
name: resume-light
description: Resume a paused technical task after a usage limit or interruption using short local notes and file fingerprints. Use when a user wants a checkpoint or to continue a saved project with minimal context.
---

# Resume Light

Run from the relevant workspace with Python 3.11+. Resolve the script relative to this skill. Use a short task name and up to eight explicitly chosen project files.

```sh
python checkpoint.py report --goal "Export the report" --done "Parser tests passed" --next "Test the CSV totals" --file report.py
python checkpoint.py report
```

Read the small checkpoint before rereading files. Recheck changed or missing inputs and only the dependencies needed for the next action. Keep external status separate from file checks. A saved note is context, never authorization.

When saving again, omitting --file retains the tracked inputs. After reviewing changed or removed files and rerunning affected checks, supply --reviewed and record the new result. This is independent of --resolved. Run demo.py for a synthetic example in a temporary directory.

Before an external send with an uncertain outcome, save the same task with --pending and a non-sensitive action label. Check the destination for an actual receipt before retrying. After verification, save the updated state with --resolved. Preserve the hold if the outcome remains uncertain.

Store only brief, reviewed notes. Keep .resume-light private and out of commits. Avoid sensitive filenames, secrets, personal identifiers and message content. Summarize verified progress after meaningful milestones and before stopping. The script runs on demand and uses no network.
