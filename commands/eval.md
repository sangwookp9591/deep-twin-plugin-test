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

**Also block the pair's `source_file`.** Sealing `holdout/` is not enough: a pair mined from a past
commit has its "After" sitting in the repository right now, so opening that file hands over the
answer. Name the file in the prompt and say not to open it.

Do not block source reading in general. Judging whether a claim is factually true needs it — in the
first recorded run, the strongest judgment came from a judge that traced a number back to its
definition and found the denominator had been widened.

If a pair has no `source_file`, say so when reporting: that pair's score is unverified, because
nothing stopped the judge from reading the answer.

Use the Task tool so each judgment runs in its own context. Judging pairs in sequence in one
context leaks answers from pair to pair, and the leak flatters the score.

A judge that reports having seen the answer has done the right thing. Mark that pair contaminated,
drop it from the score, and say so in the report — a self-declared leak is worth more than a clean
number.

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
