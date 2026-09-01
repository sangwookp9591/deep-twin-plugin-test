---
description: "Weekly: read the loss signal and propose bounded edits to the twin"
argument-hint: "[twin-name] [--since YYYY-MM-DD]"
allowed-tools: ["Bash", "Read", "Write", "Edit", "Grep", "Glob", "AskUserQuestion"]
---

# Backward pass

A twin that only gets read is a forward pass. This is the backward pass: read what actually
happened, work out which parts of the twin caused the gap, and take a small step.

Run it roughly weekly. Rarely enough that a batch accumulates, often enough that the reasoning is
still recoverable.

## Step 1 — collect the batch

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/core/extract.py" --project "$(pwd)" \
  --since <last-run-date> --out /tmp/deeptwin-batch.jsonl
```

If the batch is thin (under ~5 signals), stop and say so. Running a pass on two data points is how
a twin gets rewritten on noise.

## Step 2 — attribute the loss

For each principle in `principles/`, ask against the batch:

- Was it followed, and did that produce something the user accepted?
- Was it violated, and did the user then correct in the direction it points?
- Was it followed and the user corrected **anyway**? That principle is wrong or too broad.

Then the inverse: what did the user correct that **no** principle covers? Those are gaps.

Every claim needs a verbatim quote from the batch. Anything you cannot quote, drop — not as a
formality, but because unquoted attribution is the model's recollection, and that is the same
faculty the twin exists to replace.

## Step 3 — propose at most five edits

Each edit is one of: **add**, **narrow**, **supersede**, **extract to memory**, **delete**.

Hard gates, all of them:

| Gate | Rule |
|---|---|
| Batch | A new principle needs evidence from **≥ 2 separate sessions** |
| Step size | **≤ 5 edits** in one pass |
| Evidence | Every edit carries a verbatim quote |
| Budget | Past `budget_tokens`, each addition names what it replaces or narrows |
| Supersede | Never edit a principle in place — set `invalid_at`, point `superseded_by`, keep the old note |

Conflicts resolve deterministically: **recency > authority > frequency**. State which rule applied
rather than arguing the merits. The point of a fixed rule is that the same conflict resolves the
same way every time.

## Step 4 — human gate

Present the edits one at a time with their diff and citations. The user accepts or rejects each.

Write nothing before they accept. Record rejections in the report so the same proposal does not
return without new evidence.

## Step 5 — score

Run `/deeptwin:eval` immediately after writing. Compare to the previous score.

If it dropped, the edits from this pass are the suspects — name them, and offer to revert. A
backward pass that cannot be scored is indistinguishable from drift.

## Report

- Batch size and window
- Loss attributed per principle, with quotes
- Edits proposed / accepted / rejected
- Score before → after
