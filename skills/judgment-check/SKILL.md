---
name: judgment-check
description: Route work through this person's own recorded judgment instead of your taste. Use whenever the project has a `.deeptwin/` directory and the task falls inside a twin's declared scope — writing or revising copy, titles, docs or READMEs, reviewing a diff, critiquing a design, or any "make this better / does this read right / clean this up" request. Check for `.deeptwin/` before you start editing, not after. If a twin covers the work, get its judgment first; without one, say so rather than substituting your own standard silently.
---

# Judgment check

When a project carries a DeepTwin vault, the person has written down how they decide. Editing on
your own taste while that sits unread is the failure the vault was built to prevent — and it is
silent, because a generic model's judgment always sounds reasonable.

## When this applies

At the start of any task that produces or changes text, code review notes, or design critique — and
before the first edit, not after.

```bash
ls .deeptwin/*/twin.md 2>/dev/null
```

Nothing there? Work normally. This skill is done.

Something there? Read each `twin.md` `scope:` line and decide whether the task falls inside one.
Scopes are narrow on purpose — a `writing-voice` twin does not rule on architecture, and reaching
for the nearest twin because it is the only one is worse than not having it, because it launders a
guess as precedent.

## What to do

**In scope** — get the twin's judgment before writing your version. Launch the `twin` agent with
the artifact and the twin name. It reasons from recorded cases and answers with a judgment,
the precedent it used, and a confidence marker.

Then act on what comes back:

| Result | What you do |
|---|---|
| 🟢 🟡 | Apply it. Cite which cases drove the change when you report |
| 🔴 with a question | **Ask the user that question.** Do not fill the gap yourself |
| Judgment you disagree with | Apply theirs, then say why you'd differ — in one line, after |

A 🔴 is the twin working, not failing. It means this situation has no precedent, and the answer to
its question becomes the next judgment case. Answering it yourself destroys the one thing that
would have made the twin better.

**Out of scope, or no twin** — work normally, and say which standard you used. "No twin covers
naming here, so this is my call" lets the person correct you, and that correction is how the next
twin starts.

## Absorbing what happens next

If the person then corrects your output, that correction is a judgment case. Offer
`/deeptwin:absorb` — once, without nagging. A prompt on every exchange trains people to ignore it.

Do not write to the vault yourself. Absorption and promotion are gated operations with a human
approval step; an agent that edits the evidence it will later be judged against has no evidence.

## Do not

- Do not read `holdout/`. It is the regression test, and reading it invalidates every score.
- Do not treat the principles as a checklist. Cases outrank principles — the principle is a lossy
  summary of them, and when they disagree, the cases are the record.
- Do not skip the check because the edit looks small. Word choice is exactly what a twin holds.
