# Catálogo de Documentos – Solución DevOps local

Proyecto de la **Tarea Semana 6 de DevOps (IACC)**. Una unidad administrativa guardaba sus documentos en carpetas compartidas y correos, con versiones distintas y sin forma de comprobar que el servicio funciona después de cada cambio. Esta solución publica un **catálogo único de documentos** (datos simulados) con dos servicios en contenedores, definidos como código en `compose.yaml` y validados automáticamente con **GitHub Actions**.

## Arquitectura

```
Navegador ──► frontend (Nginx:alpine)  ──►  api (Python Flask + gunicorn)
  localhost:8080   puerto 8080:80            puerto interno 5000 (no publicado)
                   red_publica + red_interna  solo red_interna
```

| Servicio | Tecnología | Responsabilidad |
|---|---|---|
| `frontend` | `nginx:1.30-alpine` | Sirve la interfaz en http://localhost:8080 y reenvía `/api/*` y `/health` al servicio `api` |
| `api` | `python:3.13-slim` + Flask | Entrega el catálogo en `/api/documentos`, las categorías en `/api/categorias` y su estado en `/health` |

- El frontend se comunica con la API usando el **nombre de servicio `api`** dentro de la red de Docker Compose, nunca `localhost`.
- La API **no se publica** en el equipo anfitrión: solo es accesible desde la red `red_interna` (marcada como `internal`).
- Los datos simulados están en `api/data/documentos.json` y se montan en **solo lectura**. El registro de consultas se guarda en el volumen `registros_api`.

## Estructura del repositorio

```
catalogo-documentos-devops/
├── .github/workflows/ci-pipeline.yml   # pipeline: validar, test, build, escaneo, deploy simulado
├── api/
│   ├── app.py                          # API Flask
│   ├── data/documentos.json            # catálogo simulado
│   ├── tests/test_api.py               # pruebas unitarias (pytest)
│   ├── requirements.txt                # dependencias de ejecución
│   ├── requirements-dev.txt            # + pytest
│   └── Dockerfile
├── frontend/
│   ├── nginx/default.conf              # sitio + proxy inverso hacia "api"
│   ├── src/ (index.html, app.js, styles.css)
│   └── Dockerfile
├── scripts/smoke_test.sh               # pruebas de humo de la solución levantada
├── compose.yaml                        # definición declarativa comentada
├── .env.example                        # variables con valores ficticios
├── .gitignore                          # excluye .env y archivos locales
└── README.md
```

## Requisitos

- Docker Desktop con Docker Compose (v2.17 o superior)
- Git y una cuenta de GitHub
- Visual Studio Code u otro editor
- Navegador web

Compruebe la instalación:

```bash
docker --version
docker compose version
git --version
```

## Instalación y configuración

```bash
git clone https://github.com/<usuario>/catalogo-documentos-devops.git
cd catalogo-documentos-devops
cp .env.example .env        # en Windows (PowerShell): Copy-Item .env.example .env
```

Edite `.env` y reemplace `API_SECRET_KEY` por un valor propio. Variables disponibles:

| Variable | Uso | Valor de ejemplo |
|---|---|---|
| `APP_ENV` | Entorno que informa la API | `desarrollo` |
| `APP_VERSION` | Versión que informa `/health` | `1.0.0` |
| `CATALOGO_NOMBRE` | Nombre mostrado por la API | `Catálogo de Documentos - Unidad Administrativa` |
| `FRONTEND_PORT` | Puerto del anfitrión para el frontend | `8080` |
| `API_SECRET_KEY` | Clave interna de Flask (**sensible**) | `reemplazar_por_un_valor_local` |

## Ejecución

```bash
docker compose config --quiet        # 1. valida compose.yaml (sin salida = válido)
docker compose up -d --build         # 2. construye las imágenes y levanta los servicios
docker compose ps                    # 3. ambos servicios deben quedar "(healthy)"
```

Abra http://localhost:8080. La interfaz muestra el catálogo, las categorías y el estado de la API.

## Pruebas y verificación

```bash
# Pruebas de humo de la solución en ejecución
sh scripts/smoke_test.sh

# Endpoints
curl http://localhost:8080/health
curl http://localhost:8080/api/documentos
curl "http://localhost:8080/api/documentos?categoria=Formularios"

# Pruebas unitarias de la API (opcional, requiere Python 3)
python3 -m venv .venv && . .venv/bin/activate
pip install -r api/requirements-dev.txt
pytest -v api/tests

# Logs y estado de salud
docker compose logs api
docker compose logs frontend
docker inspect --format '{{.State.Health.Status}}' catalogo-api
```

## Detener el entorno

```bash
docker compose down        # detiene y elimina contenedores y redes (conserva el volumen)
docker compose down -v     # además elimina el volumen registros_api
```

## Integración continua (GitHub Actions)

El workflow `.github/workflows/ci-pipeline.yml` se ejecuta con cada `push` y `pull_request` hacia `main`:

1. **Validar configuración**: comprueba que no se versionó `.env` y ejecuta `docker compose config`.
2. **Pruebas unitarias**: instala dependencias y ejecuta `pytest`.
3. **Build y pruebas de integración**: construye las imágenes, levanta los servicios esperando los healthchecks y ejecuta `scripts/smoke_test.sh` (`/health` y `/api/documentos`).
4. **Escaneo de imágenes** (complementario): Trivy revisa vulnerabilidades HIGH y CRITICAL; es informativo y no bloquea.
5. **Deploy simulado**: solo en `push` a `main`; muestra los comandos de despliegue sin publicar en servidores externos.

## Seguridad (DevSecOps)

- El repositorio solo incluye `.env.example` con valores ficticios. El `.env` real está en `.gitignore` y el pipeline falla si alguien lo sube.
- Imágenes oficiales con versión fija (`nginx:1.30-alpine`, `python:3.13-slim`), no `latest`.
- La API corre con un usuario sin privilegios, sistema de archivos de solo lectura, `cap_drop: ALL` y `no-new-privileges`.
- Segmentación de red: la API solo está en una red interna y no se publica su puerto.
- El token del workflow tiene permisos mínimos (`contents: read`).

## Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `Cannot connect to the Docker daemon` | Docker Desktop cerrado | Abrir Docker Desktop y esperar *Engine running* |
| `Falta API_SECRET_KEY` | No existe `.env` | `cp .env.example .env` |
| `port is already allocated` | El 8080 está ocupado | Cambiar `FRONTEND_PORT` en `.env` |
| La interfaz dice *API no disponible* / error 502 | La API no está sana o Nginx apunta a `localhost` | `docker compose ps`, `docker compose logs api` y revisar el bloque `upstream` en `frontend/nginx/default.conf` (debe decir `server api:5000;`) |
