# Imagen oficial, versión específica y liviana (buena práctica DevSecOps: no usar "latest")
FROM python:3.13-slim

# Evita archivos .pyc y muestra los logs al instante
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero las dependencias: así Docker reutiliza la caché si solo cambia el código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código y datos simulados
COPY app.py .
COPY data/ ./data/

# Usuario sin privilegios de administrador (permisos mínimos)
RUN useradd --uid 10001 --no-create-home appuser \
    && mkdir -p /app/registros && chown appuser /app/registros
USER appuser

# Puerto INTERNO: solo lo ven los contenedores de la red de Compose
EXPOSE 5000

# Comprueba que la API responda en /health (sin instalar curl: usa Python)
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health').status==200 else 1)"

# Servidor de producción (gunicorn) en lugar del servidor de desarrollo de Flask
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
