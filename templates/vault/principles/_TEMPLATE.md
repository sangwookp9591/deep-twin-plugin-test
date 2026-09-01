---
id: PRINCIPLE_ID
twin: TWIN_NAME
scope:                   # the area this rules on — used to detect conflicting principles
origin: promoted         # promoted (from cases, gated) | declared (stated outright, no gate)
status: active           # active | provisional | superseded
valid_at: YYYY-MM-DD
invalid_at:              # set when superseded — never delete the note
superseded_by:           # wikilink to the principle that replaced it
evidence: []             # wikilinks to judgment cases; >= min_evidence
tags:
  - deeptwin/principle
---

# The principle, stated in one sentence

State it as a rule that can be followed or violated, not as a preference. "Prefer clarity" cannot
be checked. "Show the situation before naming the technique" can.

## Evidence

- [[judgment-id]] — the line from that case that supports this
- [[judgment-id]] — …

Each entry cites a case that actually exists in `judgments/`. A principle whose evidence list is
empty is a rule nobody earned; in graph view it shows up as an isolated node, which is the point.

## Scope and limits

Where this applies, and where it does not. A principle with no stated limit will be over-applied
until it produces something the person rejects — and that rejection becomes the case that narrows
it.

## Where it came from

`origin: promoted` means this was induced from the cases below and cleared the gate. `declared`
means the person stated it outright — no gate, because waiting for two sessions of corrections
before honoring an instruction already given in plain words is the system arguing with its operator.

A declared principle outranks promoted ones. Standards move, and the newest statement is the
current one.

## History

Standards move. When this principle is replaced, do not edit it in place: set `invalid_at`, point
`superseded_by` at the new note, and let the old one stand. How the standard changed is itself
worth reading, and the newer principle wins by recency, deterministically — not by argument.

- `YYYY-MM-DD` — promoted from N cases
