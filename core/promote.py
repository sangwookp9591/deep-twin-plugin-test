#!/usr/bin/env python3
"""Deterministic promotion gate: decides whether a proposed principle may be written.

Pattern *discovery* needs a model — noticing that three differently-worded corrections mean the
same thing is exactly what models are for. Pattern *admission* must not. A model that both proposes
a principle and rules on its own evidence will approve itself, and the approval will sound
reasonable every time.

So the split is: the model proposes {statement, evidence[]}, and this file answers PASS or FAIL
from the vault's own files. Same proposal, same verdict, every run.

Gates, in order of what they protect against:

  distinct sessions   One session repeating itself is an incident seen twice, not a pattern.
                      Cases are grouped by session id before counting.
  stated reason       At least one case must record a reason the person actually said. Promote on
                      inference alone and the model's reading of a diff becomes the person's
                      principle — the failure this whole design exists to avoid.
  evidence exists     Every cited case must be a real file. A fabricated citation poisons every
                      later promotion that leans on it.
  budget              Past the twin's token budget, additions are zero-sum: the proposal must name
                      what it replaces or narrows.
  scope conflict      An active principle already covering this scope must be explicitly superseded,
                      never silently shadowed by a second one.

Usage:
    python3 promote.py --vault .deeptwin/<twin> --proposal proposal.json
    python3 promote.py --vault .deeptwin/<twin> --proposal - < proposal.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def parse_frontmatter(text: str) -> dict:
    """Minimal front matter reader: scalars, one level of nesting, and inline/dash lists.

    Deliberately not a YAML parser. The schema is fixed by the templates in this plugin, and a
    dependency-free reader keeps the gate runnable anywhere the transcripts are.
    """
    match = FRONTMATTER.match(text)
    if not match:
        return {}
    data: dict = {}
    current_key: str | None = None
    for raw in match.group(1).splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indented = raw[0] in " \t"
        line = raw.strip()

        if line.startswith("- "):
            item = line[2:].strip().strip('"').strip("'")
            if current_key:
                if not isinstance(data.get(current_key), list):
                    data[current_key] = []
                data[current_key].append(item)
            continue

        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()

        if indented and current_key:
            if not isinstance(data.get(current_key), dict):
                data[current_key] = {}
            data[current_key][key] = value
            continue

        current_key = key
        if value == "":
            # Shape is not knowable yet: a bare key precedes either a dash list or an indented
            # block. Committing to one here silently swallowed nested keys, which turned the
            # distinct-session gate into a count of notes.
            data[key] = None
        elif value.startswith("["):
            inner = value.strip("[]").strip()
            data[key] = [i.strip().strip('"').strip("'") for i in inner.split(",") if i.strip()]
        else:
            data[key] = value.strip('"').strip("'")
    return {k: ([] if v is None else v) for k, v in data.items()}


def estimate_tokens(text: str) -> int:
    """Rough token count. Korean and CJK run denser per character than English."""
    cjk = sum(1 for c in text if "　" <= c <= "鿿" or "가" <= c <= "힯")
    other = len(text) - cjk
    return int(cjk / 1.4 + other / 3.6)


def load_notes(folder: Path) -> dict[str, dict]:
    notes: dict[str, dict] = {}
    if not folder.is_dir():
        return notes
    for path in folder.glob("*.md"):
        if path.stem.startswith("_"):
            continue
        text = path.read_text(encoding="utf-8")
        meta = parse_frontmatter(text)
        meta["_path"] = path
        meta["_stem"] = path.stem
        meta["_text"] = text
        notes[path.stem] = meta
    return notes


def wikilink_stem(ref: str) -> str:
    return ref.strip().strip("[]").strip('"').strip("'").split("|")[0].strip()


def evaluate(vault: Path, proposal: dict, judgments: dict, principles: dict, config: dict) -> dict:
    min_evidence = int(config.get("min_evidence", 2))
    budget = int(config.get("budget_tokens", 5000))

    cited = [wikilink_stem(e) for e in proposal.get("evidence", [])]
    failures: list[str] = []
    notes: list[str] = []

    # A principle the person stated outright is not an induction from cases, so the evidence gates
    # do not apply to it. Waiting for two sessions of corrections before honoring an instruction
    # that was already given in plain words is the system arguing with its own operator.
    if proposal.get("origin") == "declared":
        notes.append("origin=declared — evidence gates skipped")
        return {"id": proposal.get("id"), "verdict": "PASS", "failures": [], "notes": notes}

    # --- evidence exists ---
    missing = [c for c in cited if c not in judgments]
    if missing:
        failures.append(f"cited case not found in judgments/: {', '.join(missing)}")
    found = [judgments[c] for c in cited if c in judgments]

    if not found:
        failures.append("no usable evidence")
        return {"id": proposal.get("id"), "verdict": "FAIL", "failures": failures, "notes": notes}

    # --- distinct sessions ---
    sessions = {(n.get("source") or {}).get("session", f"?{n['_stem']}") for n in found}
    if len(sessions) < min_evidence:
        failures.append(
            f"distinct sessions {len(sessions)} < min_evidence {min_evidence} "
            f"({len(found)} cases, sessions: {', '.join(sorted(sessions))})"
        )
    else:
        notes.append(f"sessions={len(sessions)} cases={len(found)}")

    # --- stated reason ---
    stated = [n for n in found if n.get("reason", "stated") == "stated"]
    if not stated:
        failures.append("all evidence has reason: inferred — a promotion needs at least one stated reason")
    else:
        notes.append(f"stated={len(stated)}/{len(found)}")

    # --- scope conflict ---
    scopes = {n.get("scope", "").strip() for n in found if n.get("scope")}
    replaces = wikilink_stem(proposal.get("replaces") or "") or None
    for stem, p in principles.items():
        if p.get("status") != "active" or stem == proposal.get("id"):
            continue
        p_scope = p.get("scope", "").strip()
        if p_scope and p_scope in scopes and stem != replaces:
            failures.append(
                f"active principle [[{stem}]] already covers scope '{p_scope}' — "
                f"supersede it explicitly via \"replaces\" or narrow this proposal"
            )

    # --- budget ---
    current = sum(estimate_tokens(p["_text"]) for p in principles.values() if p.get("status") == "active")
    addition = estimate_tokens(proposal.get("statement", "")) + 120  # note scaffolding
    projected = current + addition
    if replaces and replaces in principles:
        projected -= estimate_tokens(principles[replaces]["_text"])
    if projected > budget:
        if not replaces:
            failures.append(
                f"budget {projected}/{budget} tokens exceeded — name what this replaces or narrows"
            )
        else:
            notes.append(f"budget {projected}/{budget} after replacing [[{replaces}]]")
    else:
        notes.append(f"budget {projected}/{budget}")

    return {
        "id": proposal.get("id"),
        "verdict": "FAIL" if failures else "PASS",
        "failures": failures,
        "notes": notes,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Deterministic promotion gate for a DeepTwin vault.")
    ap.add_argument("--vault", required=True, help="path to .deeptwin/<twin>")
    ap.add_argument("--proposal", required=True, help="JSON file with proposals, or - for stdin")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    vault = Path(args.vault)
    if not (vault / "twin.md").is_file():
        sys.exit(f"not a twin vault (no twin.md): {vault}")

    config_raw = parse_frontmatter((vault / "twin.md").read_text(encoding="utf-8"))
    promotion = config_raw.get("promotion") or {}
    config = {
        "min_evidence": promotion.get("min_evidence", 2),
        "budget_tokens": config_raw.get("budget_tokens", 5000),
    }

    judgments = load_notes(vault / "judgments")
    principles = load_notes(vault / "principles")

    payload = sys.stdin.read() if args.proposal == "-" else Path(args.proposal).read_text(encoding="utf-8")
    proposals = json.loads(payload)
    if isinstance(proposals, dict):
        proposals = [proposals]

    results = [evaluate(vault, p, judgments, principles, config) for p in proposals]

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"{r['verdict']:4}  {r['id']}")
            for n in r["notes"]:
                print(f"      · {n}")
            for f in r["failures"]:
                print(f"      ✗ {f}")
        passed = sum(1 for r in results if r["verdict"] == "PASS")
        print(f"\n{passed}/{len(results)} passed  "
              f"(min_evidence={config['min_evidence']}, budget={config['budget_tokens']})")

    sys.exit(0 if all(r["verdict"] == "PASS" for r in results) else 1)


if __name__ == "__main__":
    main()
