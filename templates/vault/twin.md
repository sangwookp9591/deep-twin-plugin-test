---
name: TWIN_NAME
scope: TWIN_SCOPE
created: TWIN_DATE
budget_tokens: 5000
promotion:
  min_evidence: 2
  max_edits_per_pass: 5
holdout_ratio: 0.2
tags:
  - deeptwin/twin
---

# TWIN_NAME

## Scope

TWIN_SCOPE

Judgments outside this scope belong to a different twin. When asked to rule on something out of
scope, say so and name the twin that should own it — that separation is the whole reason twins are
split rather than merged.

## What lives here

| Folder | Holds | Read order |
|---|---|---|
| `judgments/` | Real decisions, with the reasoning and a verbatim quote | **first** |
| `principles/` | Patterns promoted after repeated evidence | second |
| `memory/` | Facts, artifacts, prior work | as needed |
| `holdout/` | Reserved before/after pairs | **never during judgment** |

Cases before principles. A principle is a lossy summary of the cases that produced it; when the
two disagree, the cases are the record and the principle is the thing that needs fixing.

## Budget

`budget_tokens` caps what may load into a judgment. Past it, additions are zero-sum: promoting a
new principle names the one it replaces or narrows. A twin that only grows stops steering.

## Thresholds

- **`min_evidence: 2`** — a principle needs cases from at least two separate sessions. One session
  is an incident, not a pattern.
- **`max_edits_per_pass: 5`** — a backward pass proposes at most five changes. A larger step is
  indistinguishable from rewriting the twin.
- **`holdout_ratio: 0.2`** — one in five mined pairs is withheld as the regression test.
