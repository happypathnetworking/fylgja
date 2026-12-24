"""A development source's volumes are removed by `PURGE=1` on a make command line, and by nothing the environment holds:
a `PURGE=1` a shell exports, or a `local/.env` loaded with `set -a`, reaches no stop that says the volumes are kept.

One a make above hands down counts as a command line's. `make -n` prints each stop's command and runs none of it.
"""

from __future__ import annotations

import os
import subprocess

import pytest
from pages import ROOT

STOPS = ("infrahub-down", "netbox-down", "nautobot-down")


def _purges(stop: str, *given: str, **environment: str) -> bool:
    """Whether `make -n stop`, `given` on its command line and `environment` around it, prints `--purge`."""
    # what a make above this test handed down is left out: it would count as a command line's
    kept = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "MAKEOVERRIDES", "MFLAGS", "PURGE")}
    printed = subprocess.run(
        ["make", "-n", stop, *given], cwd=ROOT, env=kept | environment, capture_output=True, text=True, check=True
    ).stdout
    assert " down " in printed, printed
    return "--purge" in printed


@pytest.mark.parametrize("stop", STOPS)
def test_a_stop_keeps_the_volumes_unless_told(stop: str) -> None:
    assert not _purges(stop)


@pytest.mark.parametrize("stop", STOPS)
def test_a_purge_of_the_environments_removes_nothing(stop: str) -> None:
    assert not _purges(stop, PURGE="1")


@pytest.mark.parametrize("stop", STOPS)
def test_a_purge_on_the_command_line_is_taken_at_1_alone(stop: str) -> None:
    assert _purges(stop, "PURGE=1")
    assert _purges(stop, "PURGE=1", PURGE="yes")
    assert not _purges(stop, "PURGE=yes")


@pytest.mark.parametrize("stop", STOPS)
def test_a_purge_a_make_above_hands_down_is_a_command_lines(stop: str) -> None:
    assert _purges(stop, MAKEFLAGS=" -- PURGE=1")
