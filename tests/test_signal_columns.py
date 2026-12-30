"""The keyword-grammar scorers use a frozen signal list, whatever columns the engine adds."""
import contextlib
import io
import pathlib
import sqlite3
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from signal_columns import frozen_signals, signal_columns  # noqa: E402


def db(signals, extra=()):
    con = sqlite3.connect(":memory:")
    cols = ["id INTEGER", "loc INTEGER", *[f"{s} INTEGER" for s in signals], *extra]
    con.execute(f"CREATE TABLE function_data ({', '.join(cols)})")
    return con


def pick(con, **kw):
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        return signal_columns(con, known={"id", "loc"}, **kw), err.getvalue()


class SignalColumns(unittest.TestCase):
    def test_list_is_the_89_columns_kwp_scored(self):
        s = frozen_signals()
        self.assertEqual((len(s), len(set(s))), (89, 89))
        self.assertIn("def_cleanup", s)

    def test_keeps_database_order(self):
        order = frozen_signals()[::-1]
        self.assertEqual(pick(db(order)), (order, ""))

    def test_new_engine_columns_are_ignored_and_named(self):
        s = frozen_signals()
        got, err = pick(db(s, ["macros_used TEXT", "struct_short_circuit INTEGER"]))
        self.assertEqual(got, s)
        self.assertIn("macros_used, struct_short_circuit", err)

    def test_missing_signal(self):
        con = db([c for c in frozen_signals() if c != "def_cleanup"])
        got, err = pick(con)
        self.assertEqual(len(got), 88)
        self.assertIn("def_cleanup", err)
        with self.assertRaisesRegex(ValueError, "def_cleanup"):
            pick(con, require_all=True)

    def test_text_signal_is_refused(self):
        s = frozen_signals()
        with self.assertRaisesRegex(ValueError, s[0]):
            pick(db(s[1:], [f"{s[0]} TEXT"]))


if __name__ == "__main__":
    unittest.main()
