---
description: "Show what a twin has absorbed, what is waiting, and what has not been mined yet"
argument-hint: "[twin-name]"
allowed-tools: ["Bash", "Glob"]
---

# Twin status

Show the state of the feedback loop in the terminal.

## Run it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/core/status.py" --vault .deeptwin/<twin>
```

If `$ARGUMENTS` names a twin, use it. With no argument, list `.deeptwin/*/` and run the status for
each — a project may hold more than one twin, and the point of the view is seeing them together.

Options worth knowing:

- `--recent N` — how many recent cases to list (default 8)
- `--no-mine` — skip the transcript scan. Use it when the scan is slow or transcripts are absent;
  everything else still prints.

## Reading the output

| Section | What to look for |
|---|---|
| **counts** | Budget headroom. Past ~70% the number turns yellow — promotions start needing to name what they replace |
| **최근 판단** | `●` linked to a principle, `○` not yet. A long run of `○` means cases are accumulating without ever being promoted |
| **승격 대기** | Cases grouped by scope, with distinct sessions and stated-reason counts against the gate. `✗` shows exactly what is missing |
| **미채굴 신호** | Signals recorded since the newest case. This is feedback the twin has not seen yet |

Report the output as-is. Do not summarize the numbers away — the point of the view is that the
person reads the state directly rather than being told about it.

Then name the one action the state actually calls for, if any:

- Unmined signals present → `/deeptwin:absorb` (a few) or `/deeptwin:mine` (many)
- A scope showing `✓` in 승격 대기 → `/deeptwin:backpass`
- Holdout under ~10 pairs → mine more before trusting any score
- Nothing pending → say so plainly and stop. A status check that always ends in a chore is noise
