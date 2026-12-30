# -----------------------------------------------------------------------------
# DOCKERFILE - ClearNote_Dev (Development Environment)
# -----------------------------------------------------------------------------
# We use a modern Python base image (3.14 alpha/experimental or stable).
# The 'slim-bookworm' variant offers a perfect balance between size and stability (Debian 12).
FROM python:3.14.5-slim-bookworm

# Stops Debian from opening interactive dialogs while installing packages.
ENV DEBIAN_FRONTEND=noninteractive

# Installation of essential system packages:
# - build-essential: compilers needed by Python libraries (such as psycopg2 or cryptography).
# - git/openssh-client: version control and connection to private repositories.
# - ca-certificates: secure HTTPS connections.
# - curl: network tool for auditing, healthchecks and file downloads.
# - postgresql-client: psql client for ad-hoc queries and to run run-admin.sh from app-dev.
# - unzip: needed by tool installers (e.g. Reflex downloads bun with it).
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    git \
    openssh-client \
    curl \
    postgresql-client \
    unzip \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# ─────────────────────────────────────────────────────────────────────────────
# 🧰 (OPTIONAL) System packages that real projects have asked for.
#    Uncomment only what your project needs. What you install by hand inside the
#    container is lost when it is recreated; what lives here is not.
# ─────────────────────────────────────────────────────────────────────────────
# Excel with macros or conversion to PDF (headless LibreOffice + UNO bridge, which uses the
# system python3, not the one in this image):
# RUN apt-get update && apt-get install -y --no-install-recommends libreoffice-calc python3-uno \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# Geospatial (only if some dependency has no wheel for your Python version):
# RUN apt-get update && apt-get install -y --no-install-recommends \
#         gdal-bin libgdal-dev libgeos-dev libproj-dev ghostscript \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# Photo and video metadata:
# RUN apt-get update && apt-get install -y --no-install-recommends libimage-exiftool-perl \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# External binary, PINNED and VERIFIED (pattern; example with rclone):
#   - version = the current security release (look it up), not the one you remember;
#   - the ARG is named PIN_<TOOL>_VERSION: rclone reads RCLONE_* variables as
#     options and an ARG RCLONE_VERSION breaks the build.
# ARG PIN_RCLONE_VERSION=vX.Y.Z
# RUN apt-get update && apt-get install -y --no-install-recommends curl unzip \
#     && curl -fsSLO "https://downloads.rclone.org/${PIN_RCLONE_VERSION}/rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" \
#     && curl -fsSL "https://downloads.rclone.org/${PIN_RCLONE_VERSION}/SHA256SUMS" \
#         | grep "rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" | sha256sum -c - \
#     && unzip -q "rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" \
#     && install -m 0755 "rclone-${PIN_RCLONE_VERSION}-linux-amd64/rclone" /usr/local/bin/ \
#     && rm -rf rclone-* && apt-get clean && rm -rf /var/lib/apt/lists/*

# Installation of 'uv': the high-performance package manager (written in Rust).
# We copy the binaries straight from the official Astral Sh image.
COPY --from=ghcr.io/astral-sh/uv:0.11.13 /uv /uvx /bin/

# -----------------------------------------------------------------------------
# DYNAMIC WORKDIR CONFIGURATION
# -----------------------------------------------------------------------------
# We receive the project name from docker-compose (it comes from .env).
# This creates the physical folder inside the container with the right name.
ARG APP_NAME=project_default
ENV PROJECT_NAME=${APP_NAME}

# We set the working directory dynamically.
# Example: if APP_NAME=ClearNote_Dev, the WORKDIR will be /workspaces/ClearNote_Dev
WORKDIR /workspaces/${PROJECT_NAME}

# Default command to keep the container running while you work.
# It stops the container from shutting down right after it starts.
CMD ["sleep", "infinity"]