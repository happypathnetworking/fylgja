"""The `Makefile`'s targets for each source of truth, named alike: its up, its down, its seed, and a contract tier that
names its source in the target, in the marker and in what the target selects (D-141).
"""

from __future__ import annotations

import re
import tomllib

import pytest
from pages import ROOT, targets

SOURCES = ("infrahub", "netbox", "nautobot")
ORDER = tuple(
    target
    for source in SOURCES
    for target in (f"{source}-up", f"{source}-down", f"{source}-register", f"{source}-seed", f"contract-{source}")
    if target != "netbox-register" and target != "nautobot-register"
)
"""Every source's targets in the one order the `Makefile`, its `.PHONY` and `CONTRIBUTING.md`'s table give them."""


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


def test_the_sources_targets_have_one_order() -> None:
    makefile = (ROOT / "Makefile").read_text()
    phony = makefile[makefile.index(".PHONY:"):makefile.index("\n\n", makefile.index(".PHONY:"))].split()
    rules = re.findall(r"^([a-z-]+):(?!=)", makefile, re.MULTILINE)
    rows = re.findall(r"^\| `make ([a-z-]+)", (ROOT / "CONTRIBUTING.md").read_text(), re.MULTILINE)
    for where, named in ((".PHONY", phony), ("the rules", rules), ("the table", rows)):
        assert tuple(name for name in named if name in ORDER) == ORDER, where


def test_every_recipe_reaches_the_venv_through_VENV() -> None:
    recipes = [line for line in (ROOT / "Makefile").read_text().splitlines() if line.startswith("\t")]
    by_hand = [line.strip() for line in recipes if ".venv/bin" in line.replace("$(LOCAL)/infrahub/.venv/bin", "")]
    assert not by_hand, by_hand
    moved = [line for line in recipes if line.startswith("\tcd ") and "VENV" in line]
    assert moved, "the parse is blind"
    lost = [line.strip() for line in moved if "$(VENV)" in line.replace("$(abspath $(VENV))", "")]
    assert not lost, f"a path from the root, read in another directory: {lost}"
