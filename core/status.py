#!/usr/bin/env python3
"""Show the state of a twin: what has been absorbed, what is waiting, what has not been mined yet.

The loop is only maintainable if it is visible. Without a status view the vault becomes a place
things go into, and the questions that actually matter — is anything close to promotion? has
feedback arrived since the last mine? is the budget nearly spent? — need a directory listing and
mental arithmetic to answer.

This prints facts only. Clustering orphan cases into a proposed principle is a judgment call and
belongs to /deeptwin:backpass; here they are simply listed with their session spread so the
threshold is visible.

Usage:
    python3 status.py --vault .deeptwin/<twin>
    python3 status.py --vault .deeptwin/<twin> --recent 15
    python3 status.py --vault .deeptwin/<twin> --no-mine     # skip the unmined-signal scan
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.promote import estimate_tokens, load_notes, parse_frontmatter, wikilink_stem  # noqa: E402

COLOR = sys.stdout.isatty()


def c(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m" if COLOR else text


DIM, BOLD, GREEN, YELLOW, RED, CYAN = "2", "1", "32", "33", "31", "36"
WIDTH = 78


def rule(label: str = "") -> str:
    if not label:
        return c("─" * WIDTH, DIM)
    return c(f"{label} " + "─" * max(0, WIDTH - len(label) - 1), DIM)


def display_width(text: str) -> int:
    """East Asian characters occupy two terminal columns."""
    return sum(2 if ("　" <= ch <= "鿿" or "가" <= ch <= "힯" or "！" <= ch <= "～") else 1 for ch in text)


def pad(text: str, width: int) -> str:
    return text + " " * max(0, width - display_width(text))


def clip(text: str, width: int) -> str:
    """Truncate by display width, not character count — CJK runs two columns per character."""
    if display_width(text) <= width:
        return text
    out, used = "", 0
    for ch in text:
        w = display_width(ch)
        if used + w > width - 1:
            return out + "…"
        out += ch
        used += w
    return out


def title_of(note: dict) -> str:
    for line in note["_text"].splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return note["_stem"]


def unmined(vault: Path, since: str | None) -> tuple[int, str] | None:
    """Count signals recorded after the newest judgment case."""
    script = Path(__file__).resolve().parent / "extract.py"
    project = vault.parent.parent
    cmd = [sys.executable, str(script), "--project", str(project), "--out", "-"]
    if since:
        cmd += ["--since", since]
    try:
        run = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (subprocess.SubprocessError, OSError) as exc:
        return None if not isinstance(exc, subprocess.TimeoutExpired) else (0, "scan timed out")
    if run.returncode != 0:
        return None
    lines = [l for l in run.stdout.splitlines() if l.strip()]
    signals = Counter()
    for line in lines:
        try:
            signals[json.loads(line)["signal"]] += 1
        except (json.JSONDecodeError, KeyError):
            continue
    detail = " · ".join(f"{k} {v}" for k, v in sorted(signals.items())) or "—"
    return len(lines), detail


def main() -> None:
    ap = argparse.ArgumentParser(description="Show the state of a DeepTwin vault.")
    ap.add_argument("--vault", required=True)
    ap.add_argument("--recent", type=int, default=8, help="how many recent cases to list")
    ap.add_argument("--no-mine", action="store_true", help="skip scanning transcripts for new signals")
    args = ap.parse_args()

    vault = Path(args.vault)
    twin_file = vault / "twin.md"
    if not twin_file.is_file():
        sys.exit(f"not a twin vault (no twin.md): {vault}")

    config = parse_frontmatter(twin_file.read_text(encoding="utf-8"))
    promotion = config.get("promotion") or {}
    min_evidence = int(promotion.get("min_evidence", 2))
    budget = int(config.get("budget_tokens", 5000))

    judgments = load_notes(vault / "judgments")
    principles = load_notes(vault / "principles")
    memory = load_notes(vault / "memory")
    holdout = [p for p in (vault / "holdout").glob("*.md") if p.stem not in ("README", "scores")]

    active = {k: v for k, v in principles.items() if v.get("status") == "active"}
    used = sum(estimate_tokens(p["_text"]) for p in active.values())
    reasons = Counter(j.get("reason", "stated") for j in judgments.values())

    # --- header ---
    print()
    print(f"  {c(config.get('name', vault.name), BOLD)}   {c(clip(config.get('scope', ''), 56), DIM)}")
    print(f"  {rule()}")

    ratio = used / budget if budget else 0
    budget_color = GREEN if ratio < 0.7 else (YELLOW if ratio < 0.95 else RED)
    print(f"  principles  {pad(f'{len(active)} active', 22)}"
          f"{c(f'{used} / {budget} tokens', budget_color)}")
    print(f"  judgments   {pad(f'{len(judgments)} cases', 22)}"
          f"{c('stated ' + str(reasons['stated']), GREEN)}"
          f" · {c('inferred ' + str(reasons['inferred']), DIM)}")

    scores_file = vault / "holdout" / "scores.md"
    last_score = "—"
    if scores_file.is_file():
        for line in reversed(scores_file.read_text(encoding="utf-8").splitlines()):
            if line.startswith("score:"):
                last_score = line.split(":", 1)[1].strip()
                break
    print(f"  holdout     {pad(f'{len(holdout)} pairs', 22)}score: {last_score}")
    print(f"  memory      {len(memory)}")

    if len(holdout) < 10:
        print(f"  {c(f'홀드아웃 {len(holdout)}쌍 — 10쌍 미만이면 점수가 흔들립니다', YELLOW)}")

    # --- recent cases ---
    ordered = sorted(judgments.values(), key=lambda n: str(n.get("date", "")), reverse=True)
    print()
    print(f"  {rule('최근 판단')}")
    if not ordered:
        print(f"  {c('아직 없음 — /deeptwin:mine 으로 시작하세요', DIM)}")
    for note in ordered[: args.recent]:
        date = str(note.get("date", ""))[5:]
        signal = str(note.get("signal", ""))
        reason = str(note.get("reason", "stated"))
        project = (note.get("source") or {}).get("project", "")
        linked = bool(note.get("principles"))
        mark = c("●", GREEN) if linked else c("○", DIM)
        print(f"  {mark} {c(date, DIM)}  {c(pad(signal, 11), CYAN)}{pad(clip(title_of(note), 34), 36)}"
              f"{c(pad(reason, 10), GREEN if reason == 'stated' else DIM)}{c(project, DIM)}")
    if ordered:
        print(f"  {c('● 원칙에 연결됨   ○ 미연결', DIM)}")

    # --- promotion candidates ---
    orphans = [n for n in judgments.values() if not n.get("principles")]
    print()
    print(f"  {rule('승격 대기')}")
    if not orphans:
        print(f"  {c('모든 판단이 원칙에 연결되어 있습니다', DIM)}")
    else:
        groups: dict[str, list[dict]] = {}
        for note in orphans:
            groups.setdefault(str(note.get("scope", "(범위 미지정)")), []).append(note)
        for scope, notes in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            sessions = {(n.get("source") or {}).get("session", n["_stem"]) for n in notes}
            stated = sum(1 for n in notes if n.get("reason", "stated") == "stated")
            ok_sessions = len(sessions) >= min_evidence
            ok_stated = stated >= 1
            mark = c("✓", GREEN) if (ok_sessions and ok_stated) else c("✗", RED)
            blockers = []
            if not ok_sessions:
                blockers.append(f"세션 {len(sessions)}/{min_evidence}")
            if not ok_stated:
                blockers.append("진술된 근거 0")
            note_txt = c("  ← " + ", ".join(blockers), RED) if blockers else c("  ← 게이트 통과", GREEN)
            print(f"  {mark} {pad(clip(scope, 30), 32)}{c(f'{len(notes)}건', DIM)}  "
                  f"세션 {len(sessions)} · stated {stated}{note_txt}")
        print(f"  {c('클러스터링은 /deeptwin:backpass 가 제안합니다. 여기 표시는 범위별 집계입니다.', DIM)}")

    # --- unmined ---
    print()
    print(f"  {rule('미채굴 신호')}")
    newest = max((str(n.get("date", "")) for n in judgments.values()), default="")
    if args.no_mine:
        print(f"  {c('건너뜀 (--no-mine)', DIM)}")
    else:
        result = unmined(vault, newest or None)
        if result is None:
            print(f"  {c('트랜스크립트를 읽지 못했습니다', DIM)}")
        else:
            count, detail = result
            since = f"{newest} 이후" if newest else "전체 기간"
            if count:
                print(f"  {c(f'{count}건', YELLOW)}  {c(since, DIM)}   {c(detail, DIM)}")
                print(f"  {c('/deeptwin:mine 또는 /deeptwin:absorb 로 흡수하세요', DIM)}")
            else:
                print(f"  {c(f'없음  ({since})', DIM)}")
    print()


if __name__ == "__main__":
    main()
