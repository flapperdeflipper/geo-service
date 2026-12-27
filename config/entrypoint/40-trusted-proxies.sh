#!/usr/bin/env bash
# Run by /docker-entrypoint.sh before nginx starts: turns TRUSTED_PROXIES, a
# comma or space separated list of addresses and CIDRs, into realip config.
set -euo pipefail

declare -r config=/tmp/trusted-proxies.conf
declare -a proxies

IFS=', ' read -r -a proxies <<< "${TRUSTED_PROXIES:-}"

: > "${config}"

for proxy in ${proxies[@]+"${proxies[@]}"}
do
    [[ -z "${proxy}" ]] && continue

    if [[ ! "${proxy}" =~ ^[0-9a-fA-F.:]+(/[0-9]{1,3})?$ ]]
    then
        echo "ERROR - Invalid address in TRUSTED_PROXIES: ${proxy}" >&2
        exit 1
    fi

    echo "set_real_ip_from ${proxy};" >> "${config}"
done
