#!/usr/bin/env python3
"""Deterministic extraction of human turns and outcome signals from agent transcripts.

No model runs here. This stage only decides what is *evidence* and what is noise, so that the
classification stage receives a small, honest corpus instead of a large, contaminated one.

Two facts drive the design, both measured rather than assumed:

  1. Transcripts are mostly not human speech. In a 88MB project directory, 110 records carried the
     `user` role and roughly 20 were typed by a person. The rest were slash-command echoes, skill
     injections, hook notices, task notifications and session summaries.

  2. Interruption beats keywords. Matching correction words scored 21% precision on that corpus;
     taking the turn that follows `[Request interrupted by user]` scored 67%. Stopping the agent
     mid-flight *is* the correction, and unlike a word list it is language-neutral.

Usage:
    python3 extract.py --project <path-or-slug> --out corpus.jsonl
    python3 extract.py --all --out corpus.jsonl --since 2026-06-01
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

PROJECTS_ROOT = Path.home() / ".claude" / "projects"

# --- noise ---------------------------------------------------------------------------------
# Every pattern below was observed in a real transcript. Do not add speculative ones: a filter
# that drops real speech is worse than one that lets a little noise through, because the
# classification stage can reject noise but cannot recover what was never extracted.

SYNTHETIC_PREFIX = (
    "<local-command-caveat>",
    "<local-command-stdout>",
    "<command-name>",
    "<command-message>",
    "<command-args>",
    "<task-notification>",
    "<system-reminder>",
    "Caveat:",
    "Base directory for this skill:",
    "This session is being continued from a previous conversation",
    "A session-scoped Stop hook is now active",
    "You are working inside Orca",
    "You have 1 orchestration message",
)

SYNTHETIC_CONTAINS = (
    "Base directory for this skill:",
    "orchestration message. Run `orca",
)

# Multi-agent harnesses inject messages that carry the `user` role but were written by another
# agent: coordinator instructions, worker dispatches, orchestration mailbox notices. They read like
# commands from a person and are the largest remaining noise class once the obvious prefixes are
# gone. Extend with --exclude for a harness not covered here.
SYNTHETIC_REGEX = (
    re.compile(r"^You have \d+ orchestration message"),
    re.compile(r"^-{2,}\s*Orchestration Messages"),
    re.compile(r"^\[(코디네이터|coordinator|orchestrator|supervisor|dispatcher)\b", re.IGNORECASE),
    re.compile(r'^Run the "[^"]+" workflow\.'),
    re.compile(r"^(From|To): TERM_[0-9A-F-]{8,}", re.IGNORECASE),
)

INTERRUPT_MARKERS = (
    "[Request interrupted by user]",
    "[Request interrupted by user for tool use]",
)

# An attachment header with no prose is metadata; the same header followed by prose is speech.
IMAGE_HEADER = re.compile(r"^\[Image[^\]]*\]\s*")

# Bare slash command with no argument carries an intent but no judgment.
BARE_COMMAND = re.compile(r"^/[a-z][a-z0-9:_-]*$", re.IGNORECASE)

SECRET = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})"
)

CORRECTION_WORDS = re.compile(
    # Kept deliberately small. This is a secondary signal; interruption is the primary one.
    r"(말고|빼고|아니라|아닌데|그게 아니|다시|줄여|짧게|바꿔|고쳐|별로|이상해|"
    r"instead|not that|no,|revert|undo|too (long|verbose|much)|rewrite)",
    re.IGNORECASE,
)

# A correction is stated up front. Scanning a long pasted document end to end matches words
# that belong to the quoted material, not to the person speaking.
CORRECTION_SCAN = 200

PRAISE_WORDS = re.compile(r"(좋아|좋다|굿|맘에 든다|완벽|perfect|nice|exactly|looks good|lgtm)", re.IGNORECASE)


def normalize(text: str) -> str:
    return " ".join(text.split())


def is_synthetic(text: str, extra: tuple = ()) -> bool:
    t = text.lstrip()
    if any(t.startswith(p) for p in SYNTHETIC_PREFIX):
        return True
    if any(c in t[:400] for c in SYNTHETIC_CONTAINS):
        return True
    if any(r.search(t) for r in SYNTHETIC_REGEX):
        return True
    if any(r.search(t) for r in extra):
        return True
    stripped = IMAGE_HEADER.sub("", t).strip()
    if not stripped:  # attachment header only
        return True
    if BARE_COMMAND.match(stripped):
        return True
    return False


def redact(text: str) -> str:
    return SECRET.sub("[REDACTED]", text)


def message_text(record: dict) -> str | None:
    """Return the prose a human typed, or None for tool results and structured payloads."""
    content = record.get("message", {}).get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        parts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        joined = "\n".join(p for p in parts if p)
        return joined or None
    return None


def assistant_text(record: dict, limit: int = 600) -> str:
    content = record.get("message", {}).get("content")
    if isinstance(content, str):
        return normalize(content)[:limit]
    if isinstance(content, list):
        parts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        return normalize("\n".join(p for p in parts if p))[:limit]
    return ""


def extract_session(path: Path, extra_noise: tuple = ()) -> list[dict]:
    """Extract human turns from one session, each tagged with the signal that precedes it."""
    turns: list[dict] = []
    interrupted = False          # previous human record was an interruption marker
    last_assistant = ""          # what the agent had just produced — i.e. what was rejected
    seen: list[str] = []         # normalized human turns, for reissue detection

    with path.open(errors="ignore") as fh:
        for line in fh:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue

            kind = record.get("type")

            if kind == "assistant":
                text = assistant_text(record)
                if text:
                    last_assistant = text
                continue

            if kind != "user":
                continue

            text = message_text(record)
            if not text or not text.strip():
                continue
            flat = normalize(text)

            if flat in INTERRUPT_MARKERS:
                interrupted = True
                continue

            if is_synthetic(flat, extra_noise):
                continue

            body = redact(IMAGE_HEADER.sub("", flat).strip())

            if interrupted and last_assistant:
                signal = "interrupt"
            elif any(body == s for s in seen):
                signal = "reissue"
            elif CORRECTION_WORDS.search(body[:CORRECTION_SCAN]):
                signal = "correction"
            elif PRAISE_WORDS.search(body):
                signal = "praise"
            else:
                signal = "none"

            turns.append({
                "session": path.stem,
                "project": path.parent.name,
                "ts": record.get("timestamp", "")[:19],
                "signal": signal,
                "text": body,
                # What the agent had just produced. For interrupt/correction turns this is the
                # artifact the person rejected, and a judgment case is meaningless without it.
                "rejected": last_assistant if signal in ("interrupt", "correction", "reissue") else "",
            })

            seen.append(body)
            interrupted = False

    return turns


def session_files(project: str | None, use_all: bool) -> list[Path]:
    if not PROJECTS_ROOT.is_dir():
        sys.exit(f"transcript root not found: {PROJECTS_ROOT}")
    if use_all:
        dirs = [d for d in PROJECTS_ROOT.iterdir() if d.is_dir()]
    elif project:
        candidate = Path(project)
        if candidate.is_dir() and candidate.parent == PROJECTS_ROOT:
            dirs = [candidate]
        else:
            slug = project if project.startswith("-") else "-" + str(Path(project).resolve()).strip("/").replace("/", "-")
            match = PROJECTS_ROOT / slug
            if not match.is_dir():
                sys.exit(f"no transcripts for project: {project}\nlooked for: {match}")
            dirs = [match]
    else:
        sys.exit("pass --project <path> or --all")
    return sorted((f for d in dirs for f in d.glob("*.jsonl")), key=lambda p: p.stat().st_mtime)


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract human turns and outcome signals from transcripts.")
    ap.add_argument("--project", help="project path (e.g. ~/Project/app) or transcript slug")
    ap.add_argument("--all", action="store_true", help="every project")
    ap.add_argument("--out", default="-", help="output .jsonl path, or - for stdout")
    ap.add_argument("--since", help="ISO date; keep turns on or after it")
    ap.add_argument("--signals", default="interrupt,correction,reissue",
                    help="comma-separated signals to keep, or 'all'")
    ap.add_argument("--exclude", action="append", default=[],
                    help="extra regex for harness-injected noise; repeatable")
    args = ap.parse_args()

    keep = None if args.signals == "all" else set(args.signals.split(","))
    extra_noise = tuple(re.compile(p) for p in args.exclude)

    turns: list[dict] = []
    files = session_files(args.project, args.all)
    # The same turn can appear in more than one session file when a session is resumed or forked.
    seen_keys: set[tuple[str, str]] = set()
    for path in files:
        for turn in extract_session(path, extra_noise):
            key = (turn["ts"], turn["text"])
            if key in seen_keys:
                continue
            seen_keys.add(key)
            turns.append(turn)

    total = len(turns)
    if args.since:
        turns = [t for t in turns if t["ts"] >= args.since]
    if keep is not None:
        turns = [t for t in turns if t["signal"] in keep]

    stream = sys.stdout if args.out == "-" else open(args.out, "w")
    try:
        for t in turns:
            stream.write(json.dumps(t, ensure_ascii=False) + "\n")
    finally:
        if stream is not sys.stdout:
            stream.close()

    counts: dict[str, int] = {}
    for t in turns:
        counts[t["signal"]] = counts.get(t["signal"], 0) + 1
    summary = " ".join(f"{k}={v}" for k, v in sorted(counts.items())) or "none"
    print(f"sessions={len(files)} human_turns={total} kept={len(turns)} [{summary}]", file=sys.stderr)


if __name__ == "__main__":
    main()
