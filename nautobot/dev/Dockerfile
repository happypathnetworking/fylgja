# The development Nautobot's image: Network to Code's at Nautobot's version and the image's Python, and one layer
# adding Golden Config at its version by uv. Each version is a build argument with no default, so a build not given
# all three fails. The build context is nautobot/dev/ alone.
ARG NAUTOBOT_VERSION
ARG NAUTOBOT_PYTHON
FROM networktocode/nautobot:${NAUTOBOT_VERSION}-py${NAUTOBOT_PYTHON}
ARG NAUTOBOT_VERSION
ARG GOLDEN_CONFIG_VERSION

# uv 0.13.13, from Astral's image: the index's digest, read 2026-12-23, the image built 2026-12-04.
COPY --from=ghcr.io/astral-sh/uv:0.13.13@sha256:b22461f453ec935bce4a4c3f81f6a0b108868936a28d19ba268187a561bb27af /uv /usr/local/bin/uv

USER root
RUN uv pip install --no-cache --python /usr/local/bin/python nautobot==${NAUTOBOT_VERSION} nautobot-golden-config==${GOLDEN_CONFIG_VERSION}
USER nautobot
