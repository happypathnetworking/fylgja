# Where each pin lives, and where its upstream's releases are read

This file lists every pin: where it is written in the tree, and where its upstream announces
a release, for a pass's "Detect". It holds no version. `CONTRIBUTING.md`, "Tooling", states
most of the versions and the rule they are chosen by: a release at least two weeks old on the
day it is chosen, but where its row says the maintainer chose otherwise. A site is named here,
never linked: `infrahub/tests/test_tree.py` refuses a URL of a host outside the public
references it lists.

A pin written in several places moves in all of them in one commit, with the row of "Tooling"
that states it. After a pin of a `pyproject.toml` moves, the lock is made again by `uv lock`
in the same commit.

## Sources of truth

Each moves by its reader's own "Upgrading" section, which names every line that holds the
version; the rows below are where a pass reads it.

| Pin | In the tree | Releases |
|---|---|---|
| Infrahub | `Makefile` `INFRAHUB_VERSION`; `SUPPORTED` in `readers/infrahub/src/fylgja_infrahub/transport.py`; `readers/infrahub/README.md`, "Supported Infrahub versions" | GitHub releases of `opsmill/infrahub` |
| infrahub-sdk | `Makefile` `INFRAHUB_SDK_VERSION` | PyPI, `infrahub-sdk` |
| The schema library | `infrahub/schema/dcim/COMMIT` | GitHub, `opsmill/schema-library`: the newest commit of its default branch that is two weeks old |
| NetBox | `Makefile` `NETBOX_VERSION`; `SUPPORTED` in `readers/netbox/src/fylgja_netbox/transport.py`; `readers/netbox/README.md`, "Supported NetBox versions" | GitHub releases of `netbox-community/netbox` |
| netbox-docker | `Makefile` `NETBOX_DOCKER_VERSION` | GitHub releases of `netbox-community/netbox-docker` |
| netbox-branching | `Makefile` `NETBOX_BRANCHING_VERSION`; `SUPPORTED`, as NetBox's | PyPI, `netboxlabs-netbox-branching` |
| Nautobot | `Makefile` `NAUTOBOT_VERSION`; `SUPPORTED` in `readers/nautobot/src/fylgja_nautobot/transport.py`; `readers/nautobot/README.md`, "Supported Nautobot versions" | GitHub releases of `nautobot/nautobot`; Docker Hub, `networktocode/nautobot`, for the image on the pinned Python |
| Golden Config | `Makefile` `NAUTOBOT_GOLDEN_CONFIG_VERSION`; `SUPPORTED`, as Nautobot's | PyPI, `nautobot-golden-config` |
| Postgres, Redis (Nautobot's) | `nautobot/dev/compose.yml`, each by tag and digest | Docker Hub, `postgres` and `redis` |

## Runtimes and network operating systems

| Pin | In the tree | Releases |
|---|---|---|
| containerlab | `CONTRIBUTING.md`, "Tooling"; the host's install | GitHub releases of `srl-labs/containerlab`. It is pinned to the version clabernetes embeds, and moves with it |
| clabernetes | `CONTRIBUTING.md`, "Tooling"; the cluster's install | GitHub releases of `srl-labs/clabernetes` |
| k3s, kubectl, crane, Docker, Docker Compose | `CONTRIBUTING.md`, "Tooling"; the host's and the cluster's installs | Each project's GitHub releases. A move is the maintainer's act on the host or the cluster, then a reading |
| Versity S3 Gateway | `deploy/versity.yaml`, twice; `deploy/README.md`; `core/tests/test_deploy.py`; `core/tests/fake_s3.py`; `core/tests/live/test_object_store_live.py`; `CONTRIBUTING.md`; the cluster's install | GitHub releases of `versity/versitygw`. The live tier reads it before the cluster's is moved |
| SR Linux | `psp/nokia_srlinux.yaml`, `versions` and each image's `ref` | GitHub Container Registry, `nokia/srlinux` |
| cEOS | `psp/arista_eos.yaml`, `versions` and each image's `ref` | Arista's download site, behind a login: ask the maintainer what is there |

A network operating system's version is what a platform package was measured on. A new one is
measured, by the live tier and the conformance suite on it, before the package lists it.

## Python, uv and the build

| Pin | In the tree | Releases |
|---|---|---|
| Python | `requires-python` in each `pyproject.toml`; the `Dockerfile`'s base image, by tag and digest, twice, and its row in `design/architecture.md`; `nautobot/dev/compose.yml`'s `git` image; `Makefile` `NAUTOBOT_PYTHON_VERSION`; `.github/workflows/ci.yml` and `publish.yml`, `python-version`; the comments beside each, and the tests that hold them, which `make test` names | python.org's release pages; Docker Hub, `python` |
| uv | Every place `CONTRIBUTING.md`, "Tooling", names under its table | GitHub releases of `astral-sh/uv` |
| setuptools | `build-constraints.txt` | PyPI, `setuptools`. Taken by hand after a wheel check passes on it |
| The base install's floors and the `server` extra's pins | `core/pyproject.toml`; each reader's `pyproject.toml` | PyPI, each project |
| pytest, ruff, mypy, rfc8785, types-PyYAML | The `dev` extra of `core/pyproject.toml` and of each reader's | PyPI, each project |
| Everything else the lock holds | `uv.lock` | Moved only by `uv lock` when a pin above moves |

## GitHub Actions

| Pin | In the tree | Releases |
|---|---|---|
| Each action | Each `uses:` line of `.github/workflows/ci.yml` and `publish.yml`: a commit, with the release named beside it | GitHub releases of the action's repository. `gh api repos/<owner>/<repo>/git/ref/tags/<tag>` gives the commit a tag names |

## fylgja-examples

Its `CONTRIBUTING.md`, "Tooling", is its own list. Its pins of the core and the readers move
when a release of them exists, never before: it installs what is published.

| Pin | In its tree | Releases |
|---|---|---|
| Prefect | Its orchestrator's `pyproject.toml`, then `uv lock`; `CONTRIBUTING.md`, "Tooling" | PyPI, `prefect`. How a cancelled run ends is read again on a new one |
| Infrahub, its SDK and the schema library; NetBox, netbox-docker and netbox-branching | Its own `Makefile` and `infrahub/schema/dcim/COMMIT` | As above; moved after this repository's |
