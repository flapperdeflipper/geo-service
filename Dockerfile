# syntax=docker/dockerfile:1

# When bumping nginx, update NGINX_VERSION, the image digest and NGINX_SHA256
# (of https://nginx.org/download/nginx-<version>.tar.gz) together: the geoip2
# module only loads in the exact nginx version it was built for.
ARG NGINX_VERSION=1.30.9
FROM public.ecr.aws/nginx/nginx-unprivileged:${NGINX_VERSION}-trixie@sha256:30ef89643e72de9120263e06ffa7452ba50892e8c34212da8574ea39b1a3fc4b AS base


## Build the geoip2 module
FROM base AS build
# hadolint ignore=DL3002
USER root
SHELL ["/bin/bash", "-euo", "pipefail", "-c"]

ARG NGINX_VERSION
ARG NGINX_SHA256=ac9d2bdee6da1f98e12eedf25775048dab2ca2253a4979f54f0402eaaf414039
# ngx_http_geoip2_module 3.4
ARG GEOIP2_MODULE_COMMIT=cbaa35461c62a99d2577e6bae3273492502d8769
ARG GEOIP2_MODULE_SHA256=52b76bfe81c75a4decfbf526e030a5bb4887b5c209343162fa452526572018b7
ARG GEOIPUPDATE_VERSION=8.0.0
ARG GEOIPUPDATE_SHA256_AMD64=941eb4dd8c1eafb6ee1d56ccd5f4c62ffbdaca5f65a9f9cadc4008c8d805f2a2
ARG GEOIPUPDATE_SHA256_ARM64=76cedc3bad8b5f02a3ea42ac84c57d318a758377a07806f7a13189a382f16308
ARG TARGETARCH

RUN apt-get update \
 && apt-get install --yes --no-install-recommends \
        ca-certificates \
        curl \
        gcc \
        libc6-dev \
        libmaxminddb-dev \
        libpcre2-dev \
        make \
        zlib1g-dev \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /src
RUN curl -fsSL -o nginx.tar.gz "https://nginx.org/download/nginx-${NGINX_VERSION}.tar.gz" \
 && curl -fsSL -o geoip2.tar.gz "https://github.com/leev/ngx_http_geoip2_module/archive/${GEOIP2_MODULE_COMMIT}.tar.gz" \
 && echo "${NGINX_SHA256}  nginx.tar.gz" | sha256sum --check \
 && echo "${GEOIP2_MODULE_SHA256}  geoip2.tar.gz" | sha256sum --check \
 && mkdir nginx geoip2 \
 && tar -xzf nginx.tar.gz -C nginx --strip-components=1 \
 && tar -xzf geoip2.tar.gz -C geoip2 --strip-components=1

WORKDIR /src/nginx
RUN ./configure --with-compat --add-dynamic-module=../geoip2 \
 && make modules

WORKDIR /src/geoipupdate
RUN case "${TARGETARCH}" in \
        amd64) checksum="${GEOIPUPDATE_SHA256_AMD64}" ;; \
        arm64) checksum="${GEOIPUPDATE_SHA256_ARM64}" ;; \
        *)     echo "Unsupported architecture: ${TARGETARCH}" >&2; exit 1 ;; \
    esac \
 && curl -fsSL -o ../geoipupdate.tar.gz "https://github.com/maxmind/geoipupdate/releases/download/v${GEOIPUPDATE_VERSION}/geoipupdate_${GEOIPUPDATE_VERSION}_linux_${TARGETARCH}.tar.gz" \
 && echo "${checksum}  ../geoipupdate.tar.gz" | sha256sum --check \
 && tar -xzf ../geoipupdate.tar.gz --strip-components=1


## The service: nginx, and georun to download the databases
FROM base
USER root

RUN apt-get update \
 && apt-get install --yes --no-install-recommends ca-certificates libmaxminddb0 \
 && rm -rf /var/lib/apt/lists/* \
 && install -d -m 0755 /etc/nginx/njs \
 && install -d -m 0755 -o 101 -g 101 /usr/share/GeoIP

COPY --from=build /src/nginx/objs/ngx_http_geoip2_module.so /usr/lib/nginx/modules/
COPY --from=build /src/geoipupdate/geoipupdate /usr/local/bin/
# Explicit modes: a strict umask on the build host would make these unreadable
COPY --chmod=0755 bin/georun /usr/local/bin/
COPY --chmod=0755 config/entrypoint/40-trusted-proxies.sh /docker-entrypoint.d/
COPY --chmod=0644 config/njs/geo.js /etc/nginx/njs/
COPY --chmod=0644 config/nginx.conf /etc/nginx/nginx.conf

# The databases are not in the image, the GeoLite license doesn't allow shipping
# outdated copies. Mount them here, or download them with georun.
VOLUME /usr/share/GeoIP

# Numeric, so Kubernetes can check runAsNonRoot
USER 101:101
EXPOSE 8080
