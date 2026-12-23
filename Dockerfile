# The core's image (D-062): fylgja-core-server, with the platform and probe packages its wheel carries
# (D-106), run as a user that is not root. `make image` builds it, tagged by its commit, and `make imagecheck` runs
# it. The build context is .dockerignore's allow-list. No containerlab: a core in a pod serves the
# clabernetes driver alone.

# python:3.14.10-slim, Python 3.14.10 on Debian trixie: the index's digest, read 2026-12-23, the
# index built 2026-11-27. Every pin is a release at least two weeks old when chosen (CONTRIBUTING.md,
# D-039): 3.14.10 is the newest Python whose release was, that day.
FROM python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604 AS build

# uv 0.13.13, from Astral's image: the index's digest, read 2026-12-23, the image built 2026-12-04.
# It is copied into this stage alone: no uv in the image, and no pip in the venv; the base image's
# own pip under /usr/local is untouched. The version is the root pyproject.toml's
# required-version, which a test holds equal (D-108).
COPY --from=ghcr.io/astral-sh/uv:0.13.13@sha256:b22461f453ec935bce4a4c3f81f6a0b108868936a28d19ba268187a561bb27af /uv /usr/local/bin/uv

# The tree's layout: core/setup.py copies into the wheel the formats its CORE_FORMATS names, each
# byte for byte its file in ../formats (D-066, D-084), the YAML of the packages its CORE_PACKAGES names,
# each byte for byte its file in ../psp and ../probes, reads the version from ../VERSION, the licence's text from
# ../LICENSE and the long description from ../README.md (D-106).
# The final stage has no copy of the packages: the server finds the wheel's with FYLGJA_PACKAGES unset.
COPY core/pyproject.toml core/setup.py /src/core/
COPY core/src /src/core/src
COPY formats /src/formats
COPY psp /src/psp
COPY probes /src/probes
COPY VERSION LICENSE README.md readme_links.py /src/
# The commit the image is built at, which the wheel's build writes into the package (core/setup.py): an argument, since
# the context holds no .git. `make image` gives it; with none the build says unknown. In this stage alone, so the final
# image's environment never holds it.
ARG FYLGJA_BUILD_COMMIT
# The wheel built, then installed with its server extra, the server's libraries at their pins
# (D-084): resolved as an integrator's install is, not from the lock. The interpreter is the
# image's, never a uv-managed one. Bytecode is compiled at install: uv compiles none by default,
# and the venv is read-only to the user the server runs as, so every start would compile the
# server in memory. The glob is expanded alone: a bare /wheels/*.whl[server] is a glob with a
# character class and matches nothing.
RUN uv venv --no-python-downloads --python /usr/local/bin/python3 /opt/fylgja/venv \
 && uv build --no-cache --no-python-downloads --python /usr/local/bin/python3 --wheel --out-dir /wheels /src/core \
 && uv pip install --no-cache --compile-bytecode --python /opt/fylgja/venv/bin/python "$(echo /wheels/*.whl)[server]"

# The same base, by the same digest.
FROM python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604

COPY --from=build /opt/fylgja/venv /opt/fylgja/venv
ENV PATH=/opt/fylgja/venv/bin:$PATH
USER 10001:10001
# Never optimised, no -O and no PYTHONOPTIMIZE: the server refuses to start so (server.optimised).
ENTRYPOINT ["fylgja-core-server"]
