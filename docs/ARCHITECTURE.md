# Architecture

How feedback becomes a principle, and who is allowed to decide what along the way.

## The line that matters

Most of this design is one decision applied repeatedly: **a model may propose, but a model may not
admit its own evidence.**

A model that both notices a pattern and rules on whether that pattern is admissible will approve
itself, and the approval reads as reasonable every time. So each stage is assigned to code or to a
model, never to both:

| Stage | Who decides | Why |
|---|---|---|
| What counts as a human turn | **code** | A model deciding what is evidence produces a corpus that agrees with the model |
| What a turn means | model | Reading intent from terse feedback is what models are for |
| Where it is filed | model + gate | Judgment call, bounded by SAVE/ABSORB/DROP |
| Which cases form a pattern | model | Noticing three differently-worded corrections mean one thing |
| **Whether that pattern may be promoted** | **code** | The gate is the thing being gamed if a model runs it |
| Which principle wins a conflict | **code** | Recency > authority > frequency, applied identically every time |
| What gets written | **human** | Every write is approved one at a time |
| Whether the twin improved | **code** | Scored against a holdout the twin has never read |

## Full flow

```
 person
   │
   │ works normally — no extra ceremony
   ↓
 transcripts + git history                      (already being recorded)
   │
   │  core/extract.py                            DETERMINISTIC
   │  · drop harness-injected turns
   │  · signal = interrupt | correction | reissue | praise
   │  · attach `rejected`: what the agent had just produced
   ↓
 candidates
   │
   │  /deeptwin:mine · /deeptwin:absorb          MODEL, gated
   │  · SAVE / ABSORB / DROP
   │  · verbatim quote required
   │  · reason: stated | inferred
   ↓
 judgments/                                      the original record
   │
   │  /deeptwin:backpass                         MODEL proposes clusters
   ↓
 proposal {statement, evidence[], replaces}
   │
   │  core/promote.py                            DETERMINISTIC GATE
   │  ├── distinct sessions ≥ min_evidence
   │  ├── ≥ 1 stated reason
   │  ├── every cited case exists
   │  ├── budget, or names what it replaces
   │  └── no active principle already owns the scope
   ↓
 PASS → human approves each edit → principles/
   │
   ↓
 agents/twin.md                                  reads cases first, principles second
   │
   ↓
 /deeptwin:eval  ──→ holdout/ score  ──→ next backpass
```

## Feedback capture

No hook, on purpose. The harness already writes every turn to disk, so a separate capture path
would record the same events twice and add a failure mode without adding data.

`extract.py` reads those transcripts afterwards. Two measured findings shaped it:

**Transcripts are mostly not human speech.** In one 88MB project directory, 110 records carried the
`user` role and roughly 20 were typed by a person — the rest were slash-command echoes, skill
injections, task notifications, session summaries, and messages other agents wrote.

**Interruption beats keywords.** Matching correction words scored 21% precision on that corpus.
Taking the turn immediately after `[Request interrupted by user]` scored 67%. Stopping the agent
mid-flight *is* the correction, and unlike a word list it works in any language.

Signals, strongest first:

| Signal | Meaning |
|---|---|
| `interrupt` | They stopped the agent. Whatever it was doing was wrong enough to be worth the keystroke |
| `correction` | Correction vocabulary in the opening 200 characters |
| `reissue` | The same request again — the first attempt did not land |
| `praise` | Positive. Weak evidence, but it marks what to keep |

Every rejection signal carries `rejected`: the agent's preceding output. A judgment case without
what was rejected records a preference, not a decision.

## Absorption

Absorption decides **where** feedback goes and **how strongly** — never straight into a principle.

```
feedback
   │
   ├── SAVE    a real decision with recoverable reasoning → new case
   ├── ABSORB  same judgment, new instance → strengthen the existing case
   └── DROP    logistics, out of scope, no recoverable why
```

On ambiguity, fall back to SAVE. Discarding a real case is worse than keeping a weak one: a weak
case gets outvoted at promotion, a discarded one is gone.

Discarding is not optional. A learning system without a DROP branch fills its own context budget
with noise and stops steering — the failure mode is silent, and it looks like growth.

A contradiction is filed, not resolved. Two opposing cases both stand, linked; the reversal is what
later narrows or supersedes a principle, and averaging them destroys exactly that.

## Promotion gate

`core/promote.py` answers PASS or FAIL from the vault's own files. Same proposal, same verdict,
every run.

| Gate | Guards against |
|---|---|
| **distinct sessions ≥ min_evidence** | One session repeating itself. Cases are grouped by session id before counting — two cases from one session is one incident seen twice |
| **≥ 1 `reason: stated`** | Promotion on inference alone, which makes the model's reading of a diff into the person's principle |
| **cited cases exist** | Fabricated citations poisoning every promotion that later leans on them |
| **budget** | Unbounded growth. Past the budget an addition must name what it replaces or narrows |
| **scope not already owned** | A second principle silently shadowing an active one instead of superseding it |

Worked example from the reference vault:

```
PASS  p-001-읽는사람의-어휘로-쓴다     sessions=3  stated=3/3  budget 674/5000
FAIL  p-002-부정적-어휘-금지           sessions=1 < 2; all evidence inferred
FAIL  p-003-읽는비용을-줄인다          sessions=2 ✓ but all evidence inferred
FAIL  p-004-같은세션-중복              2 cases, 1 distinct session
FAIL  p-005-충돌-테스트                p-001 already owns scope '화면 문구 · 어휘 선택'
```

`p-003` is the interesting one: it cleared the session threshold and still failed, because every
case behind it recorded an inferred reason. Session count alone is not evidence of judgment.

## Time

Principles are bi-temporal. Superseding one sets `invalid_at` and `superseded_by`; the old note
stays. Nothing is edited in place and nothing is deleted.

Two reasons. The history of how a standard moved is itself worth reading — "portfolios should be
written professionally" becoming "a non-developer should follow it and a developer should still
feel the depth" is a change with a shape. And conflicts resolve **deterministically by recency**,
which requires the older principle to still be on disk with a date on it.

## Evaluation

The only signal separating a backward pass that improved the twin from one that merely changed it.

`holdout/` holds before/after pairs the twin has never read — reserved before any principle is
written, and never opened during judgment. `/deeptwin:eval` gives the agent each `Before` in an
isolated context and scores the result against the `After`.

Declines (🔴, no precedent) are counted separately and never averaged in. A twin that correctly
refuses on an unfamiliar case is behaving well; scoring that as failure teaches it to guess, which
is the one behaviour this design exists to prevent.

Read the direction, not the number:

| Trend | Reading |
|---|---|
| Rising | Promoted principles carry signal |
| Falling | The last pass is the suspect — name its edits, offer to revert |
| Flat while the vault grows | New principles restate old ones; merge them |
| Declines rising | Meeting situations with no precedent — a prompt to absorb, not a defect |

## Why cases outrank principles

The judgment agent reads `judgments/` before `principles/`, and the order is not a preference.

People are not built to state their own criteria. Recognition is fast and articulation is slow, so
whatever reaches a written principle is the residue that survived that translation. The cases are
the original; the principle is a shortcut that was already lossy when it was written.

When the two disagree, the cases are the record and the principle is the thing that needs fixing.
