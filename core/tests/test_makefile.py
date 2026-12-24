"""The `Makefile`'s targets for each source of truth, named alike: its up, its down, its seed, and a contract tier that
names its source in the target, in the marker and in what the target selects (D-141).
"""

from __future__ import annotations

import re
import tomllib

import pytest
from pages import ROOT, targets

SOURCES = ("infrahub", "netbox", "nautobot")


def _recipe(target: str) -> list[str]:
    """The lines of `target`'s recipe in the `Makefile`; none where it has no rule."""
    found = re.search(rf"^{re.escape(target)}:.*\n((?:\t.*\n)*)", (ROOT / "Makefile").read_text(), re.MULTILINE)
    return found[1].splitlines() if found else []


@pytest.mark.parametrize("source", SOURCES)
def test_a_source_has_its_targets_by_name(source: str) -> None:
    wanted = {f"{source}-up", f"{source}-down", f"{source}-seed", f"contract-{source}"}
    assert wanted <= targets(), f"missing: {sorted(wanted - targets())}"


@pytest.mark.parametrize("source", SOURCES)
@pytest.mark.parametrize("home", ["{}", "readers/{}"])
def test_a_contract_tiers_marker_names_its_source(source: str, home: str) -> None:
    where = home.format(source)
    options = tomllib.loads((ROOT / where / "pyproject.toml").read_text())["tool"]["pytest"]["ini_options"]
    markers = {marker.partition(":")[0] for marker in options["markers"]}
    assert {marker for marker in markers if marker.startswith("contract")} == {f"contract_{source}"}, where
    assert f"not contract_{source}" in options["addopts"], where


@pytest.mark.parametrize("source", SOURCES)
def test_a_contract_target_selects_its_own_marker_in_both_homes(source: str) -> None:
    recipe = _recipe(f"contract-{source}")
    assert [line.split()[1] for line in recipe] == [source, f"readers/{source}"]
    assert all(f" -m contract_{source} " in line for line in recipe), recipe


def test_no_contract_tier_is_named_for_none() -> None:
    wrong = "a bare `make contract` reads as every source's and runs one"
    assert "contract" not in targets() and not _recipe("contract"), wrong
