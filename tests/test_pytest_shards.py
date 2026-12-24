from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "pytest_shards.py"
DURATIONS = ROOT / ".github" / "pytest-durations.json"
SHARDS = 4  # the matrix of .github/workflows/test.yml


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("pytest_shards", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _legacy_test_files() -> list[str]:
    found = {
        path.relative_to(ROOT).as_posix()
        for pattern in ("test_*.py", "*_test.py")
        for path in (ROOT / "tests").rglob(pattern)
    }
    return sorted(name for name in found if not name.startswith("tests/platform/"))


def test_every_legacy_test_file_is_in_exactly_one_shard() -> None:
    shards = _load().shards(SHARDS)
    assert len(shards) == SHARDS
    assert all(shards)
    names = [name for shard in shards for name in shard]
    assert sorted(names) == _legacy_test_files()
    assert len(names) == len(set(names))
    assert "tests/test_pytest_shards.py" in names


def test_platform_suites_are_left_out() -> None:
    assert any((ROOT / "tests" / "platform").rglob("test_*.py"))
    names = [name for shard in _load().shards(SHARDS) for name in shard]
    assert not [name for name in names if name.startswith("tests/platform/")]


def test_every_measured_file_exists() -> None:
    measured = json.loads(DURATIONS.read_text(encoding="utf-8"))
    assert measured
    assert not [name for name in measured if not (ROOT / name).is_file()]


def test_unmeasured_file_weighs_as_the_longest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "tests").mkdir()
    for name in ("test_a.py", "test_b.py", "test_c.py"):
        (tmp_path / "tests" / name).write_text("", encoding="utf-8")
    durations = tmp_path / "durations.json"
    durations.write_text(json.dumps({"tests/test_a.py": 10.0, "tests/test_b.py": 1.0}), encoding="utf-8")
    module = _load()
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "DURATIONS", durations)
    # test_c.py counts 10: test_a.py and test_c.py fill one shard each, test_b.py joins the first. With a weight
    # below 10, test_c.py would have joined test_b.py instead.
    assert module.shards(2) == [["tests/test_a.py", "tests/test_b.py"], ["tests/test_c.py"]]


def test_shard_number_out_of_range_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    module = _load()
    monkeypatch.setattr("sys.argv", ["pytest_shards.py", "5", str(SHARDS)])
    with pytest.raises(SystemExit, match=r"shard 5 is not in 1\.\.4"):
        module.main()
