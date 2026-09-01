---
description: "Bootstrap a twin from existing transcripts and git history"
argument-hint: "[twin-name]"
allowed-tools: ["Bash", "Read", "Write", "AskUserQuestion", "Glob", "Grep"]
---

# Mine existing history

Judgment data already exists. Every time the user stopped an agent mid-flight, corrected it, or
rewrote a sentence in a commit, they recorded a decision. This turns that into judgment cases.

Two stages, and the split matters: **extraction is deterministic, classification is not.** A model
deciding what counts as evidence produces a corpus that agrees with the model. Code decides what is
admissible; the model only decides what it means.

## Stage 1 — extract candidates (no model)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/core/extract.py" --project "$(pwd)" --out /tmp/deeptwin-corpus.jsonl
```

Report the counts it prints. If fewer than ~20 candidates come back, widen before proceeding:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/core/extract.py" --all --out /tmp/deeptwin-corpus.jsonl
```

Judgment travels across projects — how someone decides about wording does not reset when they open
a different repository. Say what you widened to and why.

Each record carries `signal` (`interrupt` is the strongest — stopping the agent *is* the
correction), `text` (their words, verbatim), and `rejected` (what the agent had just produced).

## Stage 2 — classify (model)

Read the corpus. For each candidate decide **SAVE / ABSORB / DROP**:

| Verdict | When |
|---|---|
| **SAVE** | A real decision in this twin's scope, with something recoverable about *why* |
| **ABSORB** | Same judgment as an existing case — merge, strengthening that case rather than adding a near-duplicate |
| **DROP** | Out of scope, pure scheduling ("continue", "commit this"), or no recoverable reasoning |

On unparseable or ambiguous input, fall back to SAVE. Discarding a real case is worse than keeping
a weak one: a weak case gets outvoted at promotion time, but a discarded one is gone.

Expect to DROP a lot. Most turns are logistics.

For each SAVE, write `.deeptwin/<twin>/judgments/<YYYY-MM-DD>-<slug>.md` from
`judgments/_TEMPLATE.md`. The verbatim quote is mandatory and goes in unedited — typos, terseness
and all. Cleaning it up drifts toward what you think they meant.

If the reasoning was never stated, write `Not stated. Inferred from the change: …` rather than
inventing one. Inferred reasons are weaker evidence, and promotion needs to know the difference.

## Stage 3 — holdout from git

Commits that rewrote prose are before/after pairs with the answer attached:

```bash
git log --oneline -30
git show <sha> -- <path>
```

Reserve **one in five** pairs into `holdout/` using the format in `holdout/README.md`. Choose them
before writing any principle, and never read them again — a twin scored on answers it has seen
looks like it is improving while it degrades.

Record `source_file` on every pair: the path where the "After" text lives today. `/deeptwin:eval`
blocks it per pair, because the current file *is* the answer for anything mined from history.

Say how many pairs went to holdout. Under about 10, say plainly that the score will be noisy.

## Stage 4 — propose principles

Only now, and only where **cases from two or more separate sessions** say the same thing.

Present each proposed principle with its citations and let the user accept or reject one at a time.
Do not write to `principles/` before they accept. Record rejections in your report so the same
proposal does not come back unchanged.

Two cases from one session is one incident seen twice, not a pattern — do not promote it.

## Report

- Candidates extracted, and SAVE / ABSORB / DROP counts
- Judgment cases written
- Holdout pairs reserved
- Principles proposed, accepted, rejected
- The next step: `/deeptwin:eval` for a baseline score
