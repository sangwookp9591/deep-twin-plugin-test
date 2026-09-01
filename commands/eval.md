---
description: "Score the twin against its holdout set"
argument-hint: "[twin-name]"
allowed-tools: ["Bash", "Read", "Write", "Task", "Glob"]
---

# Evaluate

Score the twin on pairs it has never seen. This is the only signal that separates a backward pass
that improved the twin from one that merely changed it.

## Step 1 — check the holdout

```bash
ls .deeptwin/<twin>/holdout/*.md | wc -l
```

Under ~10 pairs, say the score will be noisy before reporting any number. Zero pairs means there is
nothing to measure — say that instead of producing a number, and offer `/deeptwin:mine` to build a
holdout from git history.

## Step 2 — judge each "before" blind

For each pair, launch the `twin` agent with **only** the `Before` text and the twin name. Never
include the `After` text, and never let the agent read `holdout/` itself.

Use the Task tool so each judgment runs in its own context. Judging pairs in sequence in one
context leaks answers from pair to pair, and the leak flatters the score.

## Step 3 — score

Compare each judgment to the actual `After`:

| Score | Meaning |
|---|---|
| **2** | Reached the same decision, for a reason the person would recognize |
| **1** | Right direction, wrong specifics — or right change for a reason they did not hold |
| **0** | No change proposed, or the wrong direction |
| **—** | Returned 🔴 and asked a question |

Count `—` separately; **do not average it in**. A twin that correctly declines on a case with no
precedent is behaving well, and scoring that as failure teaches it to guess.

## Step 4 — record and read the direction

Append to `.deeptwin/<twin>/holdout/scores.md`:

```markdown
## YYYY-MM-DD
score: 14/20 (7 pairs scored, 3 declined)
after: <what the last backward pass changed>
```

Then read the direction, not the number:

- **Rising** — the promoted principles carry signal.
- **Falling** — the last pass is the suspect. Name its edits and offer to revert them.
- **Flat while the vault grows** — new principles restate old ones. Propose merges; the budget is
  being spent on nothing.
- **Declines rising** — the twin is meeting situations with no precedent. That is a prompt to
  absorb, not a defect.

## Report

Score, delta from last run, and which specific pairs the twin missed — the missed pairs are the
most direct evidence of what the twin still does not know.
