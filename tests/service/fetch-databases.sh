#!/usr/bin/env bash
# Download MaxMind's test databases (Apache-2.0 or MIT) for the service tests.
# They hold made-up data for a few networks and need no MaxMind account.
set -euo pipefail

declare -r commit=45a91564fdae1158c50be0570e85338c52a7a9e2
declare -r destination="${1:?Usage: ${0} DIRECTORY}"

mkdir -p "${destination}"

for edition in ASN City Country
do
    curl -fsSL --retry 3 \
        -o "${destination}/GeoLite2-${edition}.mmdb" \
        "https://raw.githubusercontent.com/maxmind/MaxMind-DB/${commit}/test-data/GeoLite2-${edition}-Test.mmdb"
done

# Readable for the nginx user in the container
chmod 755 "${destination}"
chmod 644 "${destination}"/*.mmdb
