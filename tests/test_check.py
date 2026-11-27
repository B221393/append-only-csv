import tempfile
from pathlib import Path

import pytest

from append_only_csv.__main__ import main
from append_only_csv.core import check


@pytest.fixture
def workdir():
    # shortcut: pytest の tmp_path は TEMP の ACL で失敗する環境があるため tempfile を使う
    with tempfile.TemporaryDirectory() as d:
        yield Path(d)


def write(workdir: Path, text: str) -> Path:
    p = workdir / "log.csv"
    p.write_text(text, encoding="utf-8")
    return p


def test_clean_log(workdir):
    f = write(workdir, "t,id\n2026-01-01T00:00:00,1\n2026-01-01T00:00:01,2\n")
    assert check(f, "t", "id") == ([], 2)


def test_duplicate_key_and_time_reversal(workdir):
    f = write(workdir, "t,id\n2026-01-01T00:00:02,1\n2026-01-01T00:00:01,1\n")
    issues, rows = check(f, "t", "id")
    assert rows == 2
    assert [i.kind for i in issues] == ["duplicate-key", "time-order"]


def test_ragged_row(workdir):
    f = write(workdir, "t,id\n2026-01-01T00:00:00,1\n2026-01-01T00:00:01\n")
    issues, _ = check(f)
    assert issues[0].kind == "column-count"
    assert issues[0].line == 3


def test_unparsable_time(workdir):
    f = write(workdir, "t\n2026-13-99\n")
    issues, _ = check(f, "t")
    assert issues[0].kind == "unparsable-time"


def test_missing_column(workdir):
    f = write(workdir, "t\n2026-01-01T00:00:00\n")
    with pytest.raises(ValueError, match="column not found"):
        check(f, "nope")


def test_main_exit_code(workdir, capsys):
    f = write(workdir, "t\n2026-01-01T00:00:01\n2026-01-01T00:00:00\n")
    assert main([str(f), "--time-col", "t"]) == 1
    assert "issues=1" in capsys.readouterr().out
