"""Capa de acceso a datos SQLite para el proyecto estadístico."""

from __future__ import annotations

import os
import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

_BACKEND_DIR = Path(__file__).resolve().parent
_CANDIDATE_DB_PATHS = (
    _BACKEND_DIR / "data" / "estadistica.db",
    _BACKEND_DIR / "estadistica.db",
    _BACKEND_DIR.parent / "data" / "estadistica.db",
)
DEFAULT_DB_PATH = _CANDIDATE_DB_PATHS[0]

VALID_QUESTION_CODES = {f"p{i}" for i in range(1, 16)}


def get_db_path() -> Path:
    """Resolve the SQLite database path, allowing override via ESTADISTICA_DB_PATH."""
    override = os.getenv("ESTADISTICA_DB_PATH")
    if override:
        return Path(override)
    for candidate in _CANDIDATE_DB_PATHS:
        if candidate.is_file():
            return candidate
    return DEFAULT_DB_PATH


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Open a read-configured SQLite connection with row factory and foreign keys."""
    db_path = get_db_path()
    if not db_path.is_file():
        raise FileNotFoundError(
            f"No se encontró la base de datos SQLite en {db_path}. "
            "Ejecuta data/importar_datos.py primero."
        )
    if os.getenv("VERCEL") or not os.access(db_path.parent, os.W_OK):
        db_uri = f"{db_path.resolve().as_uri()}?mode=ro&immutable=1"
        conn = sqlite3.connect(db_uri, uri=True)
    else:
        conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
    finally:
        conn.close()


def normalizar_codigo_pregunta(raw_code: str) -> str:
    """Normalize flexible question identifiers ('p1', 'P-1', '1') into 'p1'..'p15'."""
    cleaned = raw_code.strip().lower().replace("_", "").replace("-", "")
    if cleaned.isdigit():
        cleaned = f"p{int(cleaned)}"
    elif re.fullmatch(r"p\d+", cleaned):
        cleaned = f"p{int(cleaned[1:])}"
    if cleaned not in VALID_QUESTION_CODES:
        raise ValueError(
            f"Código de pregunta inválido: {raw_code!r}. Use 'p1'..'p15', 'P-1'..'P-15' o '1'..'15'."
        )
    return cleaned


def obtener_meta_encuesta(conn: sqlite3.Connection) -> dict[str, Any]:
    """Return global survey metadata from encuesta_meta."""
    row = conn.execute(
        "SELECT titulo, institucion, ciudad, total_boletas FROM encuesta_meta WHERE id = 1"
    ).fetchone()
    if row is None:
        raise RuntimeError("La tabla encuesta_meta no contiene registros.")
    return dict(row)


def obtener_preguntas(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Return all 15 questions ordered by orden with their labeled options."""
    q_rows = conn.execute(
        "SELECT codigo, etiqueta_excel, orden, nombre_variable, enunciado, caso, tipo, unidad "
        "FROM preguntas ORDER BY orden"
    ).fetchall()
    opt_rows = conn.execute(
        "SELECT pregunta_codigo, codigo_opcion, etiqueta, orden, nota "
        "FROM opciones_pregunta ORDER BY pregunta_codigo, orden"
    ).fetchall()

    options_by_q: dict[str, list[dict[str, Any]]] = {}
    for opt in opt_rows:
        options_by_q.setdefault(opt["pregunta_codigo"], []).append(
            {
                "codigo_opcion": opt["codigo_opcion"],
                "etiqueta": opt["etiqueta"],
                "orden": opt["orden"],
                "nota": opt["nota"],
            }
        )

    preguntas: list[dict[str, Any]] = []
    for row in q_rows:
        item = dict(row)
        item["opciones"] = options_by_q.get(item["codigo"], [])
        preguntas.append(item)
    return preguntas


def obtener_pregunta(conn: sqlite3.Connection, raw_code: str) -> dict[str, Any]:
    """Return a single question with its options by flexible identifier."""
    codigo = normalizar_codigo_pregunta(raw_code)
    row = conn.execute(
        "SELECT codigo, etiqueta_excel, orden, nombre_variable, enunciado, caso, tipo, unidad "
        "FROM preguntas WHERE codigo = ?",
        (codigo,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Pregunta no encontrada: {codigo}")
    opt_rows = conn.execute(
        "SELECT codigo_opcion, etiqueta, orden, nota "
        "FROM opciones_pregunta WHERE pregunta_codigo = ? ORDER BY orden",
        (codigo,),
    ).fetchall()
    item = dict(row)
    item["opciones"] = [dict(o) for o in opt_rows]
    return item


def _resolver_valor_opcion(
    conn: sqlite3.Connection, pregunta_codigo: str, valor_usuario: str
) -> tuple[str, str]:
    """Resolve an option code ('a') or human label ('Femenino') to (codigo_opcion, etiqueta)."""
    opt_rows = conn.execute(
        "SELECT codigo_opcion, etiqueta FROM opciones_pregunta "
        "WHERE pregunta_codigo = ? ORDER BY orden",
        (pregunta_codigo,),
    ).fetchall()
    if not opt_rows:
        raise ValueError(
            f"La pregunta {pregunta_codigo} no tiene opciones categóricas (es cuantitativa)."
        )

    objetivo = valor_usuario.strip().lower()
    for opt in opt_rows:
        if opt["codigo_opcion"].lower() == objetivo or opt["etiqueta"].strip().lower() == objetivo:
            return opt["codigo_opcion"], opt["etiqueta"]

    valid_labels = [f"{o['etiqueta']} ({o['codigo_opcion']})" for o in opt_rows]
    raise ValueError(
        f"Valor inválido {valor_usuario!r} para {pregunta_codigo}. "
        f"Opciones válidas: {', '.join(valid_labels)}."
    )


def construir_filtros_sql(
    conn: sqlite3.Connection,
    edad_min: int | None = None,
    edad_max: int | None = None,
    sexo: str | None = None,
    filtro_pregunta: str | None = None,
    filtro_valor: str | None = None,
) -> tuple[str, list[Any], dict[str, Any]]:
    """Build parameterized WHERE SQL clause and human-readable filter metadata."""
    if edad_min is not None and edad_max is not None and edad_min > edad_max:
        raise ValueError(
            f"Rango de edad inválido: edad_min ({edad_min}) no puede ser mayor que edad_max ({edad_max})."
        )

    if (filtro_pregunta is None) ^ (filtro_valor is None):
        raise ValueError(
            "Para filtrar por una pregunta debes enviar tanto 'filtro_pregunta' como 'filtro_valor'."
        )

    clauses: list[str] = []
    params: list[Any] = []
    descripcion: dict[str, Any] = {}

    if edad_min is not None:
        clauses.append("p1 >= ?")
        params.append(edad_min)
        descripcion["edad_min"] = edad_min

    if edad_max is not None:
        clauses.append("p1 <= ?")
        params.append(edad_max)
        descripcion["edad_max"] = edad_max

    if sexo is not None:
        sexo_code, sexo_label = _resolver_valor_opcion(conn, "p2", sexo)
        clauses.append("p2 = ?")
        params.append(sexo_code)
        descripcion["sexo"] = sexo_label

    if filtro_pregunta is not None and filtro_valor is not None:
        q_code = normalizar_codigo_pregunta(filtro_pregunta)
        q_info = obtener_pregunta(conn, q_code)
        if q_code == "p1":
            if not filtro_valor.strip().isdigit():
                raise ValueError("Para filtrar por Edad (p1) ingresa un número entero.")
            edad_exacta = int(filtro_valor.strip())
            clauses.append("p1 = ?")
            params.append(edad_exacta)
            descripcion["filtro_pregunta"] = f"{q_info['nombre_variable']} = {edad_exacta} años"
        else:
            opt_code, opt_label = _resolver_valor_opcion(conn, q_code, filtro_valor)
            # q_code is strictly validated against VALID_QUESTION_CODES ('p1'..'p15').
            clauses.append(f"{q_code} = ?")
            params.append(opt_code)
            descripcion["filtro_pregunta"] = f"{q_info['nombre_variable']} = {opt_label}"

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where_sql, params, descripcion


def obtener_valores_columna(
    conn: sqlite3.Connection,
    codigo: str,
    edad_min: int | None = None,
    edad_max: int | None = None,
    sexo: str | None = None,
    filtro_pregunta: str | None = None,
    filtro_valor: str | None = None,
) -> tuple[list[Any], dict[str, Any]]:
    """Fetch filtered values for a validated question column ('p1'..'p15')."""
    q_code = normalizar_codigo_pregunta(codigo)
    where_sql, params, descripcion = construir_filtros_sql(
        conn,
        edad_min=edad_min,
        edad_max=edad_max,
        sexo=sexo,
        filtro_pregunta=filtro_pregunta,
        filtro_valor=filtro_valor,
    )
    rows = conn.execute(
        f"SELECT {q_code} FROM encuestas {where_sql} ORDER BY num_bol", params
    ).fetchall()
    return [row[0] for row in rows], descripcion


def obtener_pares_columnas(
    conn: sqlite3.Connection,
    codigo_fila: str,
    codigo_col: str,
    edad_min: int | None = None,
    edad_max: int | None = None,
    sexo: str | None = None,
) -> tuple[list[tuple[Any, Any]], dict[str, Any]]:
    """Fetch filtered pairs of values for cross-tabulation between two validated columns."""
    col_a = normalizar_codigo_pregunta(codigo_fila)
    col_b = normalizar_codigo_pregunta(codigo_col)
    where_sql, params, descripcion = construir_filtros_sql(
        conn, edad_min=edad_min, edad_max=edad_max, sexo=sexo
    )
    rows = conn.execute(
        f"SELECT {col_a}, {col_b} FROM encuestas {where_sql} ORDER BY num_bol", params
    ).fetchall()
    return [(row[0], row[1]) for row in rows], descripcion


def obtener_encuestas(
    conn: sqlite3.Connection,
    limit: int = 25,
    offset: int = 0,
    edad_min: int | None = None,
    edad_max: int | None = None,
    sexo: str | None = None,
    filtro_pregunta: str | None = None,
    filtro_valor: str | None = None,
) -> tuple[int, list[dict[str, Any]], dict[str, Any]]:
    """Fetch total count and paginated survey rows matching optional filters."""
    where_sql, params, descripcion = construir_filtros_sql(
        conn,
        edad_min=edad_min,
        edad_max=edad_max,
        sexo=sexo,
        filtro_pregunta=filtro_pregunta,
        filtro_valor=filtro_valor,
    )
    total = conn.execute(
        f"SELECT COUNT(*) FROM encuestas {where_sql}", params
    ).fetchone()[0]
    rows = conn.execute(
        f"SELECT * FROM encuestas {where_sql} ORDER BY num_bol LIMIT ? OFFSET ?",
        [*params, limit, offset],
    ).fetchall()
    return int(total), [dict(r) for r in rows], descripcion


def obtener_encuesta_por_id(conn: sqlite3.Connection, num_bol: int) -> dict[str, Any] | None:
    """Fetch a single survey row by num_bol."""
    row = conn.execute(
        "SELECT * FROM encuestas WHERE num_bol = ?", (num_bol,)
    ).fetchone()
    return dict(row) if row is not None else None


def obtener_log_limpieza(
    conn: sqlite3.Connection, num_bol: int | None = None
) -> list[dict[str, Any]]:
    """Fetch cleaning audit records, optionally filtered by num_bol."""
    if num_bol is not None:
        rows = conn.execute(
            "SELECT id, num_bol, columna, celda_excel, valor_original, valor_limpio, motivo "
            "FROM log_limpieza WHERE num_bol = ? ORDER BY id",
            (num_bol,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT id, num_bol, columna, celda_excel, valor_original, valor_limpio, motivo "
            "FROM log_limpieza ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]
