"""Aplicación principal FastAPI para el Proyecto de Estadística."""

from __future__ import annotations

import importlib.machinery
import sys
import types
from pathlib import Path

_CURRENT_DIR = Path(__file__).resolve().parent
if "backend" not in sys.modules:
    try:
        import backend  # noqa: F401
    except ModuleNotFoundError:
        _pkg = types.ModuleType("backend")
        _pkg.__path__ = [str(_CURRENT_DIR)]
        _pkg.__package__ = "backend"
        _pkg.__spec__ = importlib.machinery.ModuleSpec(
            name="backend",
            loader=None,
            is_package=True,
        )
        _pkg.__spec__.submodule_search_locations = [str(_CURRENT_DIR)]
        sys.modules["backend"] = _pkg

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import get_connection, get_db_path, obtener_meta_encuesta
from backend.routers import analisis, auditoria, encuestas, preguntas

DESCRIPTION = """
Backend interactivo para el estudio estadístico **"Conocimiento de la Población sobre las Computadoras"**
(U.M.S.A. — FCPN — Carrera de Informática, La Paz - Bolivia).

### Reglas metodológicas implementadas
- **Sin códigos crudos en los resultados:** todas las tablas y gráficos muestran los nombres reales de las variables y categorías.
- **Caso 1 (`P-2` a `P-15`, variables cualitativas):** tabla de frecuencias ($n_i$, $f_i$, $f_i\\%$), **Moda ($M_o$)** con interpretación redactada, y datos para diagrama de **barras** y **circular**.
- **Caso 3 (`P-1`, Edad en intervalos):** cálculo automático de Recorrido ($R$), intervalos por Sturges ($m$) y ancho ($C$); tabla agrupada completa; **todas las medidas de tendencia central** (media aritmética, mediana, moda, geométrica, armónica, cuadrática), **posición** ($Q$, $D$, $P$) y **dispersión** ($V(X)$, $S$, $DM$, $CV$); datos para **histograma**, **ojiva menor que**, **ojiva mayor que** y **punto de equilibrio** (prohibiendo explícitamente el gráfico circular).
- **Módulos interactivos adicionales:** calculadora de cuantiles, cruces entre dos variables (tablas de contingencia + $\\chi^2$), regresión/correlación lineal y auditoría de limpieza de datos.
"""

app = FastAPI(
    title="API Estadística — Conocimiento sobre las Computadoras",
    description=DESCRIPTION,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(preguntas.router)
app.include_router(analisis.router)
app.include_router(encuestas.router)
app.include_router(auditoria.router)


@app.get("/", tags=["Sistema"], summary="Directorio de endpoints de la API")
def root() -> dict:
    """Devuelve información del proyecto y enlaces rápidos a los endpoints principales."""
    with get_connection() as conn:
        meta = obtener_meta_encuesta(conn)
    return {
        "proyecto": meta["titulo"],
        "institucion": meta["institucion"],
        "total_boletas": meta["total_boletas"],
        "documentacion_interactiva": {
            "swagger_ui": "/docs",
            "redoc": "/redoc",
            "openapi_json": "/openapi.json",
        },
        "endpoints_principales": {
            "salud": "/api/salud",
            "resumen_ejecutivo": "/api/resumen",
            "preguntas": "/api/preguntas",
            "analisis_completo": "/api/analisis/completo",
            "caso_3_edad": "/api/analisis/caso3/p1",
            "cuantil_edad": "/api/analisis/caso3/p1/cuantil?tipo=cuartil&k=1",
            "caso_1_ejemplo_sexo": "/api/analisis/caso1/p2",
            "cruce_ejemplo": "/api/analisis/cruce?fila=p2&columna=p9",
            "regresion_ejemplo": "/api/analisis/regresion-correlacion/ejemplo",
            "boletas": "/api/encuestas",
            "auditoria_limpieza": "/api/auditoria/limpieza",
        },
    }


@app.get("/api/salud", tags=["Sistema"], summary="Verificar estado de la API y SQLite")
def health_check() -> dict:
    """Verifica conexión a SQLite y conteo de boletas cargadas."""
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM encuestas").fetchone()[0]
    return {
        "estado": "ok",
        "base_datos": str(get_db_path()),
        "total_boletas": int(total),
    }
