# The test image: the official Home Assistant image of the newest release the test harness is made for (2026.10.4,
# Python 3.14) and that harness. Nothing of the repo is copied in: it is mounted at /repo. tests/ha/test.sh builds it
# and runs the tests in it. By hand, Linux or WSL2, from the repo's root; --rm removes the container after the run:
#
#   docker build -t renac-ha-test:2026.10.4 tests/ha
#   docker run --rm --network host -v "$PWD":/repo renac-ha-test:2026.10.4
#
# The run is tests/ha/run.sh; its arguments are pytest's.
#
# Another release: change both versions here, and the image's tag in test.sh, compose.yaml and README.md. Each
# release of pytest-homeassistant-custom-component pins one Home Assistant release exactly (PyPI shows it under the
# release's requirements); a newer Home Assistant waits until its harness is published.
FROM ghcr.io/home-assistant/home-assistant:2026.10.4

RUN pip install --no-cache-dir pytest-homeassistant-custom-component==0.13.375

# No bytecode written into the mounted repo. The image's own rich package warns on Python 3.14 (`return` in a
# `finally`) at every start; ruff and the Python 3.12 runs check this repo's code for the same.
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore::SyntaxWarning
WORKDIR /repo
ENTRYPOINT ["sh", "tests/ha/run.sh"]
