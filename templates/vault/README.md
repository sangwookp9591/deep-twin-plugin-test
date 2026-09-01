---
tags:
  - deeptwin
---

# TWIN_NAME — a DeepTwin vault

An Obsidian vault holding one person's judgment in one area, so that an agent can reason from it
instead of guessing.

Open this folder as a vault. Graph view is not decoration here: it shows which principles are
backed by cases and which are floating free.

## Layers

```
   principles/     promoted after repeated evidence   ← lossy summary
        ↑
   judgments/      real decisions, with reasoning     ← the original
        ↑
   memory/         facts, artifacts, prior work
```

Plus `holdout/`, which is the test and is never read during judgment.

## The loop

```
feedback → absorption → judgment case → repeated pattern → principle
                            │
                            └── SAVE / ABSORB / DROP
```

Nothing is promoted from a single case. Nothing is deleted when superseded — it is invalidated, and
the history stays readable.

## Commands

| Command | When |
|---|---|
| `/deeptwin:mine` | Bootstrap from transcripts and git history |
| `/deeptwin:absorb` | Right after a decision worth keeping |
| `/deeptwin:backpass` | Weekly |
| `/deeptwin:eval` | After each backward pass |

## Reading it yourself

Open `principles/` and read what your twin believes about you. If something is wrong, delete it.
There is no black box, and `git log` shows how your standards moved.
