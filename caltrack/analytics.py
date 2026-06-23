"""Progress analytics over a workout log: volume, PRs, streaks, skill ladders."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date as date_cls
from datetime import timedelta

from .model import Entry, Log
from .skills import LADDERS, Ladder, reached_level


@dataclass
class ExerciseStats:
    exercise: str
    sessions: int
    total_sets: int
    total_reps: int
    total_hold_seconds: float
    best_set_reps: int | None
    best_hold_seconds: float | None
    best_weight: float | None
    est_one_rep_max: float | None


def est_one_rep_max(weight: float, reps: int) -> float:
    """Epley formula. Meaningful only for weighted, low-rep work."""
    return round(weight * (1 + reps / 30.0), 1)


def exercise_stats(log: Log, exercise: str) -> ExerciseStats:
    entries = log.for_exercise(exercise)
    sessions = len({e.date for e in entries})
    total_sets = sum(e.sets for e in entries)
    total_reps = sum(e.rep_volume for e in entries)
    total_hold = sum(e.hold_volume for e in entries)

    rep_entries = [e for e in entries if e.reps is not None]
    hold_entries = [e for e in entries if e.hold_seconds is not None]
    weighted = [e for e in entries if e.weight and e.weight > 0 and e.reps]

    best_reps = max((e.reps for e in rep_entries), default=None)
    best_hold = max((e.hold_seconds for e in hold_entries), default=None)
    best_weight = max((e.weight for e in weighted), default=None)
    best_1rm = max((est_one_rep_max(e.weight, e.reps) for e in weighted), default=None)

    return ExerciseStats(
        exercise=exercise.strip().lower(),
        sessions=sessions, total_sets=total_sets,
        total_reps=total_reps, total_hold_seconds=total_hold,
        best_set_reps=best_reps, best_hold_seconds=best_hold,
        best_weight=best_weight, est_one_rep_max=best_1rm,
    )


def all_stats(log: Log) -> list[ExerciseStats]:
    return [exercise_stats(log, ex) for ex in log.exercises()]


@dataclass
class StreakInfo:
    current_days: int
    longest_days: int
    total_sessions: int
    distinct_days: int


def streaks(log: Log, *, today: str | None = None) -> StreakInfo:
    days = sorted({date_cls.fromisoformat(d) for d in log.dates()})
    if not days:
        return StreakInfo(0, 0, 0, 0)

    longest = run = 1
    for prev, cur in zip(days, days[1:]):
        run = run + 1 if (cur - prev) == timedelta(days=1) else 1
        longest = max(longest, run)

    # current streak: consecutive days ending at the most recent logged day,
    # still "current" only if that day is today or yesterday relative to `today`.
    ref = date_cls.fromisoformat(today) if today else days[-1]
    current = 0
    if (ref - days[-1]).days <= 1:
        current = 1
        for i in range(len(days) - 1, 0, -1):
            if (days[i] - days[i - 1]) == timedelta(days=1):
                current += 1
            else:
                break

    total_sessions = len({(e.date, e.exercise) for e in log.entries})
    return StreakInfo(current_days=current, longest_days=longest,
                      total_sessions=total_sessions, distinct_days=len(days))


@dataclass
class SkillProgress:
    skill: str
    level_index: int        # -1 if nothing reached
    level_name: str
    next_level: str | None
    total_levels: int

    @property
    def percent(self) -> float:
        if self.total_levels <= 1:
            return 100.0
        return round(100 * (self.level_index + 1) / self.total_levels, 1)


def skill_progress(log: Log, skill: str) -> SkillProgress:
    ladder = LADDERS.get(skill)
    if ladder is None:
        raise ValueError(f"unknown skill {skill!r}; known: {', '.join(sorted(LADDERS))}")
    return _progress_for(ladder, log.exercises())


def all_skill_progress(log: Log) -> list[SkillProgress]:
    names = log.exercises()
    return [_progress_for(LADDERS[s], names) for s in sorted(LADDERS)]


def _progress_for(ladder: Ladder, exercise_names: list[str]) -> SkillProgress:
    idx = reached_level(ladder, exercise_names)
    name = ladder.levels[idx].name if idx >= 0 else "(not started)"
    nxt = ladder.levels[idx + 1].name if 0 <= idx < len(ladder.levels) - 1 else None
    if idx < 0 and ladder.levels:
        nxt = ladder.levels[0].name
    return SkillProgress(skill=ladder.skill, level_index=idx, level_name=name,
                         next_level=nxt, total_levels=len(ladder.levels))
