---
description: "Turn a piece of feedback into a judgment case"
argument-hint: "[twin-name] — or nothing, to absorb what just happened"
allowed-tools: ["Bash", "Read", "Write", "Grep", "Glob", "AskUserQuestion"]
---

# Absorb feedback

Record one decision while the reasoning is still available. Absorption decides **where** a piece of
feedback goes and **how strongly** — it does not write principles.

## Step 1 — find the decision

If `$ARGUMENTS` points at something specific, use that. Otherwise take the most recent correction
in this conversation: what the user rejected, and what they asked for instead.

Quote their words exactly. If the feedback was thin — "no", "not like that" — there is not enough
here. Ask one question that would recover the reasoning, and make it specific enough to answer in a
line:

> "Was it the length, or that it explained before showing?"

not

> "What didn't you like?"

The second question puts the work of articulating judgment back on the person, which is the thing
they are worst at. The first offers two readings and lets them pick or correct.

## Step 2 — check for an existing case

Search `judgments/` for a case in a similar situation — by situation, not keyword.

- **Same judgment, new instance** → ABSORB into the existing case: add this as another occurrence,
  and note anything the new instance sharpens. The case gets stronger, the vault does not grow.
- **Genuinely different** → SAVE a new case.
- **Contradicts an existing case** → SAVE, and link both. Do not edit the old one. A reversal is
  information: it is how a principle later gets narrowed or superseded, and averaging the two
  destroys exactly that.

## Step 3 — write it

Use `judgments/_TEMPLATE.md`. Required: the verbatim quote, what was rejected, what was chosen, and
why. Link related cases with `[[wikilinks]]` — the graph is how the judgment agent finds precedent
later, so a case linked to nothing will not be recalled when it matters.

## Step 4 — stop there

Do **not** promote to a principle here, even if the pattern looks obvious. Promotion happens in
`/deeptwin:backpass`, in batches, against a threshold. Promoting on one fresh case is how a vault
fills with rules that were reactions to a single incident that never recurred.

Report the file written and whether it was a SAVE or ABSORB. If this case brings a pattern to two
sessions of evidence, say so — it becomes a candidate at the next backward pass.
