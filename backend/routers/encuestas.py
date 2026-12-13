"""Endpoints para consultar boletas individuales y paginadas con etiquetas legibles."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from backend.database import (
    get_connection,
    obtener_encuesta_por_id,
    obtener_encuestas,
    obtener_log_limpieza,
    obtener_preguntas,
)
from backend.schemas import BoletaDetalleResponse, EncuestasPaginadasResponse

router = APIRouter(prefix="/api/encuestas", tags=["Boletas de Encuesta"])


def _decodificar_boleta(row: dict, preguntas: list[dict]) -> tuple[dict, dict]:
    respuestas: dict[str, int | str] = {}
    codigos: dict[str, int | str] = {}
    for q in preguntas:
        code = q["codigo"]
        nombre = q["nombre_variable"]
        raw_val = row[code]
        codigos[code] = raw_val
        if code == "p1":
            respuestas[nombre] = int(raw_val)
        else:
            mapa = {opt["codigo_opcion"]: opt["etiqueta"] for opt in q["opciones"]}
            respuestas[nombre] = mapa[str(raw_val)]
    return respuestas, codigos


@router.get(
    "",
    response_model=EncuestasPaginadasResponse,
    summary="Listar boletas decodificadas con paginación y filtros",
)
def listar_encuestas(
    limit: int = Query(default=25, ge=1, le=200, description="Cantidad de boletas por página"),
    offset: int = Query(default=0, ge=0, description="Desplazamiento para paginación"),
    edad_min: int | None = Query(default=None, ge=1),
    edad_max: int | None = Query(default=None, ge=1),
    sexo: str | None = Query(default=None, description="Filtrar por 'Femenino'/'Masculino' o 'a'/'b'"),
    filtro_pregunta: str | None = Query(default=None),
    filtro_valor: str | None = Query(default=None),
    incluir_codigos: bool = Query(default=False, description="Incluir códigos internos (p1..p15)"),
) -> dict:
    """Devuelve las boletas con los nombres reales de cada variable y opción seleccionada."""
    try:
        with get_connection() as conn:
            preguntas = obtener_preguntas(conn)
            total, rows, filtros = obtener_encuestas(
                conn,
                limit=limit,
                offset=offset,
                edad_min=edad_min,
                edad_max=edad_max,
                sexo=sexo,
                filtro_pregunta=filtro_pregunta,
                filtro_valor=filtro_valor,
            )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    boletas = []
    for row in rows:
        respuestas, codigos = _decodificar_boleta(row, preguntas)
        boletas.append(
            {
                "num_bol": row["num_bol"],
                "respuestas": respuestas,
                "codigos_originales": codigos if incluir_codigos else None,
            }
        )

    return {
        "total_filtradas": total,
        "limit": limit,
        "offset": offset,
        "filtros_aplicados": filtros,
        "boletas": boletas,
    }


@router.get(
    "/{num_bol}",
    response_model=BoletaDetalleResponse,
    summary="Ver detalle completo de una boleta por número",
)
def detalle_encuesta(num_bol: int) -> dict:
    """Devuelve respuestas decodificadas, códigos limpios y correcciones aplicadas a esa boleta."""
    with get_connection() as conn:
        row = obtener_encuesta_por_id(conn, num_bol)
        if row is None:
            raise HTTPException(
                status_code=404, detail=f"No existe la boleta número {num_bol}."
            )
        preguntas = obtener_preguntas(conn)
        logs = obtener_log_limpieza(conn, num_bol=num_bol)

    respuestas, codigos = _decodificar_boleta(row, preguntas)
    return {
        "num_bol": row["num_bol"],
        "respuestas": respuestas,
        "codigos_limpios": codigos,
        "correcciones_aplicadas": logs,
    }
