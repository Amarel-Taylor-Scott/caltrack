"""caltrack CLI — log calisthenics workouts and track progress."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date as date_cls
from pathlib import Path

from .__version__ import __version__
from .analytics import all_skill_progress, all_stats, skill_progress, streaks
from .coach import summarize
from .model import Log
from .parse import parse
from .skills import LADDERS

DEFAULT_LOG = os.environ.get("CALTRACK_LOG", str(Path.home() / ".caltrack.jsonl"))


def _today() -> str:
    return date_cls.today().isoformat()


def cmd_add(args: argparse.Namespace) -> int:
    date = args.date or _today()
    entries = parse(args.text, date=date, bodyweight=args.bodyweight)
    if not entries:
        print("error: could not parse any exercise from input", file=sys.stderr)
        return 1
    log = Log(entries=entries)
    log.append_to(args.log)
    for e in entries:
        desc = _describe_entry(e)
        print(f"logged {date}: {desc}")
    return 0


def _describe_entry(e) -> str:
    if e.is_hold:
        base = f"{e.sets}x{e.hold_seconds:g}s {e.exercise}"
    elif e.reps is not None:
        base = f"{e.sets}x{e.reps} {e.exercise}"
    else:
        base = e.exercise
    if e.weight:
        base += f" ({'+' if e.weight > 0 else ''}{e.weight:g})"
    return base


def cmd_parse(args: argparse.Namespace) -> int:
    entries = parse(args.text, date=args.date or _today(), bodyweight=args.bodyweight)
    print(json.dumps([e.to_dict() for e in entries], indent=2))
    return 0


def cmd_log(args: argparse.Namespace) -> int:
    log = Log.load(args.log)
    entries = log.entries
    if args.exercise:
        entries = log.for_exercise(args.exercise)
    for e in entries[-args.tail:] if args.tail else entries:
        print(f"{e.date}  {_describe_entry(e)}")
    print(f"\n{len(entries)} entr(ies).")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    log = Log.load(args.log)
    stats = [s for s in all_stats(log)
             if not args.exercise or s.exercise == args.exercise.strip().lower()]
    if not stats:
        print("no matching entries", file=sys.stderr)
        return 1
    for s in stats:
        bits = [f"{s.sessions} sessions", f"{s.total_sets} sets"]
        if s.total_reps:
            bits.append(f"{s.total_reps} reps")
        if s.total_hold_seconds:
            bits.append(f"{s.total_hold_seconds:g}s hold")
        if s.best_set_reps:
            bits.append(f"best {s.best_set_reps} reps")
        if s.best_hold_seconds:
            bits.append(f"max {s.best_hold_seconds:g}s")
        if s.best_weight:
            bits.append(f"+{s.best_weight:g} max load")
        if s.est_one_rep_max:
            bits.append(f"~1RM {s.est_one_rep_max:g}")
        print(f"{s.exercise:<22} {' · '.join(bits)}")
    return 0


def cmd_streak(args: argparse.Namespace) -> int:
    st = streaks(Log.load(args.log), today=args.today or _today())
    print(f"current streak:  {st.current_days} day(s)")
    print(f"longest streak:  {st.longest_days} day(s)")
    print(f"distinct days:   {st.distinct_days}")
    print(f"total sessions:  {st.total_sessions}")
    return 0


def cmd_progress(args: argparse.Namespace) -> int:
    log = Log.load(args.log)
    if args.skill:
        try:
            items = [skill_progress(log, args.skill)]
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
    else:
        items = all_skill_progress(log)
    for sp in items:
        bar = _bar(sp.percent)
        nxt = f"  → next: {sp.next_level}" if sp.next_level else "  (maxed)"
        print(f"{sp.skill:<14} {bar} {sp.percent:5.1f}%  {sp.level_name}{nxt}")
    return 0


def _bar(percent: float, width: int = 20) -> str:
    filled = round(width * percent / 100)
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def cmd_coach(args: argparse.Namespace) -> int:
    log = Log.load(args.log)
    if not log.entries:
        print("no entries yet — log a workout with `caltrack add`", file=sys.stderr)
        return 1
    print(summarize(log, today=args.today or _today()))
    return 0


def cmd_skills(_: argparse.Namespace) -> int:
    for name, ladder in sorted(LADDERS.items()):
        levels = " → ".join(lv.name for lv in ladder.levels)
        print(f"{name}: {levels}")
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"caltrack {__version__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="caltrack",
                                description="Track calisthenics progress from the command line.")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--log", default=DEFAULT_LOG, help=f"log file (default {DEFAULT_LOG})")
    sub = p.add_subparsers(dest="command")

    pa = sub.add_parser("add", help="Log a workout, e.g. caltrack add '3x8 pull-ups, 60s plank'")
    pa.add_argument("text")
    pa.add_argument("--date", default="", help="ISO date (default: today)")
    pa.add_argument("--bodyweight", type=float, default=None)
    pa.set_defaults(func=cmd_add)

    pp = sub.add_parser("parse", help="Parse shorthand to JSON without saving")
    pp.add_argument("text")
    pp.add_argument("--date", default="")
    pp.add_argument("--bodyweight", type=float, default=None)
    pp.set_defaults(func=cmd_parse)

    pl = sub.add_parser("log", help="Show logged entries")
    pl.add_argument("--exercise", default="")
    pl.add_argument("--tail", type=int, default=0, help="show only the last N entries")
    pl.set_defaults(func=cmd_log)

    pst = sub.add_parser("stats", help="Per-exercise volume and PRs")
    pst.add_argument("--exercise", default="")
    pst.set_defaults(func=cmd_stats)

    psk = sub.add_parser("streak", help="Training streaks")
    psk.add_argument("--today", default="", help="reference date (testing)")
    psk.set_defaults(func=cmd_streak)

    ppr = sub.add_parser("progress", help="Skill-progression ladders")
    ppr.add_argument("skill", nargs="?", default="", help=f"one of: {', '.join(sorted(LADDERS))}")
    ppr.set_defaults(func=cmd_progress)

    pc = sub.add_parser("coach", help="Plain-language progress summary")
    pc.add_argument("--today", default="")
    pc.set_defaults(func=cmd_coach)

    sub.add_parser("skills", help="List built-in skill ladders").set_defaults(func=cmd_skills)
    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
