"""One adapter per solution: it reads that solution's recorded runs into the one run record."""
from __future__ import annotations

from pathlib import Path

from . import solution_02, solution_03, solution_07, solution_09, solution_10

ALL = (solution_02, solution_03, solution_07, solution_09, solution_10)


def read_all(repo_root: Path) -> list[dict]:
    """Every recorded real-model run in the repository, as run records, in a fixed order."""
    return [record for adapter in ALL for record in adapter.read_all(repo_root)]
