"""Pruebas unitarias de la API (se ejecutan con pytest en GitHub Actions)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import app  # noqa: E402


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    return app.test_client()


def test_health_responde_ok(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["status"] == "ok"
    assert datos["servicio"] == "api"


def test_documentos_entrega_catalogo(cliente):
    r = cliente.get("/api/documentos")
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["total"] == len(datos["documentos"]) > 0
    campos = {"id", "codigo", "titulo", "categoria", "version", "actualizado"}
    assert campos <= set(datos["documentos"][0])


def test_documentos_filtra_por_categoria(cliente):
    r = cliente.get("/api/documentos?categoria=Formularios")
    datos = r.get_json()
    assert datos["total"] > 0
    assert all(d["categoria"] == "Formularios" for d in datos["documentos"])


def test_categorias_suman_el_total(cliente):
    total = cliente.get("/api/documentos").get_json()["total"]
    categorias = cliente.get("/api/categorias").get_json()["categorias"]
    assert sum(c["documentos"] for c in categorias) == total


def test_documento_inexistente_devuelve_404(cliente):
    assert cliente.get("/api/documentos/9999").status_code == 404
