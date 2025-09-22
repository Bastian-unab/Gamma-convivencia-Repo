# Etapa 1: construir ruedas Python
FROM python:3.11-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /wheels
COPY requirements.txt /wheels/
RUN pip install --upgrade pip setuptools wheel && \
    pip wheel --wheel-dir=/wheels -r requirements.txt


# Etapa 2: runtime con Python 3.11 + MariaDB
FROM python:3.11-slim AS runtime

ENV PIP_NO_CACHE_DIR=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
      default-mysql-server default-mysql-client ca-certificates curl tini gosu \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 10001 -s /usr/sbin/nologin app

RUN mkdir -p /var/run/mysqld /var/lib/mysql /app && \
    chown -R mysql:mysql /var/run/mysqld /var/lib/mysql && \
    chown -R app:app /app

WORKDIR /app

COPY --from=builder /wheels /wheels
RUN pip install --no-index --find-links=/wheels -r /wheels/requirements.txt

COPY my.cnf /etc/mysql/mariadb.conf.d/my.cnf

# --- Copia del proyecto ---
COPY . /app/

# --- Normaliza entrypoint.sh: quita BOM y pasa CRLF/CR -> LF ---
# (Usamos Python que ya viene en la imagen)
RUN python3 - <<'PY'
from pathlib import Path
p = Path('/app/entrypoint.sh')
b = p.read_bytes()
# quita BOM UTF-8 si existe
if b.startswith(b'\xef\xbb\xbf'):
    b = b[3:]
# normaliza fin de línea
b = b.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
p.write_bytes(b)
PY \
 && chmod 755 /app/entrypoint.sh

EXPOSE 8000

# Ejecuta vía /bin/sh para evitar cualquier problema de shebang/encoding
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["/bin/sh", "/app/entrypoint.sh"]
