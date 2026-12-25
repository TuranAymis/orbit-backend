import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "lint.py"
spec = importlib.util.spec_from_file_location("orbit_lint", SCRIPT)
assert spec and spec.loader
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("def broken(:\n", "syntax error"),
        ("return 1\n", "syntax error"),
        ("import os\n", "unused import 'os'"),
        ("def run():\n    return missing\n", "undefined name 'missing'"),
        ("try:\n    pass\nexcept:\n    pass\n", "bare except"),
        ("breakpoint()\n", "leftover breakpoint()"),
    ],
)
def test_reports_problem(source: str, expected: str) -> None:
    findings = lint.check_source(source, "sample.py")
    assert len(findings) == 1
    assert expected in findings[0][1]


@pytest.mark.parametrize(
    "source",
    [
        "from a import User\nx: 'list[User]' = []\n",
        "import a.b\na.b.run()\n",
        "import os  # noqa\n",
        "def outer():\n    value = 1\n    def inner():\n        return value\n    return inner\n",
        "def setup():\n    global state\n    state = 1\ndef read():\n    return state\n",
        "class Item:\n    size = 1\n    double = size * 2\n",
        "values = [item for item in range(3)]\nprint(values, __file__)\n",
    ],
)
def test_accepts_valid_code(source: str) -> None:
    assert lint.check_source(source, "sample.py") == []


def test_package_init_may_reexport() -> None:
    assert lint.check_source("from a import b\n", "pkg/__init__.py") == []


def test_exit_codes(tmp_path: Path) -> None:
    sample = tmp_path / "sample.py"
    sample.write_text("import os\n", encoding="utf-8")
    assert lint.main([str(sample)]) == 1
    sample.write_text("import os\nprint(os.sep)\n", encoding="utf-8")
    assert lint.main([str(sample)]) == 0
    assert lint.main([str(tmp_path / "missing")]) == 1
