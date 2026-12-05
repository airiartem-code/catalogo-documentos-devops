# Nginx oficial sobre Alpine, con versión estable fija (no "latest")
FROM nginx:1.30-alpine

# Configuración propia: sirve la interfaz y redirige /api y /health al servicio "api"
COPY nginx/default.conf /etc/nginx/conf.d/default.conf

# Archivos estáticos de la interfaz
COPY src/ /usr/share/nginx/html/

EXPOSE 80

# Healthcheck propio del frontend (no depende de la API)
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD wget -qO- http://127.0.0.1/nginx-health || exit 1
