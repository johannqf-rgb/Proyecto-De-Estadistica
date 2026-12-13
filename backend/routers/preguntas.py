"""Endpoints para consultar el diccionario de preguntas y reglas metodológicas."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.database import get_connection, obtener_pregunta, obtener_preguntas
from backend.schemas import PreguntaResumenSchema

router = APIRouter(prefix="/api/preguntas", tags=["Preguntas y Metadatos"])


def _enriquecer_pregunta(q: dict) -> dict:
    if q["caso"] == "caso_3":
        graficos_ok = ["histograma", "ojiva_menor_que", "ojiva_mayor_que", "ojivas_punto_equilibrio"]
        graficos_no = ["circular"]
        medidas_ok = [
            "media_aritmetica",
            "mediana",
            "moda",
            "media_geometrica",
            "media_armonica",
            "media_cuadratica",
            "cuartiles",
            "deciles",
            "percentiles",
            "varianza",
            "desviacion_estandar",
            "desviacion_media",
            "rango",
        ]
    else:
        graficos_ok = ["barras", "circular"]
        graficos_no = ["histograma", "ojiva_menor_que", "ojiva_mayor_que"]
        medidas_ok = ["moda"]

    return {
        **q,
        "graficos_permitidos": graficos_ok,
        "graficos_prohibidos": graficos_no,
        "medidas_permitidas": medidas_ok,
    }


@router.get(
    "",
    response_model=list[PreguntaResumenSchema],
    summary="Listar las 15 preguntas del cuestionario",
)
def listar_preguntas() -> list[dict]:
    """Devuelve las 15 preguntas con su caso estadístico, etiquetas reales y opciones válidas."""
    with get_connection() as conn:
        return [_enriquecer_pregunta(q) for q in obtener_preguntas(conn)]


@router.get(
    "/{codigo}",
    response_model=PreguntaResumenSchema,
    summary="Consultar metadatos de una pregunta",
)
def detalle_pregunta(codigo: str) -> dict:
    """Acepta identificadores flexibles como `p1`, `P-1` o `1`."""
    try:
        with get_connection() as conn:
            return _enriquecer_pregunta(obtener_pregunta(conn, codigo))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
