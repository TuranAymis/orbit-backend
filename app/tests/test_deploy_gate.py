"""Keeps the production gate in .github/workflows closed by default."""

import os
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"


def load(name: str) -> dict[Any, Any]:
    return yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8-sig"))


def triggers(workflow: dict[Any, Any]) -> dict[str, Any]:
    # YAML 1.1 reads the bare key `on` as True.
    return workflow[True]


def test_ci_runs_lint_and_tests_on_push_and_pull_request() -> None:
    ci = load("ci.yml")
    assert set(triggers(ci)) == {"push", "pull_request", "workflow_call"}
    assert {"lint", "test"} <= set(ci["jobs"])
    assert "python scripts/lint.py" in [step.get("run") for step in ci["jobs"]["lint"]["steps"]]
    assert "python -m pytest" in [step.get("run") for step in ci["jobs"]["test"]["steps"]]
    for job in ci["jobs"].values():
        assert "continue-on-error" not in job
        assert all("continue-on-error" not in step for step in job["steps"])


def test_deploy_is_manual_and_unconfirmed_by_default() -> None:
    on = triggers(load("deploy.yml"))
    assert set(on) == {"workflow_dispatch"}
    assert on["workflow_dispatch"]["inputs"]["onay"]["default"] == ""


def test_publish_requires_confirmation_and_passing_checks() -> None:
    jobs = load("deploy.yml")["jobs"]
    assert jobs["checks"]["uses"] == "./.github/workflows/ci.yml"
    assert set(jobs["publish"]["needs"]) == {"authorize", "checks"}
    # Status functions such as always() would let publish run after failed checks.
    assert jobs["publish"]["if"] == "needs.authorize.outputs.publish == 'true'"
    assert jobs["publish"]["environment"] == "production"


@pytest.mark.parametrize(
    ("confirmation", "ref", "exit_code", "output"),
    [
        ("", "refs/heads/main", 0, "publish=false\n"),
        ("yayinla", "refs/heads/main", 1, ""),
        ("YAYINLA", "refs/heads/task/1-x", 1, ""),
        ("YAYINLA", "refs/tags/main", 1, ""),
        ("YAYINLA", "refs/heads/main", 0, "publish=true\n"),
    ],
)
def test_authorize_script(
    tmp_path: Path, confirmation: str, ref: str, exit_code: int, output: str
) -> None:
    script = load("deploy.yml")["jobs"]["authorize"]["steps"][0]["run"]
    output_file = tmp_path / "output"
    output_file.touch()
    result = subprocess.run(
        ["bash", "-e", "-c", script],
        env={
            "PATH": os.environ["PATH"],
            "CONFIRMATION": confirmation,
            "GITHUB_REF": ref,
            "GITHUB_OUTPUT": str(output_file),
        },
        capture_output=True,
        check=False,
    )
    assert result.returncode == exit_code
    assert output_file.read_text() == output
