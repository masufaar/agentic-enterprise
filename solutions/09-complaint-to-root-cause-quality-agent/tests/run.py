"""Run the tests without pytest: `python tests/run.py` or `python -m qualityscope test`.

The tests are plain functions named test_*, with plain asserts and no fixtures, so
pytest runs them too (`pytest -q`) where it is installed. Each is called once here.
"""
import importlib
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULES = ["test_foundations", "test_controls", "test_agents"]


def main() -> int:
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import conftest  # noqa: F401  sets the paths to this solution, the Control Tower and the shared harness
    passed, failed = 0, []
    for name in MODULES:
        module = importlib.import_module(name)
        for label, test in vars(module).items():
            if not label.startswith("test_") or not callable(test):
                continue
            try:
                test()
                passed += 1
            except Exception:
                failed.append(f"{name}.{label}")
                print(f"FAILED {name}.{label}\n{traceback.format_exc()}")
    print(f"{passed} passed, {len(failed)} failed")
    for label in failed:
        print(f"  failed: {label}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
