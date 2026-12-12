"""Split the legacy test files into the shards of .github/workflows/test.yml.

Usage: python3 .github/pytest_shards.py <shard> <shards>
Prints the test files of shard <shard> (1-based), one per line.

Every test file pytest collects by default (`test_*.py`, `*_test.py`) under tests/, apart from the platform suites in
tests/platform, lands in exactly one shard. The files are balanced by their measured durations in
.github/pytest-durations.json (longest first, each into the shard with the least time so far); a file without a
measurement counts with the longest measured duration, so a new file never makes a shard silently too long. Update the
durations when a shard comes close to its time limit.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DURATIONS = ROOT / ".github" / "pytest-durations.json"
EXCLUDED = ("tests/platform/",)


def test_files() -> list[str]:
    found = {
        path.relative_to(ROOT).as_posix()
        for pattern in ("test_*.py", "*_test.py")
        for path in (ROOT / "tests").rglob(pattern)
    }
    return sorted(name for name in found if not name.startswith(EXCLUDED))


def shards(count: int) -> list[list[str]]:
    measured: dict[str, float] = json.loads(DURATIONS.read_text(encoding="utf-8"))
    fallback = max(measured.values(), default=1.0)
    files = test_files()
    weight = {name: measured.get(name, fallback) for name in files}
    loads = [0.0] * count
    result: list[list[str]] = [[] for _ in range(count)]
    for name in sorted(files, key=lambda item: (-weight[item], item)):
        index = loads.index(min(loads))
        loads[index] += weight[name]
        result[index].append(name)
    assert sorted(name for shard in result for name in shard) == files
    return [sorted(shard) for shard in result]


def main() -> None:
    shard, count = int(sys.argv[1]), int(sys.argv[2])
    if not 1 <= shard <= count:
        raise SystemExit(f"shard {shard} is not in 1..{count}")
    selected = shards(count)[shard - 1]
    if not selected:
        raise SystemExit(f"shard {shard} of {count} has no test file")
    print("\n".join(selected))


if __name__ == "__main__":
    main()
