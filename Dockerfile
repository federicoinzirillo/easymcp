# Dockerfile per produzione
FROM python:3.11-slim

# Installa uv
RUN pip install uv

# Working directory
WORKDIR /app

# Copia files di configurazione
COPY pyproject.toml ./
COPY src/ ./src/
COPY openapi_specs/ ./openapi_specs/

# Installa dipendenze (solo production)
RUN uv sync --no-dev

# Variabili d'ambiente
ENV FASTMCP_EXPERIMENTAL_ENABLE_NEW_OPENAPI_PARSER=true
ENV PYTHONUNBUFFERED=1

# Porta per streamable-http
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8000/health', timeout=2.0)" || exit 1

# Entry point
CMD ["python", "-m", "src.main_http"]
