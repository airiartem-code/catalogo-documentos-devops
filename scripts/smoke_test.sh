#!/usr/bin/env sh
# Pruebas de humo de la solución levantada con Docker Compose.
# Verifican el flujo completo: navegador -> frontend (8080) -> api (red interna).
# Uso: sh scripts/smoke_test.sh   (con los servicios en ejecución)
set -eu
BASE="${BASE_URL:-http://localhost:8080}"

echo "1) Interfaz web en $BASE/"
curl -fsS "$BASE/" | grep -q "Catálogo de Documentos"
echo "   OK"

echo "2) Endpoint /health (respondido por la API a través de Nginx)"
curl -fsS "$BASE/health" | tee /tmp/health.json; echo
grep -q '"status":"ok"' /tmp/health.json
echo "   OK"

echo "3) Endpoint contextual /api/documentos"
curl -fsS "$BASE/api/documentos" > /tmp/documentos.json
grep -q '"documentos":\[' /tmp/documentos.json
grep -q '"total":12' /tmp/documentos.json
echo "   OK: catálogo con 12 documentos"

echo "4) Filtro por categoría"
curl -fsS "$BASE/api/documentos?categoria=Formularios" | grep -q '"total":3'
echo "   OK"

echo "5) La API no está expuesta directamente en el anfitrión (puerto 5000)"
if curl -fsS --max-time 3 http://localhost:5000/health >/dev/null 2>&1; then
  echo "   ERROR: la API responde en localhost:5000 y no debería"; exit 1
fi
echo "   OK"

echo "Todas las pruebas de humo pasaron."
