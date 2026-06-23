"""Data model + JSONL persistence for calisthenics workout entries.

One workout *entry* is one exercise performed in a session: some number of sets of
either reps (e.g. 3x8 pull-ups) or an isometric hold (e.g. 3x30s L-sit), optionally
with added/assisted weight and the athlete's bodyweight that day.

Entries are stored as JSON Lines — one JSON object per line — so a log is a plain,
append-only, diffable text file.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Entry:
    date: str                       # ISO date, e.g. "2026-06-23"
    exercise: str                   # normalized lower-case name, e.g. "pull-ups"
    sets: int = 1
    reps: int | None = None         # reps per set (for dynamic exercises)
    hold_seconds: float | None = None   # seconds per set (for isometric holds)
    weight: float | None = None     # added (+) or assisted (-) load; None = bodyweight
    bodyweight: float | None = None
    notes: str = ""
    raw: str = ""                   # the original input text, if parsed

    # -- derived ----------------------------------------------------------
    @property
    def is_hold(self) -> bool:
        return self.hold_seconds is not None

    @property
    def rep_volume(self) -> int:
        """Total reps across all sets (0 for holds)."""
        return self.sets * self.reps if self.reps is not None else 0

    @property
    def hold_volume(self) -> float:
        """Total hold seconds across all sets (0 for rep exercises)."""
        return self.sets * self.hold_seconds if self.hold_seconds is not None else 0.0

    def to_dict(self) -> dict:
        return {k: v for k, v in asdict(self).items() if v not in (None, "", 0.0) or k in ("sets",)}

    @classmethod
    def from_dict(cls, d: dict) -> "Entry":
        allowed = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in d.items() if k in allowed})


@dataclass
class Log:
    entries: list[Entry] = field(default_factory=list)

    def add(self, entry: Entry) -> None:
        self.entries.append(entry)

    def exercises(self) -> list[str]:
        return sorted({e.exercise for e in self.entries})

    def for_exercise(self, name: str) -> list[Entry]:
        key = name.strip().lower()
        return [e for e in self.entries if e.exercise == key]

    def dates(self) -> list[str]:
        return sorted({e.date for e in self.entries})

    # -- persistence ------------------------------------------------------
    @classmethod
    def load(cls, path: str | Path) -> "Log":
        p = Path(path)
        if not p.exists():
            return cls()
        entries = []
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                entries.append(Entry.from_dict(json.loads(line)))
        return cls(entries=entries)

    def save(self, path: str | Path) -> None:
        lines = [json.dumps(e.to_dict()) for e in self.entries]
        Path(path).write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    def append_to(self, path: str | Path) -> None:
        with open(path, "a", encoding="utf-8") as f:
            for e in self.entries:
                f.write(json.dumps(e.to_dict()) + "\n")
