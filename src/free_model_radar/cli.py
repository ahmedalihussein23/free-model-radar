"""CLI for refreshing and inspecting a local point-in-time model catalog."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .catalog import fetch_catalog, freshness_hours


def main() -> None:
    parser = argparse.ArgumentParser(prog="free-model-radar")
    commands = parser.add_subparsers(dest="command", required=True)
    refresh = commands.add_parser("refresh", help="fetch the public OpenRouter models catalog")
    refresh.add_argument("--output", default="catalog.json")
    show = commands.add_parser("list", help="print cached free variants; does not refresh automatically")
    show.add_argument("--input", default="catalog.json")
    show.add_argument("--limit", type=int, default=100)
    status = commands.add_parser("status", help="report snapshot age and whether it exceeds the freshness threshold")
    status.add_argument("--input", default="catalog.json")
    status.add_argument("--max-age-hours", type=float, default=24.0)
    args = parser.parse_args()
    try:
        if args.command == "refresh":
            snapshot = fetch_catalog()
            Path(args.output).write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(json.dumps({"status": "refreshed", "records": snapshot["record_count"], "checked_at_utc": snapshot["checked_at_utc"], "output": args.output}))
        else:
            snapshot = json.loads(Path(args.input).read_text(encoding="utf-8"))
            age = freshness_hours(snapshot)
            if args.command == "status":
                print(json.dumps({"records": snapshot.get("record_count", 0), "age_hours": round(age, 2), "stale": age > args.max_age_hours, "checked_at_utc": snapshot.get("checked_at_utc")}, indent=2))
            else:
                for model in snapshot.get("models", [])[:max(0, args.limit)]:
                    print(f"{model['id']}\tcontext={model['context_length'] or 'unknown'}\tchecked={model['checked_at_utc']}")
                print(f"snapshot_age_hours={age:.2f}", file=sys.stderr)
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(f"free-model-radar: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
