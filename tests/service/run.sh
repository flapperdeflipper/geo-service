#!/usr/bin/env bash
# Build the image, run it with MaxMind's test databases and run the service tests.
set -euo pipefail

cd "$( dirname "${BASH_SOURCE[0]}" )/../.."

declare -r image=geo-service:test
declare -r container=geo-service-test

declare databases
databases="$( mktemp -d )"

function cleanup() {
    docker rm --force "${container}" > /dev/null 2>&1 || true
    rm -r "${databases}"
}
trap cleanup EXIT

tests/service/fetch-databases.sh "${databases}"
docker build --tag "${image}" .

# The same restrictions as in the Helm chart. The tests connect from the Docker
# network, so trust the private ranges.
docker run --detach --name "${container}" \
    --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
    --volume "${databases}:/usr/share/GeoIP:ro" \
    --env TRUSTED_PROXIES=10.0.0.0/8,172.16.0.0/12,192.168.0.0/16 \
    --publish 127.0.0.1::8080 \
    "${image}"

SMOKETEST_URI="http://$( docker port "${container}" 8080/tcp )"
export SMOKETEST_URI

if ! curl --silent --output /dev/null --retry 20 --retry-delay 1 --retry-all-errors "${SMOKETEST_URI}/health/readiness" \
|| ! uv run --locked pytest tests/service
then
    docker logs "${container}"
    exit 1
fi
