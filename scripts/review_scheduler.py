#!/usr/bin/env python3
"""Deterministic Spaced Repetition & Mastery Ledger CLI for cyber-tutor.

Implements an SM-2 inspired scheduler combined with 5-level mastery tracking
(L0-L4) and misconception flags. Uses only the Python standard library.
"""

import argparse
import datetime as dt
import json
import os
import sys
from typing import Any, Dict, List


VALID_LEVELS = ("L0", "L1", "L2", "L3", "L4")


def today_str() -> str:
    return dt.date.today().isoformat()


def parse_date(value: str) -> dt.date:
    return dt.date.fromisoformat(value)


def load_ledger(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        return {"version": 1, "updated_at": today_str(), "items": {}}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_ledger(path: str, data: Dict[str, Any]) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    data["updated_at"] = today_str()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def cmd_init(args: argparse.Namespace) -> int:
    if os.path.exists(args.file) and not args.force:
        print(f"Ledger already exists: {args.file} (use --force to overwrite)")
        return 0
    ledger = {"version": 1, "updated_at": today_str(), "items": {}}
    save_ledger(args.file, ledger)
    print(f"Initialized mastery ledger at {args.file}")
    return 0


def compute_next_schedule(
    prev_interval: int,
    prev_reps: int,
    prev_ef: float,
    score: int,
    has_misconception: bool,
) -> tuple[int, int, float]:
    """Compute (interval_days, repetitions, ease_factor) using SM-2 rules."""
    if has_misconception or score < 3:
        new_reps = 0
        new_interval = 1
        new_ef = max(1.3, prev_ef - 0.2)
    else:
        if prev_reps == 0:
            new_interval = 1
        elif prev_reps == 1:
            new_interval = 4
        else:
            new_interval = max(1, round(prev_interval * prev_ef))
        new_reps = prev_reps + 1
        new_ef = prev_ef + (0.1 - (5 - score) * (0.08 + (5 - score) * 0.02))
        new_ef = max(1.3, round(new_ef, 2))
    return new_interval, new_reps, new_ef


def cmd_record(args: argparse.Namespace) -> int:
    if args.score < 0 or args.score > 5:
        print("Error: --score must be between 0 and 5", file=sys.stderr)
        return 1
    if args.level not in VALID_LEVELS:
        print(f"Error: --level must be one of {VALID_LEVELS}", file=sys.stderr)
        return 1

    review_date = parse_date(args.date) if args.date else dt.date.today()
    ledger = load_ledger(args.file)
    items: Dict[str, Any] = ledger.setdefault("items", {})
    existing = items.get(args.id, {})

    prev_interval = int(existing.get("interval_days", 0))
    prev_reps = int(existing.get("repetitions", 0))
    prev_ef = float(existing.get("ease_factor", 2.5))
    has_misconception = bool(args.error)

    interval, reps, ef = compute_next_schedule(
        prev_interval, prev_reps, prev_ef, args.score, has_misconception
    )
    next_due = (review_date + dt.timedelta(days=interval)).isoformat()

    history: List[Dict[str, Any]] = existing.get("history", [])
    entry: Dict[str, Any] = {
        "date": review_date.isoformat(),
        "score": args.score,
        "level": args.level,
    }
    if args.error:
        entry["error"] = args.error
    history.append(entry)

    items[args.id] = {
        "id": args.id,
        "topic": args.topic or existing.get("topic", args.id),
        "level": args.level,
        "last_score": args.score,
        "last_reviewed": review_date.isoformat(),
        "interval_days": interval,
        "repetitions": reps,
        "ease_factor": ef,
        "next_review": next_due,
        "active_misconception": args.error if args.error else "",
        "history": history[-20:],
    }

    save_ledger(args.file, ledger)
    print(
        f"Recorded '{args.id}' ({items[args.id]['topic']}): "
        f"level={args.level}, score={args.score}/5, next_review={next_due} (in {interval}d)"
    )
    return 0


def cmd_due(args: argparse.Namespace) -> int:
    ref_date = parse_date(args.date) if args.date else dt.date.today()
    ledger = load_ledger(args.file)
    items = ledger.get("items", {})

    due_items = []
    for item in items.values():
        next_rev = parse_date(item["next_review"])
        overdue_days = (ref_date - next_rev).days
        has_err = bool(item.get("active_misconception"))
        if overdue_days >= 0 or has_err:
            due_items.append((has_err, overdue_days, item))

    due_items.sort(key=lambda x: (not x[0], -x[1], x[2]["id"]))

    if args.json:
        print(json.dumps([x[2] for x in due_items], ensure_ascii=False, indent=2))
        return 0

    if not due_items:
        print(f"No items due for review as of {ref_date.isoformat()}.")
        return 0

    print(f"Due for review as of {ref_date.isoformat()} ({len(due_items)} items):")
    for has_err, overdue_days, item in due_items:
        tag = "[MISCONCEPTION] " if has_err else ""
        status = f"overdue {overdue_days}d" if overdue_days > 0 else "due today"
        if overdue_days < 0:
            status = f"scheduled {item['next_review']}"
        err_suffix = f" | error: {item['active_misconception']}" if has_err else ""
        print(
            f"- {tag}{item['id']} ({item['topic']}) | {item['level']} | "
            f"{status}{err_suffix}"
        )
    return 0


def cmd_summary(args: argparse.Namespace) -> int:
    ref_date = parse_date(args.date) if args.date else dt.date.today()
    ledger = load_ledger(args.file)
    items = ledger.get("items", {})

    counts = {lvl: 0 for lvl in VALID_LEVELS}
    overdue = 0
    misconceptions = []
    for item in items.values():
        lvl = item.get("level", "L0")
        counts[lvl] = counts.get(lvl, 0) + 1
        if (ref_date - parse_date(item["next_review"])).days >= 0:
            overdue += 1
        if item.get("active_misconception"):
            misconceptions.append(f"{item['id']} ({item['active_misconception']})")

    total = len(items)
    print(f"Total tracked concepts: {total}")
    print(
        "Mastery breakdown: "
        + ", ".join(f"{lvl}={counts[lvl]}" for lvl in VALID_LEVELS)
    )
    print(f"Due/overdue reviews: {overdue}")
    if misconceptions:
        print("Active misconceptions:")
        for m in misconceptions:
            print(f"- {m}")
    else:
        print("Active misconceptions: none")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Spaced repetition & mastery ledger CLI for cyber-tutor."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize an empty mastery ledger.")
    p_init.add_argument("file", help="Path to mastery_ledger.json")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing file")
    p_init.set_defaults(func=cmd_init)

    p_rec = sub.add_parser("record", help="Record a verification or review outcome.")
    p_rec.add_argument("file", help="Path to mastery_ledger.json")
    p_rec.add_argument("--id", required=True, help="Stable kebab-case concept ID")
    p_rec.add_argument("--topic", default="", help="Human-readable concept name")
    p_rec.add_argument("--score", type=int, required=True, help="Recall/verification score (0-5)")
    p_rec.add_argument("--level", required=True, choices=VALID_LEVELS, help="Mastery level (L0-L4)")
    p_rec.add_argument("--error", default="", help="Active misconception note (resets interval)")
    p_rec.add_argument("--date", default="", help="Review date YYYY-MM-DD (default: today)")
    p_rec.set_defaults(func=cmd_record)

    p_due = sub.add_parser("due", help="List concepts due for review or with misconceptions.")
    p_due.add_argument("file", help="Path to mastery_ledger.json")
    p_due.add_argument("--date", default="", help="Reference date YYYY-MM-DD (default: today)")
    p_due.add_argument("--json", action="store_true", help="Output JSON")
    p_due.set_defaults(func=cmd_due)

    p_sum = sub.add_parser("summary", help="Print a concise progress summary.")
    p_sum.add_argument("file", help="Path to mastery_ledger.json")
    p_sum.add_argument("--date", default="", help="Reference date YYYY-MM-DD (default: today)")
    p_sum.set_defaults(func=cmd_summary)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
