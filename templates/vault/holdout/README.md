---
tags:
  - deeptwin/holdout
---

# Holdout

Reserved before/after pairs. **The judgment agent must never read this folder.**

This is the regression test. Each pair records something the person actually changed: the text as
it was, and the text as they made it. The twin is scored by whether it moves the "before" toward
the "after" without having seen it.

Why it has to be sealed off: a twin that has read the answers scores well while getting worse. The
score is only worth anything as long as this folder stays out of context.

## Reading the score

Run `/deeptwin:eval` after each backward pass and watch the direction, not the absolute number.

- **Score rises** — the promoted principles carry real signal.
- **Score falls** — the last pass is the suspect. Look at what was promoted, not at the twin as a
  whole.
- **Score flat while the vault grows** — new principles are restating old ones. Merge them; the
  budget is being spent on nothing.

## Pair format

`YYYY-MM-DD-<slug>.md`

```markdown
---
source: <commit sha | session id>
scope: <narrow area>
---

## Before
<the text as it was>

## After
<the text as they made it>
```

No reasoning here — reasoning belongs in `judgments/`. A holdout pair is a question and its answer,
nothing more.
