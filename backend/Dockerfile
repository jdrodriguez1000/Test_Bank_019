# Dockerfile — Backend Reservas Sala Comunitaria
# Imagen base: python:3.13-slim (coincide con .python-version — T-034)
FROM python:3.13-slim

# Evitar buffers en stdout/stderr (observabilidad)
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Copiar lockfile + manifiesto primero (capa de deps cacheada)
COPY pyproject.toml uv.lock ./

# Instalar uv y deps de producción
RUN pip install --no-cache-dir uv && \
    uv sync --frozen --no-dev

# Copiar código fuente
COPY src/ ./src/

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "src.interface.main:app", "--host", "0.0.0.0", "--port", "8000"]
