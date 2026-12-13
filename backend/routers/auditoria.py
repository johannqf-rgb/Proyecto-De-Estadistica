"""Endpoints de auditoría y trazabilidad de limpieza de datos."""

from __future__ import annotations

from collections import Counter

from fastapi import APIRouter

from backend.database import get_connection, obtener_log_limpieza
from backend.schemas import AuditoriaLimpiezaResponse

router = APIRouter(prefix="/api/auditoria", tags=["Auditoría de Datos"])


@router.get(
    "/limpieza",
    response_model=AuditoriaLimpiezaResponse,
    summary="Ver historial completo de limpieza de datos desde el Excel original",
)
def historial_limpieza() -> dict:
    """Muestra las 39 correcciones realizadas (barras '/' eliminadas y código fuera de dominio)."""
    with get_connection() as conn:
        registros = obtener_log_limpieza(conn)

    por_motivo = dict(Counter(r["motivo"] for r in registros))
    por_columna = dict(Counter(r["columna"] for r in registros))

    return {
        "total_correcciones": len(registros),
        "resumen_por_motivo": por_motivo,
        "resumen_por_columna": por_columna,
        "registros": registros,
    }
