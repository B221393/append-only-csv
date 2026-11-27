"""追記専用CSVの検査."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class Issue:
    line: int
    kind: str
    detail: str


def check(
    path: Path,
    time_col: str | None = None,
    key_col: str | None = None,
) -> tuple[list[Issue], int]:
    """CSVを読み，問題点とデータ行数を返す."""
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        return [], 0

    header = rows[0]

    def col_index(name: str) -> int:
        if name not in header:
            raise ValueError(f"column not found: {name}")
        return header.index(name)

    t_i = col_index(time_col) if time_col else None
    k_i = col_index(key_col) if key_col else None
    seen: set[str] = set()
    last_time: datetime | None = None
    issues: list[Issue] = []

    # shortcut: 行番号は論理レコード基準．引用符内に改行があるCSVでは実際の行とずれる
    for line, row in enumerate(rows[1:], start=2):
        if len(row) != len(header):
            issues.append(Issue(line, "column-count", f"{len(row)} != {len(header)}"))
            continue
        if k_i is not None:
            key = row[k_i]
            if key in seen:
                issues.append(Issue(line, "duplicate-key", key))
            seen.add(key)
        if t_i is not None:
            try:
                now = datetime.fromisoformat(row[t_i])
            except ValueError:
                issues.append(Issue(line, "unparsable-time", row[t_i]))
                continue
            if last_time is not None and now < last_time:
                issues.append(
                    Issue(line, "time-order", f"{row[t_i]} < {last_time.isoformat()}")
                )
            last_time = now

    return issues, len(rows) - 1
