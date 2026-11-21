# -----------------------------------------------------------------------------
# DOCKERFILE - ClearNote_Dev (Entorno de Desarrollo)
# -----------------------------------------------------------------------------
# Usamos una imagen base de Python moderna (3.14 alpha/experimental o estable)
# La variante 'slim-bookworm' ofrece un balance perfecto entre peso y estabilidad (Debian 12).
FROM python:3.14.5-slim-bookworm

# Evita que Debian abra diálogos interactivos durante la instalación de paquetes.
ENV DEBIAN_FRONTEND=noninteractive

# Instalación de paquetes esenciales del sistema:
# - build-essential: Compiladores necesarios para librerías de Python (como psycopg2 o cryptography).
# - git/openssh-client: Para control de versiones y conexión a repositorios privados.
# - ca-certificates: Para conexiones seguras HTTPS.
# - curl: Herramienta de red para auditoría, healthchecks y descarga de archivos.
# - postgresql-client: cliente psql para consultas ad-hoc y para correr run-admin.sh desde app-dev.
# - unzip: lo necesitan instaladores de herramientas (p. ej. Reflex descarga bun con él).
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
# 🧰 (OPCIONAL) Paquetes del sistema que han pedido proyectos reales.
#    Descomenta solo lo que tu proyecto necesite. Lo que se instala a mano dentro del
#    contenedor se pierde al recrearlo; lo que vive aquí, no.
# ─────────────────────────────────────────────────────────────────────────────
# Excel con macros o conversión a PDF (LibreOffice sin interfaz + puente UNO, que usa el
# python3 del sistema, no el de esta imagen):
# RUN apt-get update && apt-get install -y --no-install-recommends libreoffice-calc python3-uno \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# Geoespacial (solo si alguna dependencia no trae wheel para tu versión de Python):
# RUN apt-get update && apt-get install -y --no-install-recommends \
#         gdal-bin libgdal-dev libgeos-dev libproj-dev ghostscript \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# Metadatos de fotos y video:
# RUN apt-get update && apt-get install -y --no-install-recommends libimage-exiftool-perl \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# Binario externo FIJADO y VERIFICADO (patrón; ejemplo con rclone):
#   - versión = la release de seguridad vigente (búscala), no la que recuerdes;
#   - el ARG se llama PIN_<HERRAMIENTA>_VERSION: rclone lee las variables RCLONE_* como
#     opciones y un ARG RCLONE_VERSION rompe el build.
# ARG PIN_RCLONE_VERSION=vX.Y.Z
# RUN apt-get update && apt-get install -y --no-install-recommends curl unzip \
#     && curl -fsSLO "https://downloads.rclone.org/${PIN_RCLONE_VERSION}/rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" \
#     && curl -fsSL "https://downloads.rclone.org/${PIN_RCLONE_VERSION}/SHA256SUMS" \
#         | grep "rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" | sha256sum -c - \
#     && unzip -q "rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" \
#     && install -m 0755 "rclone-${PIN_RCLONE_VERSION}-linux-amd64/rclone" /usr/local/bin/ \
#     && rm -rf rclone-* && apt-get clean && rm -rf /var/lib/apt/lists/*

# Instalación de 'uv': el gestor de paquetes de alto rendimiento (Escrito en Rust).
# Copiamos los binarios directamente desde la imagen oficial de Astral Sh.
COPY --from=ghcr.io/astral-sh/uv:0.11.13 /uv /uvx /bin/

# -----------------------------------------------------------------------------
# CONFIGURACIÓN DINÁMICA DEL WORKDIR
# -----------------------------------------------------------------------------
# Recibimos el nombre del proyecto desde docker-compose (viene del .env).
# Esto crea la carpeta física dentro del contenedor con el nombre correcto.
ARG APP_NAME=project_default
ENV PROJECT_NAME=${APP_NAME}

# Establecemos el directorio de trabajo dinámicamente.
# Ejemplo: si APP_NAME=ClearNote_Dev, el WORKDIR será /workspaces/ClearNote_Dev
WORKDIR /workspaces/${PROJECT_NAME}

# Comando por defecto para mantener el contenedor encendido mientras trabajas.
# Impide que el contenedor se apague inmediatamente después de iniciarse.
CMD ["sleep", "infinity"]