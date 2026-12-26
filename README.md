# Resume Light

**Pick up a paused Codex task without trusting an outdated result or repeating a send.**

[Try the interactive demo](https://azharu6368-ux.github.io/resume-light/) · [Download the skill](https://azharu6368-ux.github.io/resume-light/Resume-Light-Skill.zip) · [Read the Python source](checkpoint.py)

Two payouts swap places while a review is paused. The total stays at ₹9,300. The byte count and modification time stay the same too. A file fingerprint catches the edit. A separate hold reminds the user to look for a receipt before repeating an external action.

| Order | At pause | On return | Difference |
| --- | ---: | ---: | ---: |
| A | ₹5,400 | ₹3,900 | −₹1,500 |
| B | ₹3,900 | ₹5,400 | +₹1,500 |
| **Total** | **₹9,300** | **₹9,300** | **₹0** |

## Reproduce it in one command

Use Python 3.11 or later. Run this from a clone of this repository. The example uses a temporary directory and synthetic CSV data.

```sh
python demo.py
```

The demo checks the original file, swaps two amounts while restoring its timestamp, verifies that stale results require review, and checks that a delivery hold survives the file review. It also tests a missing file. The browser page shows an interactive version with a simulated receipt. The Python demo runs the actual command-line tool.

## Save and resume a real task

Run the tool from the workspace that holds your inputs. Use the path to the downloaded script if it lives elsewhere. The following example assumes a local file named paid.csv.

```sh
python checkpoint.py orders --goal "Match orders" --done "Verified the input" --next "Compare payouts" --file paid.csv --pending "Check earlier report delivery"
python checkpoint.py orders
```

- Choose up to eight files. Each checkpoint records a UTC time, short notes and SHA-256 fingerprints under `.resume-light/`. Add that directory to your own project's ignore rules before committing.
- If an input changes, review it, rerun the affected checks, then save your updated notes with `--reviewed`. Keep the pending label on that save.
- Check the actual receipt yourself. Use `--resolved` when saving to clear a verified hold. This program has no connection to a mailbox or external action history.
- To use the Codex skill, extract the ZIP and place its inner `resume-light` directory in your skills folder. The ZIP puts the same scripts under `scripts/` and includes the skill instructions and display metadata.

## Boundaries

The CLI runs on demand. It stores plain-text notes, relative file names and fingerprints locally. Keep secrets, contact details and private message text out of the notes and file names. It cannot recover an unsaved task, detect a usage limit, or grant account access. Use one writer per checkpoint. A user must verify that a pending action was completed.

Built by [Umer Azhar](https://github.com/azharu6368-ux). Independent project. [Usage terms](LICENSE.txt).
