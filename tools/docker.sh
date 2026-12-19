#!/bin/bash
# Runs a command inside the StarGotchi toolchain image (built on first use).
# The repo is mounted at /StarGotchi, so outputs land in the working tree.
#
#   bash tools/docker.sh tools/emu/tests/run.sh
#   bash tools/docker.sh bash tools/build_web.sh
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="${STARGOTCHI_IMAGE:-stargotchi-build}"
if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  docker build -t "$IMAGE" "$ROOT/tools/docker"
fi
# the daemon may be remote (agentbox), so copy rather than bind-mount when asked
if [ -n "$STARGOTCHI_COPY" ]; then
  CID=$(docker create -w /StarGotchi "$IMAGE" bash -lc "$*")
  docker cp "$ROOT/." "$CID:/StarGotchi"
  set +e; docker start -a "$CID"; rc=$?; set -e
  docker cp "$CID:/StarGotchi/." "$ROOT/" 2>/dev/null || true
  docker rm "$CID" >/dev/null
  exit $rc
fi
# arduino-cli wants the sketch folder named like the sketch: mount as /StarGotchi
exec docker run --rm -v "$ROOT:/StarGotchi" -w /StarGotchi "$IMAGE" bash -lc "$*"
