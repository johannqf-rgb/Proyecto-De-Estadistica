"""Endpoints de análisis estadístico: Caso 1, Caso 3, Cuantiles, Cruces y Regresión."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from backend.database import (
    get_connection,
    normalizar_codigo_pregunta,
    obtener_log_limpieza,
    obtener_meta_encuesta,
    obtener_pares_columnas,
    obtener_pregunta,
    obtener_preguntas,
    obtener_valores_columna,
)
from backend.schemas import (
    AnalisisCaso1Response,
    AnalisisCaso3Response,
    CruceResponse,
    CuantilDetalleResponse,
    RegresionRequest,
    RegresionResponse,
    ResumenEjecutivoResponse,
)
from backend.services.stats import (
    analizar_caso_1,
    analizar_caso_3,
    analizar_cruce,
    analizar_regresion_correlacion,
    calcular_cuantil_caso_3,
)

router = APIRouter(prefix="/api", tags=["Análisis Estadístico"])


@router.get(
    "/resumen",
    response_model=ResumenEjecutivoResponse,
    summary="Resumen ejecutivo general de la encuesta (n=122)",
)
def resumen_ejecutivo() -> dict:
    """Devuelve KPIs principales, distribución por caso y hallazgos clave de las 122 boletas."""
    with get_connection() as conn:
        meta = obtener_meta_encuesta(conn)
        preguntas = obtener_preguntas(conn)
        q_by_code = {q["codigo"]: q for q in preguntas}

        edades, _ = obtener_valores_columna(conn, "p1")
        caso3_edad = analizar_caso_3(q_by_code["p1"], [int(v) for v in edades])

        destacadas = ["p2", "p6", "p7", "p9", "p12", "p13", "p14", "p15"]
        hallazgos = []
        for code in destacadas:
            vals, _ = obtener_valores_columna(conn, code)
            res = analizar_caso_1(q_by_code[code], [str(v) for v in vals])
            hallazgos.append(
                {
                    "codigo": code,
                    "variable": res["nombre_variable"],
                    "moda": res["moda"]["categorias"],
                    "frecuencia_maxima": res["moda"]["frecuencia_maxima"],
                    "porcentaje": res["moda"]["porcentaje"],
                    "interpretacion": res["moda"]["interpretacion"],
                }
            )

        logs = obtener_log_limpieza(conn)

    tc = caso3_edad["medidas"]["tendencia_central"]
    disp = caso3_edad["medidas"]["dispersion"]
    return {
        "encuesta": meta,
        "total_preguntas": len(preguntas),
        "preguntas_caso_1": sum(1 for q in preguntas if q["caso"] == "caso_1"),
        "preguntas_caso_3": sum(1 for q in preguntas if q["caso"] == "caso_3"),
        "edad_resumen": {
            "n": caso3_edad["total_n"],
            "minimo": caso3_edad["pasos_construccion"]["valor_minimo"],
            "maximo": caso3_edad["pasos_construccion"]["valor_maximo"],
            "recorrido_R": caso3_edad["pasos_construccion"]["recorrido_R"],
            "intervalos_m": caso3_edad["pasos_construccion"]["numero_intervalos_m"],
            "ancho_C": caso3_edad["pasos_construccion"]["ancho_clase_C"],
            "media_aritmetica": tc["media_aritmetica"],
            "mediana": tc["mediana"],
            "moda": tc["moda"],
            "desviacion_estandar_muestral": disp["desviacion_estandar_muestral"],
        },
        "hallazgos_clave": hallazgos,
        "auditoria_limpieza": {
            "total_celdas_corregidas": len(logs),
            "estado": "Base de datos 100% limpia y validada",
        },
    }


@router.get(
    "/analisis/completo",
    summary="Análisis completo de las 15 preguntas (Caso 3 para Edad + Caso 1 para P2–P15)",
)
def analisis_completo(
    incluir_ceros: bool = Query(default=True, description="Incluir opciones con frecuencia 0 en Caso 1"),
) -> dict:
    """Devuelve en una sola respuesta los 15 análisis estadísticos listos para graficar."""
    with get_connection() as conn:
        meta = obtener_meta_encuesta(conn)
        preguntas = obtener_preguntas(conn)
        resultados = []
        for q in preguntas:
            vals, _ = obtener_valores_columna(conn, q["codigo"])
            if q["caso"] == "caso_3":
                resultados.append(analizar_caso_3(q, [int(v) for v in vals]))
            else:
                resultados.append(
                    analizar_caso_1(q, [str(v) for v in vals], incluir_ceros=incluir_ceros)
                )
    return {"encuesta": meta, "resultados": resultados}


@router.get(
    "/analisis/pregunta/{codigo}",
    response_model=AnalisisCaso3Response | AnalisisCaso1Response,
    summary="Analizar cualquier pregunta (enruta automáticamente a Caso 3 o Caso 1)",
)
def analizar_pregunta(
    codigo: str,
    edad_min: int | None = Query(default=None, ge=1, description="Edad mínima (filtro opcional)"),
    edad_max: int | None = Query(default=None, ge=1, description="Edad máxima (filtro opcional)"),
    sexo: str | None = Query(default=None, description="Filtrar por sexo: 'Femenino'/'Masculino' o 'a'/'b'"),
    filtro_pregunta: str | None = Query(default=None, description="Pregunta para filtrar (ej. 'p6', 'P-9')"),
    filtro_valor: str | None = Query(default=None, description="Etiqueta o código de respuesta (ej. 'Sí', 'a')"),
    incluir_ceros: bool = Query(default=True, description="Solo Caso 1: incluir categorías con 0 respuestas"),
    intervalos: int | None = Query(default=None, ge=1, le=20, description="Solo Caso 3: sobreescribir m intervalos"),
) -> dict:
    """Enruta automáticamente `p1` (Edad) al Caso 3 y `p2`..`p15` al Caso 1, con filtros interactivos."""
    try:
        with get_connection() as conn:
            pregunta = obtener_pregunta(conn, codigo)
            valores, filtros = obtener_valores_columna(
                conn,
                pregunta["codigo"],
                edad_min=edad_min,
                edad_max=edad_max,
                sexo=sexo,
                filtro_pregunta=filtro_pregunta,
                filtro_valor=filtro_valor,
            )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        if pregunta["caso"] == "caso_3":
            return analizar_caso_3(
                pregunta,
                [int(v) for v in valores],
                intervalos=intervalos,
                filtros_aplicados=filtros,
            )
        return analizar_caso_1(
            pregunta,
            [str(v) for v in valores],
            incluir_ceros=incluir_ceros,
            filtros_aplicados=filtros,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get(
    "/analisis/caso1/{codigo}",
    response_model=AnalisisCaso1Response,
    summary="Análisis estricto de Caso 1 (variables cualitativas P2–P15)",
)
def analizar_endpoint_caso_1(
    codigo: str,
    edad_min: int | None = Query(default=None, ge=1),
    edad_max: int | None = Query(default=None, ge=1),
    sexo: str | None = Query(default=None),
    filtro_pregunta: str | None = Query(default=None),
    filtro_valor: str | None = Query(default=None),
    incluir_ceros: bool = Query(default=True),
) -> dict:
    """Calcula tabla de frecuencias, Moda e interpretación y datos para barras/circular."""
    try:
        with get_connection() as conn:
            pregunta = obtener_pregunta(conn, codigo)
            if pregunta["caso"] != "caso_1":
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"La variable '{pregunta['nombre_variable']}' ({pregunta['codigo']}) "
                        "corresponde al Caso 3 (cuantitativa agrupada), no al Caso 1. "
                        "Usa /api/analisis/caso3/p1."
                    ),
                )
            valores, filtros = obtener_valores_columna(
                conn,
                pregunta["codigo"],
                edad_min=edad_min,
                edad_max=edad_max,
                sexo=sexo,
                filtro_pregunta=filtro_pregunta,
                filtro_valor=filtro_valor,
            )
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        return analizar_caso_1(
            pregunta,
            [str(v) for v in valores],
            incluir_ceros=incluir_ceros,
            filtros_aplicados=filtros,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get(
    "/analisis/caso3/{codigo}",
    response_model=AnalisisCaso3Response,
    summary="Análisis estricto de Caso 3 (Edad - P1 en intervalos)",
)
def analizar_endpoint_caso_3(
    codigo: str = "p1",
    edad_min: int | None = Query(default=None, ge=1),
    edad_max: int | None = Query(default=None, ge=1),
    sexo: str | None = Query(default=None),
    filtro_pregunta: str | None = Query(default=None),
    filtro_valor: str | None = Query(default=None),
    intervalos: int | None = Query(default=None, ge=1, le=20),
) -> dict:
    """Calcula R, m, C, tabla agrupada, todas las medias, cuantiles, dispersión, histograma, ojivas y punto de equilibrio."""
    try:
        with get_connection() as conn:
            pregunta = obtener_pregunta(conn, codigo)
            if pregunta["caso"] != "caso_3":
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"La variable '{pregunta['nombre_variable']}' ({pregunta['codigo']}) "
                        "es cualitativa (Caso 1) y NO puede procesarse como Caso 3. "
                        f"Usa /api/analisis/caso1/{pregunta['codigo']}."
                    ),
                )
            valores, filtros = obtener_valores_columna(
                conn,
                pregunta["codigo"],
                edad_min=edad_min,
                edad_max=edad_max,
                sexo=sexo,
                filtro_pregunta=filtro_pregunta,
                filtro_valor=filtro_valor,
            )
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        return analizar_caso_3(
            pregunta,
            [int(v) for v in valores],
            intervalos=intervalos,
            filtros_aplicados=filtros,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get(
    "/analisis/caso3/p1/cuantil",
    response_model=CuantilDetalleResponse,
    summary="Calculadora interactiva de Cuartiles, Deciles y Percentiles (Edad)",
)
def cuantil_caso_3(
    tipo: Literal["cuartil", "decil", "percentil"] = Query(..., description="Tipo de cuantil"),
    k: int = Query(..., ge=1, le=99, description="Número de cuantil (Q:1-3, D:1-9, P:1-99)"),
    edad_min: int | None = Query(default=None, ge=1),
    edad_max: int | None = Query(default=None, ge=1),
    sexo: str | None = Query(default=None),
    intervalos: int | None = Query(default=None, ge=1, le=20),
) -> dict:
    """Devuelve el valor interpolado y cada parámetro de la fórmula (Li, Ni-1, ni, C)."""
    try:
        with get_connection() as conn:
            pregunta = obtener_pregunta(conn, "p1")
            valores, _ = obtener_valores_columna(
                conn, "p1", edad_min=edad_min, edad_max=edad_max, sexo=sexo
            )
        return calcular_cuantil_caso_3(
            pregunta, [int(v) for v in valores], tipo=tipo, k=k, intervalos=intervalos
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get(
    "/analisis/cruce",
    response_model=CruceResponse,
    summary="Tabla de contingencia (cruce de 2 variables) + Chi-cuadrado",
)
def cruce_variables(
    fila: str = Query(..., description="Variable en filas (ej. 'p2' Sexo o 'p1' Edad)"),
    columna: str = Query(..., description="Variable en columnas (ej. 'p9' Nivel de conocimiento)"),
    edad_min: int | None = Query(default=None, ge=1),
    edad_max: int | None = Query(default=None, ge=1),
    sexo: str | None = Query(default=None),
) -> dict:
    """Cruza dos preguntas mostrando frecuencias observadas, esperadas, porcentajes, Chi² y V de Cramér."""
    try:
        col_a = normalizar_codigo_pregunta(fila)
        col_b = normalizar_codigo_pregunta(columna)
        if col_a == col_b:
            raise ValueError("Las variables 'fila' y 'columna' deben ser distintas.")
        with get_connection() as conn:
            q_fila = obtener_pregunta(conn, col_a)
            q_col = obtener_pregunta(conn, col_b)
            pares, _ = obtener_pares_columnas(
                conn, col_a, col_b, edad_min=edad_min, edad_max=edad_max, sexo=sexo
            )
        return analizar_cruce(q_fila, q_col, pares)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post(
    "/analisis/regresion-correlacion",
    response_model=RegresionResponse,
    summary="Regresión lineal simple (Y = a + bX) y correlación de Pearson (r)",
)
def calcular_regresion(payload: RegresionRequest) -> dict:
    """Módulo bivariado cuantitativo para pares (X, Y), con sumatorias, recta, r, R² y predicción."""
    try:
        return analizar_regresion_correlacion(
            valores_x=payload.valores_x,
            valores_y=payload.valores_y,
            nombre_x=payload.nombre_x,
            nombre_y=payload.nombre_y,
            predecir_x=payload.predecir_x,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get(
    "/analisis/regresion-correlacion/ejemplo",
    response_model=RegresionResponse,
    summary="Ejemplo demostrativo de Regresión y Correlación con Edad vs. puntaje de conocimiento",
)
def ejemplo_regresion() -> dict:
    """
    Construye un ejemplo ilustrativo tomando Edad (P-1) y un puntaje derivado de conocimiento
    digital (acceso + frecuencia + uso teclado/mouse + archivos + conocimiento almacenamiento + programas)
    sobre las 122 boletas reales para probar la recta de regresión y correlación.
    """
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT p1, p6, p7, p10, p11, p12, p13 FROM encuestas ORDER BY num_bol"
        ).fetchall()

    freq_pts = {"a": 4, "b": 3, "c": 2, "d": 1, "e": 0}
    prog_pts = {"a": 1, "b": 1, "c": 1, "d": 3, "e": 0}

    edades: list[float] = []
    puntajes: list[float] = []
    for r in rows:
        edades.append(float(r["p1"]))
        score = (
            (1 if r["p6"] == "a" else 0)
            + freq_pts[r["p7"]]
            + (1 if r["p10"] == "a" else 0)
            + (1 if r["p11"] == "a" else 0)
            + (1 if r["p12"] == "a" else 0)
            + prog_pts[r["p13"]]
        )
        puntajes.append(float(score))

    return analizar_regresion_correlacion(
        valores_x=edades,
        valores_y=puntajes,
        nombre_x="Edad (años)",
        nombre_y="Índice de dominio computacional (0–11 pts)",
        predecir_x=25.0,
    )
