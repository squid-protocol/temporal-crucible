# ==============================================================================
# temporal-crucible
# Copyright (c) 2026 Joe Esquibel
# Licensed under the PolyForm Noncommercial License 1.0.0 (see LICENSE).
# ==============================================================================
"""Which `function_data` columns the keyword-grammar scorers count as signals.

The scorers used to take every column not on an exclusion list. Newer engines add columns that are not signals, some of
them text (`macros_used`, `return_type`, ...), and SQLite evaluates any text as > 0, so each would be scored as a signal.
The frozen list is the 89 columns KW-P scored on engine `b64f42bf`. Stdlib only, so CI can test it.
"""
from __future__ import annotations

import pathlib
import sys

SIGNALS_FILE = pathlib.Path(__file__).resolve().parent.parent / "events" / "sources" / "kw_signals_b64f42bf.txt"


def frozen_signals(path=SIGNALS_FILE) -> list[str]:
    return [s.strip() for s in pathlib.Path(path).read_text().splitlines() if s.strip()]


def signal_columns(con, known=(), require_all=False) -> list[str]:
    """The frozen signals in this database, in its own column order (the seeded shuffles depend on that order).

    Columns in neither the frozen list nor `known` are reported on stderr. A frozen signal stored as text is an error;
    so is a missing one when `require_all` is set, otherwise it is reported.
    """
    frozen = set(frozen_signals())
    cols = [(c[1], (c[2] or "").upper()) for c in con.execute("PRAGMA table_info(function_data)")]
    sig = [c for c, _ in cols if c in frozen]
    text = [c for c, t in cols if c in frozen and "TEXT" in t]
    if text:
        raise ValueError(f"signal columns stored as text: {', '.join(text)}")
    missing = sorted(frozen - set(sig))
    if missing and require_all:
        raise ValueError(f"signal columns missing from this database: {', '.join(missing)}")
    if missing:
        print(f"signal columns missing from this database: {', '.join(missing)}", file=sys.stderr)
    ignored = [c for c, _ in cols if c not in frozen and c not in known]
    if ignored:
        print(f"columns not in the frozen signal list, ignored: {', '.join(ignored)}", file=sys.stderr)
    return sig
