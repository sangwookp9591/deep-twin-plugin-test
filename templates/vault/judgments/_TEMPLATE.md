---
id: JUDGMENT_ID
twin: TWIN_NAME
date: YYYY-MM-DD
signal: interrupt        # interrupt | correction | reissue | stated
reason: stated           # stated | inferred — was the *why* said out loud?
scope:                   # the narrow area this touches
principles: []           # filled in when this case is promoted; wikilinks
tags:
  - deeptwin/judgment
source:
  project:
  session:
---

# JUDGMENT_ID

> [!quote] Verbatim
> The person's own words, unedited.

A case without a verbatim quote is inadmissible. Paraphrase drifts toward what the model thinks
they meant, and every principle built on it inherits that drift.

## Situation

What was being decided, and what had just been produced.

## Rejected

What the agent had put in front of them. For an `interrupt` signal this is the artifact that made
them stop it mid-flight.

## Decision

What they chose instead. Concrete — the actual replacement, not a description of one.

## Why

The reasoning, in their terms. This is the part that transfers to a new situation; the outcome
alone does not.

If the reasoning was not stated, say so plainly:

> Not stated. Inferred from the change: …

Set `reason: inferred` in the front matter when you do. A promotion cannot rest on inferred reasons
alone — otherwise the model's reading of a change becomes the person's principle, which is the
failure this whole design exists to avoid.

## Related

- [[another-judgment]] — how it connects
