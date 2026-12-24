"""A make variable that was renamed is refused by the name it had, wherever it is given, in one line that says its new
name: make ignores a variable it does not read, so the old name would be passed over for the default without a word.

`make -n` prints each target's command and runs none of it.
"""

from __future__ import annotations

import os
import subprocess

import pytest
from pages import ROOT

RENAMED = {
    "REF": ("INFRAHUB_REF", ("infrahub-register",)),
    "SEED_BRANCH": ("INFRAHUB_BRANCH", ("infrahub-seed",)),
    "GOLDEN_CONFIG_VERSION": ("NAUTOBOT_GOLDEN_CONFIG_VERSION", ("nautobot-up",)),
    "NAUTOBOT_PYTHON": ("NAUTOBOT_PYTHON_VERSION", ("nautobot-up",)),
}
CASES = [(old, new, target) for old, (new, targets) in RENAMED.items() for target in targets]


def _make(target: str, *given: str, **environment: str) -> subprocess.CompletedProcess[str]:
    """`make -n target`, `given` on its command line and `environment` around it, with none of the names around it and
    a `local/` that holds nothing, as on a fresh clone: what a target would first build there is printed too."""
    outside = {"MAKEFLAGS", "MAKELEVEL", "MAKEOVERRIDES", "MFLAGS", *RENAMED, *(new for new, _ in RENAMED.values())}
    kept = {k: v for k, v in os.environ.items() if k not in outside}
    return subprocess.run(
        ["make", "-n", target, "LOCAL=/nonexistent", *given],
        cwd=ROOT, env=kept | environment, capture_output=True, text=True, check=False,
    )


@pytest.mark.parametrize(("old", "new", "target"), CASES)
def test_the_old_name_is_refused_with_the_new_one(old: str, new: str, target: str) -> None:
    for ran in (_make(target, f"{old}=x"), _make(target, **{old: "x"})):
        assert ran.returncode == 2 and not ran.stdout, ran.stdout
        assert len(ran.stderr.splitlines()) == 1 and f"{old} is now {new}" in ran.stderr, ran.stderr


def test_no_branch_to_register_is_refused_before_anything_is_built() -> None:
    ran = _make("infrahub-register", "INFRAHUB_REF=")
    assert ran.returncode == 2 and not ran.stdout, ran.stdout
    assert len(ran.stderr.splitlines()) == 1 and "INFRAHUB_REF is empty" in ran.stderr, ran.stderr


@pytest.mark.parametrize(("old", "new", "target"), CASES)
def test_the_new_name_is_read(old: str, new: str, target: str) -> None:
    ran = _make(target, f"{new}=read-by-make")
    assert ran.returncode == 0 and "read-by-make" in ran.stdout, ran.stderr


@pytest.mark.parametrize("target", ["lint", "nautobot-down"])
def test_an_old_name_a_shell_still_holds_stops_no_other_target(target: str) -> None:
    """A source's stop among them: whatever versions it is given, it stops what runs."""
    ran = _make(target, **dict.fromkeys(RENAMED, "x"))
    assert ran.returncode == 0, ran.stderr
