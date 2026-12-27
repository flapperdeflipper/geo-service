# geo-service

Looks up the city, country or network of an IP address over HTTP. It is nginx with the
[geoip2 module](https://github.com/leev/ngx_http_geoip2_module), a bit of
[njs](https://nginx.org/en/docs/njs/) to render the JSON, and the free
[GeoLite](https://dev.maxmind.com/geoip/geolite2-free-geolocation-data/) databases of MaxMind.

```console
$ curl 'http://127.0.0.1:8080/api/v1/lookup/asn?address=1.1.1.1'
{
  "success": true,
  "ip_address": "1.1.1.1",
  "autonomous_system_organization": "CLOUDFLARENET",
  "autonomous_system_number": 13335
}
```

This repository contains:

- a container image with nginx and a script that downloads and updates the databases
- a Helm chart, with support for Ingress, the Gateway API and the External Secrets Operator
- a Python client

There is no authentication or TLS in the service itself. Put it behind something that does that,
or keep it internal.

## Before you start

You need a free MaxMind account and a license key:
[sign up here](https://www.maxmind.com/en/geolite2/signup). The databases are not in the image,
because the GeoLite license requires you to remove outdated copies.

MaxMind allows 30 database downloads per account per day. Every new pod or empty volume downloads
three. Databases that did not change are not downloaded again.

## Run with Docker

Put the credentials in a file called `maxmind.env`:

```ini
MAXMIND_ACCOUNT_ID=
MAXMIND_LICENSE_KEY=
```

Download the databases to a volume, then start the service:

```bash
docker run --rm --env-file maxmind.env --volume geoip:/usr/share/GeoIP \
    ghcr.io/flapperdeflipper/geo-service:0.1.0 georun --onetime

docker run --detach --name geo-service --publish 127.0.0.1:8080:8080 \
    --volume geoip:/usr/share/GeoIP:ro \
    ghcr.io/flapperdeflipper/geo-service:0.1.0
```

Run the first command from a daily cron job to stay up to date, or keep a second container running
with `georun` without `--onetime`. nginx picks up new databases within 5 minutes, without a restart.

| Variable | Used by | Description |
| --- | --- | --- |
| `TRUSTED_PROXIES` | nginx | Addresses and CIDRs that may set `X-Forwarded-For`, separated by commas. Empty by default. |
| `MAXMIND_ACCOUNT_ID` | `georun` | Account ID, required |
| `MAXMIND_LICENSE_KEY` | `georun` | License key, required |

## Run with Helm

Create a Secret with the credentials, and install the chart:

```bash
kubectl create secret generic maxmind --from-env-file=maxmind.env

helm install geo-service oci://ghcr.io/flapperdeflipper/charts/geo-service \
    --version 0.1.0 --set maxmind.existingSecret=maxmind
```

An init container downloads the databases before nginx starts, and an `updater` container checks for
new ones every day. All settings are described in
[values.yaml](charts/geo-service/values.yaml).

### Credentials

Use exactly one of these:

- `maxmind.existingSecret`: a Secret you manage yourself, as above
- `maxmind.externalSecret`: the chart creates an `ExternalSecret` for the
  [External Secrets Operator](https://external-secrets.io)
- `maxmind.accountId` and `maxmind.licenseKey`: the chart creates the Secret. The values are also
  stored in the Helm release.

```yaml
maxmind:
  externalSecret:
    enabled: true
    secretStoreRef:
      name: my-store
    accountIdRef:
      key: geo-service/maxmind
      property: account_id
    licenseKeyRef:
      key: geo-service/maxmind
      property: license_key
```

### Ingress or Gateway API

```yaml
ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt
  hosts: [geo.example.org]
  tls:
    - secretName: geo-service-tls
      hosts: [geo.example.org]
```

```yaml
httpRoute:
  enabled: true
  parentRefs:
    - name: my-gateway
      namespace: gateways
  hostnames: [geo.example.org]
```

The chart doesn't create the Gateway. You can enable both, for example during a migration.

### Verify the signatures

The image and the chart are signed with [cosign](https://docs.sigstore.dev/):

```bash
cosign verify ghcr.io/flapperdeflipper/geo-service:0.1.0 \
    --certificate-oidc-issuer https://token.actions.githubusercontent.com \
    --certificate-identity https://github.com/flapperdeflipper/geo-service/.github/workflows/ci.yml@refs/tags/v0.1.0
```

For the chart, use `ghcr.io/flapperdeflipper/charts/geo-service:0.1.0`.

## API

| Path | Returns |
| --- | --- |
| `/api/v1/lookup/city?address=` | City, postal code, location, subdivision, country and continent |
| `/api/v1/lookup/country?address=` | Country, registered country and continent |
| `/api/v1/lookup/asn?address=` | Number and organization of the autonomous system |
| `/health/liveness`, `/health/readiness` | `ok` |

- `address` is an IPv4 or IPv6 address, or `me` for the address of the client.
- Text that is not in the database is `"Unknown"`, a number is `null`. An address that is not in the
  database at all is not an error.
- `is_in_european_union` is `0` or `1`.
- Only the largest subdivision is returned.
- The `X-GeoIP-Build` header is the build time of the database, as a Unix timestamp.
- Anything that is not a valid address gives status 400:
  `{"error":"Invalid Input","success":false}`

### How `me` works

`me` is the address of the connection. If that is a trusted proxy and it sent `X-Forwarded-For`, it
is the last address in that header that is not a trusted proxy itself. Clients can put anything in
front of that, so the rest is ignored.

The Helm chart trusts all private ranges, so it works behind an ingress controller or gateway. The
image trusts nothing until you set `TRUSTED_PROXIES`.

## Python client

The client needs Python 3.11 or newer. It is not on PyPI, so install it from this repository:

```bash
pip install 'geo-service @ git+https://github.com/flapperdeflipper/geo-service@v0.1.0'
```

```python
from geo_service import Client

with Client("https://geo.example.org") as client:
    city = client.city("1.1.1.1")
    print(city.country.name, city.location.time_zone)

    print(client.asn("1.1.1.1").autonomous_system_organization)
```

`AsyncClient` has the same methods, for use with `async with` and `await`. Without an address, the
methods look up your own address. Errors are in `geo_service.errors`, and JSON schemas of the
responses in `geo_service.schemas`.

## Development

You need [uv](https://docs.astral.sh/uv/) and Docker. No MaxMind account: the tests use MaxMind's
public test databases.

```bash
uv sync
uv run ruff check . && uv run ruff format --check . && uv run mypy
uv run pytest                                          # the client
tests/service/run.sh                                   # builds and tests the image
uv run --only-group gixy gixy config/nginx.conf        # static analysis of the nginx config
helm lint charts/geo-service --values charts/geo-service/ci/existing-secret-values.yaml
```

### Add a field

1. Find the path of the field with `mmdblookup --file GeoLite2-City.mmdb --ip 1.1.1.1`
   (`mmdb-bin` on Debian, `libmaxminddb` in Homebrew).
2. Add a variable for it to the `geoip2` block in [nginx.conf](config/nginx.conf). A database can
   have only one such block.
3. Add it to the response in [geo.js](config/njs/geo.js).
4. Add it to `schemas.py`, `records.py` and `models.py` in [geo_service](geo_service), and test it in
   [test_service.py](tests/service/test_service.py).

### Upgrade nginx

The geoip2 module only loads in the nginx version it was built for. Change the version, image digest
and source checksum at the top of the [Dockerfile](Dockerfile) together.

### Release

The image, the chart and the git tag have the same version.

1. Set `version` and `appVersion` in [Chart.yaml](charts/geo-service/Chart.yaml), `version` in
   [pyproject.toml](pyproject.toml), and the versions in this README. Run `uv lock` and merge.
2. Tag that commit on main and push the tag: `git tag v0.1.0 && git push origin v0.1.0`

The pipeline tests everything again, pushes the image (amd64 and arm64) and the chart to GHCR, signs
both and creates the GitHub release.

## License

[Apache License 2.0](LICENSE). The Python client is derived from MaxMind's
[GeoIP2-python](https://github.com/maxmind/GeoIP2-python), see [NOTICE](NOTICE).

The databases have their own [license](https://www.maxmind.com/en/geolite2/eula), which requires
attribution when you use the data: "This product includes GeoLite Data created by MaxMind, available
from <https://www.maxmind.com>."
