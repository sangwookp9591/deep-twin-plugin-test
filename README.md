# DeepTwin

An independent judgment agent for your own standards.

RAG stores **what you know**. A DeepTwin reconstructs **how you decide** — by reasoning from the
decisions you actually made, not by checking a list of rules you managed to write down.

> Status: `0.1.0` — early development.

## The premise

You cannot copy a person by listing their criteria.

People are not built to put judgment into words. We recognize instantly and articulate poorly —
the same way most people can recognize a face in a crowd but cannot draw one. Whatever makes it
into a written principle is the residue that survived that translation, and the residue is the
small part.

So a DeepTwin is not a skill file with evaluation criteria in it. It is a **separate agent** that
imitates the procedure of the thinking: it recalls what you decided in similar situations,
reconstructs why, and applies that. Principles exist, but they are shortcuts — lossy summaries
of the cases. **The cases are the original.**

## The three layers

```
   Principles     promoted only after repeated evidence     ← lossy summary
       ↑
   Judgment       real decisions, with the reasoning        ← the original
       ↑
   Memory         facts, artifacts, prior work
```

Layers may collapse or change shape depending on what a twin is for. What does not change: to
judge like a person, you need a separate object that imitates that person's procedure of thought.

Feedback never lands directly in Principles. It goes through **absorption**:

```
Feedback → Absorption → Judgment case → repeated pattern → Principle
                            │
                            └── SAVE / ABSORB / DROP quality gate
```

The `DROP` branch is not optional. A learning system without discarding fills its own context
budget with noise and stops working.

## How the agent thinks

The `twin` agent runs a fixed five-step procedure. The order matters more than any single step —
it reads cases *before* principles, because the reverse is how a generic model quietly substitutes
its own taste while sounding confident.

| Step | What happens |
|---|---|
| **SITUATE** | Name the actual decision under review, in one sentence |
| **RECALL** | Find prior judgment cases in *similar situations* — following wikilinks, not keywords |
| **RECONSTRUCT** | Rebuild *why* those decisions were made, in the person's own terms |
| **APPLY** | Apply that reasoning, and state where this situation **differs** |
| **CALIBRATE** | 🟢 2+ cases · 🟡 thin evidence · 🔴 no precedent → **return a question, do not guess** |

At 🔴 the twin refuses to answer and asks something specific enough to become a new judgment case.
Refusing is the feature: a twin that always answers is just a model with extra context.

## Storage: an Obsidian vault

A twin is a small Obsidian vault inside the project it belongs to, committed to git.

```
.deeptwin/<twin>/
├── twin.md            scope, budget, thresholds
├── principles/        one note per principle, backlinked to its evidence
├── judgments/         one note per real decision — the original record
├── memory/            facts, artifacts, prior work
└── holdout/           reserved before/after pairs — never read during judgment
```

Obsidian rather than a database, for reasons that are load-bearing:

- **Wikilinks are the retrieval path.** A principle backlinks to every case that produced it, and
  cases link to each other. Walking that graph is closer to how precedent actually gets recalled
  than a similarity score is.
- **Graph view exposes ungrounded principles.** A principle with no backlinks is a rule nobody
  earned. It shows up as an isolated node — visible without running anything.
- **You can open it.** Read what your twin believes about you, and delete what is wrong. No black
  box, and `git diff` records how your standards changed over time.

## Design rules

Hyperparameters, not vibes. Each exists because a system somewhere died without it.

| Rule | Value | Why |
|---|---|---|
| Context budget | declared per twin | Additions become zero-sum; every add names its removal |
| Evidence for a new principle | **≥ 2 sessions** | One bad session is noise, not a pattern |
| Edits per backward pass | **≤ 5** | A large step is indistinguishable from starting over |
| Evidence requirement | verbatim quote | Anything without one is dropped in code, not in a prompt |
| Superseded principles | `invalid_at`, never deleted | Standards change; the history is the point |
| Conflict resolution | deterministic rule | Recency > authority > frequency. The model explains, it does not arbitrate |
| Human gate | every write | Proposals reviewed one by one; rejections are remembered |
| Judgment agent | **read-only** | An agent that edits its own evidence has no evidence |

## Scope discipline

Do not build one twin that is "all of you." Attention spreads thin and edits in one area corrupt
another. Split by the kind of judgment:

```
you
├── writing-voice     twin
├── code-review       twin
├── design-critique   twin
└── ...
```

Each twin owns its own Memory, Judgment, and Principles.

## Why a plugin, not something inside an agent

A twin bolted inside one agent is usable in one place. As an independent agent shipped in a
plugin, the same judgment answers several stages:

```
                ┌── drafting
                │
   DeepTwin ────┼── review
                │
                ├── evaluation loop
                │
                └── final quality check
```

One writing-voice twin, and drafts, titles, edits and final checks all answer to the same standard.

## Install

```bash
/plugin marketplace add sangwookp9591/deep-twin-plugin-test
/plugin install deeptwin
```

## Commands

| Command | What it does |
|---|---|
| `/deeptwin:init` | Create a new twin vault in the current project |
| `/deeptwin:mine` | Bootstrap from existing transcripts and git history |
| `/deeptwin:absorb` | Turn one piece of feedback into a judgment case |
| `/deeptwin:backpass` | Weekly: read the loss signal, propose ≤5 edits, you approve |
| `/deeptwin:eval` | Score the twin against its holdout set |
| `/deeptwin:status` | See what has been absorbed, what is waiting, what has not been mined |

## Prior art

The design borrows deliberately:

- [Your AGENTS.md is a Neural Net](https://blog.kunchenguid.com/p/your-agentsmd-is-a-neural-net) — forward/backward pass, budget, batch, small steps
- [The File System Is the New Database](https://yuanchang.org/en/posts/file-system-personal-os-ai-agents/) — files over databases, append-only logs
- [Moltbook agent evolution](https://zenn.dev/shimo4228/articles/moltbook-agent-evolution-quadrilogy?locale=en) — SAVE/ABSORB/DROP gate, and what happens without it
- [build-your-users-mind](https://github.com/ellmos-ai/build-your-users-mind) — outcome signals, prediction as the quality metric
- [Zep / Graphiti](https://www.getzep.com/ai-agents/temporal-knowledge-graph/) — bi-temporal invalidation
- [Generative Agents](https://arxiv.org/pdf/2304.03442) — reflection as promotion of observations into insight

## License

MIT
