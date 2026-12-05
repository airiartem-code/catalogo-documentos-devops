"""
API del Catálogo de Documentos (Tarea DevOps Semana 6 - IACC).

Entrega datos SIMULADOS de un catálogo de documentos administrativos.
Endpoints:
  GET /health                 -> estado del servicio (usado por healthchecks y pruebas)
  GET /api/documentos         -> listado de documentos (filtro opcional ?categoria=)
  GET /api/documentos/<id>    -> detalle de un documento
  GET /api/categorias         -> categorías disponibles y cantidad de documentos

Toda la configuración llega por variables de entorno (nunca escrita en el código).
"""
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request

# ---------------------------------------------------------------- configuración
APP_ENV = os.getenv("APP_ENV", "desarrollo")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
CATALOGO_NOMBRE = os.getenv("CATALOGO_NOMBRE", "Catálogo de Documentos")
DATA_FILE = Path(os.getenv("DATA_FILE", Path(__file__).parent / "data" / "documentos.json"))
LOG_DIR = Path(os.getenv("LOG_DIR", "/tmp"))

app = Flask(__name__)
# La clave se recibe desde el archivo .env (no versionado). Si falta, se usa un valor de desarrollo.
app.config["SECRET_KEY"] = os.getenv("API_SECRET_KEY", "solo-para-desarrollo-local")
app.json.ensure_ascii = False  # tildes y ñ legibles en el JSON

# Registro de consultas en un archivo que vive en el volumen "registros_api"
LOG_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [api] %(levelname)s %(message)s")
consultas = logging.getLogger("consultas")
_fh = logging.FileHandler(LOG_DIR / "consultas.log", encoding="utf-8")
_fh.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
consultas.addHandler(_fh)


def cargar_documentos():
    """Lee el catálogo simulado desde el archivo JSON (montado como solo lectura)."""
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- endpoints
@app.get("/health")
def health():
    try:
        total = len(cargar_documentos())
        estado, codigo = "ok", 200
    except (OSError, ValueError):
        total, estado, codigo = 0, "error", 503
    return jsonify(
        status=estado,
        servicio="api",
        catalogo=CATALOGO_NOMBRE,
        entorno=APP_ENV,
        version=APP_VERSION,
        documentos=total,
        hora=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    ), codigo


@app.get("/api/documentos")
def listar_documentos():
    documentos = cargar_documentos()
    categoria = request.args.get("categoria")
    if categoria:
        documentos = [d for d in documentos if d["categoria"].lower() == categoria.lower()]
    consultas.info("GET /api/documentos categoria=%s resultados=%d", categoria or "todas", len(documentos))
    return jsonify(catalogo=CATALOGO_NOMBRE, total=len(documentos), documentos=documentos)


@app.get("/api/documentos/<int:doc_id>")
def detalle_documento(doc_id):
    for d in cargar_documentos():
        if d["id"] == doc_id:
            return jsonify(d)
    return jsonify(error="Documento no encontrado", id=doc_id), 404


@app.get("/api/categorias")
def listar_categorias():
    conteo = {}
    for d in cargar_documentos():
        conteo[d["categoria"]] = conteo.get(d["categoria"], 0) + 1
    return jsonify(categorias=[{"nombre": k, "documentos": v} for k, v in sorted(conteo.items())])


if __name__ == "__main__":
    # Solo para pruebas locales sin Docker. En el contenedor se usa gunicorn.
    app.run(host="0.0.0.0", port=int(os.getenv("API_PORT", "5000")))
