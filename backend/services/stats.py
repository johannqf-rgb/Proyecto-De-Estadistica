"""Motor de cálculos estadísticos según las reglas metodológicas de la materia."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any


def _r(value: float, digits: int = 4) -> float:
    return round(float(value), digits)


def _construir_etiqueta_moda_caso_1(
    nombre_variable: str,
    tipo_dist: str,
    categorias_modales: list[str],
    frecuencia_max: int,
    porcentaje: float,
    total_n: int,
) -> str:
    if tipo_dist == "amodal":
        return (
            f"En la variable '{nombre_variable}', todas las categorías presentan exactamente "
            f"la misma frecuencia ({frecuencia_max} respuestas cada una de {total_n} observaciones), "
            "por lo que la distribución es amodal."
        )
    if len(categorias_modales) == 1:
        return (
            f"Generalmente, en la variable '{nombre_variable}', la categoría predominante es "
            f"'{categorias_modales[0]}' con {frecuencia_max} respuestas "
            f"({porcentaje:.2f}% de {total_n} observaciones)."
        )
    unidas = ", ".join(f"'{cat}'" for cat in categorias_modales)
    return (
        f"En la variable '{nombre_variable}', se observa una distribución {tipo_dist} "
        f"entre las categorías {unidas}, cada una con {frecuencia_max} respuestas "
        f"({porcentaje:.2f}% de {total_n} observaciones)."
    )


def analizar_caso_1(
    pregunta: dict[str, Any],
    valores: list[str],
    incluir_ceros: bool = True,
    filtros_aplicados: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Perform Caso 1 qualitative analysis using only labeled categories and Moda."""
    total_n = len(valores)
    if total_n == 0:
        raise ValueError("No hay observaciones disponibles con los filtros seleccionados.")

    conteo = Counter(valores)
    opciones = pregunta.get("opciones", [])

    tabla: list[dict[str, Any]] = []
    barras: list[dict[str, Any]] = []
    circular: list[dict[str, Any]] = []

    for opt in opciones:
        code = opt["codigo_opcion"]
        etiqueta = opt["etiqueta"]
        ni = int(conteo.get(code, 0))
        if ni == 0 and not incluir_ceros:
            continue
        fi = ni / total_n
        pct = fi * 100.0
        angulo = fi * 360.0

        tabla.append(
            {
                "categoria": etiqueta,
                "ni": ni,
                "fi": _r(fi, 4),
                "fi_porcentaje": _r(pct, 2),
            }
        )
        barras.append(
            {
                "categoria": etiqueta,
                "ni": ni,
                "fi": _r(fi, 4),
                "porcentaje": _r(pct, 2),
            }
        )
        circular.append(
            {
                "categoria": etiqueta,
                "ni": ni,
                "fi": _r(fi, 4),
                "porcentaje": _r(pct, 2),
                "angulo_grados": _r(angulo, 2),
            }
        )

    frec_activas = [row["ni"] for row in tabla if row["ni"] > 0]
    frec_max = max(frec_activas)
    categorias_modales = [row["categoria"] for row in tabla if row["ni"] == frec_max]

    if len(frec_activas) > 1 and len(set(frec_activas)) == 1:
        tipo_dist = "amodal"
        categorias_modales = []
    elif len(categorias_modales) == 1:
        tipo_dist = "unimodal"
    elif len(categorias_modales) == 2:
        tipo_dist = "bimodal"
    else:
        tipo_dist = "multimodal"

    pct_modal = (frec_max / total_n) * 100.0

    return {
        "codigo": pregunta["codigo"],
        "orden": pregunta["orden"],
        "nombre_variable": pregunta["nombre_variable"],
        "enunciado": pregunta["enunciado"],
        "caso": "caso_1",
        "tipo_variable": pregunta["tipo"],
        "total_n": total_n,
        "filtros_aplicados": filtros_aplicados or {},
        "tabla_frecuencias": tabla,
        "totales": {
            "n": total_n,
            "suma_fi": _r(sum(row["ni"] / total_n for row in tabla), 4),
            "suma_fi_porcentaje": _r(sum((row["ni"] / total_n) * 100.0 for row in tabla), 2),
        },
        "moda": {
            "tipo_distribucion": tipo_dist,
            "categorias": categorias_modales,
            "frecuencia_maxima": frec_max,
            "porcentaje": _r(pct_modal, 2),
            "interpretacion": _construir_etiqueta_moda_caso_1(
                pregunta["nombre_variable"],
                tipo_dist,
                categorias_modales,
                frec_max,
                pct_modal,
                total_n,
            ),
        },
        "nota_metodologica": (
            "Caso 1 (variable cualitativa): solo corresponde calcular la Moda (Mo) e interpretarla, "
            "acompañada de diagrama de barras y diagrama circular. No se calculan medias, varianza "
            "ni desviaciones porque las categorías no son magnitudes numéricas."
        ),
        "graficos": {
            "tipos_permitidos": ["barras", "circular"],
            "tipos_prohibidos": ["histograma", "ojiva_menor_que", "ojiva_mayor_que"],
            "diagrama_barras": barras,
            "diagrama_circular": circular,
        },
    }


def _construir_intervalos_caso_3(
    edades: list[int], intervalos_override: int | None = None
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    n = len(edades)
    xmin = min(edades)
    xmax = max(edades)
    recorrido = xmax - xmin
    sturges_exact = 1.0 + 3.322 * math.log10(n)

    if intervalos_override is not None:
        if not (1 <= intervalos_override <= 20):
            raise ValueError("El número de intervalos debe estar entre 1 y 20.")
        m = intervalos_override
        personalizado = True
    else:
        m = max(1, round(sturges_exact))
        personalizado = False

    if recorrido == 0:
        m = 1
        ancho_exacto = 0.0
        ancho_c = 1
        regla = (
            "Todos los datos filtrados tienen el mismo valor (R = 0); "
            "se agrupa en un intervalo unitario [x, x + 1]."
        )
    else:
        ancho_exacto = recorrido / m
        ancho_c = math.ceil(ancho_exacto)
        while xmin + m * ancho_c < xmax:
            ancho_c += 1
        regla = (
            "Intervalos semiabiertos [Li, Ls) para las clases 1..m-1 y cerrado [Lm, Ls] "
            "en la última clase para incluir el valor máximo."
        )

    clases: list[dict[str, Any]] = []
    for i in range(m):
        li = xmin + i * ancho_c
        ls = li + ancho_c
        is_last = i == m - 1
        ni = sum(1 for v in edades if (li <= v <= ls if is_last else li <= v < ls))
        xi = (li + ls) / 2.0
        etiqueta = f"[{li}, {ls}]" if is_last else f"[{li}, {ls})"
        clases.append(
            {
                "clase": i + 1,
                "etiqueta_intervalo": etiqueta,
                "limite_inferior": float(li),
                "limite_superior": float(ls),
                "cerrado_derecha": is_last,
                "marca_clase_xi": xi,
                "ni": ni,
            }
        )

    ni_acum_menor = 0
    ni_acum_mayor = n
    tabla: list[dict[str, Any]] = []
    for c in clases:
        ni = c["ni"]
        ni_acum_menor += ni
        fi = ni / n
        fi_menor = ni_acum_menor / n
        fi_mayor = ni_acum_mayor / n

        tabla.append(
            {
                "clase": c["clase"],
                "etiqueta_intervalo": c["etiqueta_intervalo"],
                "limite_inferior": c["limite_inferior"],
                "limite_superior": c["limite_superior"],
                "cerrado_derecha": c["cerrado_derecha"],
                "marca_clase_xi": _r(c["marca_clase_xi"], 2),
                "ni": ni,
                "Ni_menor_que": ni_acum_menor,
                "Ni_mayor_que": ni_acum_mayor,
                "fi": _r(fi, 4),
                "Fi_menor_que": _r(fi_menor, 4),
                "Fi_mayor_que": _r(fi_mayor, 4),
                "fi_porcentaje": _r(fi * 100.0, 2),
                "Fi_menor_que_porcentaje": _r(fi_menor * 100.0, 2),
                "Fi_mayor_que_porcentaje": _r(fi_mayor * 100.0, 2),
            }
        )
        ni_acum_mayor -= ni

    pasos = {
        "n": n,
        "valor_minimo": xmin,
        "valor_maximo": xmax,
        "recorrido_R": recorrido,
        "formula_sturges_exacta": _r(sturges_exact, 4),
        "numero_intervalos_m": m,
        "intervalos_personalizados": personalizado,
        "ancho_exacto": _r(ancho_exacto, 4),
        "ancho_clase_C": ancho_c,
        "regla_intervalos": regla,
    }
    return pasos, tabla


def _interpolar_cuantil_agrupado(
    tabla: list[dict[str, Any]], n: int, ancho_c: int, proporcion: float
) -> dict[str, Any]:
    """Compute a grouped quantile via standard linear interpolation over cumulative frequency."""
    objetivo = proporcion * n
    n_acum_prev = 0
    for fila in tabla:
        n_acum = fila["Ni_menor_que"]
        if n_acum >= objetivo:
            ni = fila["ni"]
            li = fila["limite_inferior"]
            if ni == 0:
                valor = li
            else:
                valor = li + ((objetivo - n_acum_prev) / ni) * ancho_c
            return {
                "clase": fila["clase"],
                "etiqueta_intervalo": fila["etiqueta_intervalo"],
                "limite_inferior": li,
                "frecuencia_acumulada_anterior": n_acum_prev,
                "frecuencia_clase_ni": ni,
                "posicion_objetivo": objetivo,
                "valor": valor,
            }
        n_acum_prev = n_acum

    ultima = tabla[-1]
    return {
        "clase": ultima["clase"],
        "etiqueta_intervalo": ultima["etiqueta_intervalo"],
        "limite_inferior": ultima["limite_inferior"],
        "frecuencia_acumulada_anterior": n_acum_prev,
        "frecuencia_clase_ni": ultima["ni"],
        "posicion_objetivo": objetivo,
        "valor": ultima["limite_superior"],
    }


def _medidas_no_agrupadas(edades: list[int]) -> dict[str, Any]:
    n = len(edades)
    ordenadas = sorted(edades)
    media = sum(ordenadas) / n
    mid = n // 2
    mediana = float(ordenadas[mid]) if n % 2 == 1 else (ordenadas[mid - 1] + ordenadas[mid]) / 2.0

    conteo = Counter(ordenadas)
    max_f = max(conteo.values())
    modas = [k for k, v in sorted(conteo.items()) if v == max_f]

    mg = math.exp(sum(math.log(x) for x in ordenadas) / n)
    mh = n / sum(1.0 / x for x in ordenadas)
    mc = math.sqrt(sum(x * x for x in ordenadas) / n)

    ss_total = sum((x - media) ** 2 for x in ordenadas)
    var_p = ss_total / n
    var_s = ss_total / (n - 1) if n > 1 else None
    dm = sum(abs(x - media) for x in ordenadas) / n

    return {
        "media_aritmetica": _r(media, 4),
        "mediana": _r(mediana, 4),
        "modas": modas,
        "media_geometrica": _r(mg, 4),
        "media_armonica": _r(mh, 4),
        "media_cuadratica": _r(mc, 4),
        "varianza_poblacional": _r(var_p, 4),
        "varianza_muestral": _r(var_s, 4) if var_s is not None else None,
        "desviacion_estandar_poblacional": _r(math.sqrt(var_p), 4),
        "desviacion_estandar_muestral": _r(math.sqrt(var_s), 4) if var_s is not None else None,
        "desviacion_media": _r(dm, 4),
    }


def analizar_caso_3(
    pregunta: dict[str, Any],
    edades: list[int],
    intervalos: int | None = None,
    filtros_aplicados: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Perform full Caso 3 grouped quantitative analysis for Edad (P-1)."""
    n = len(edades)
    if n == 0:
        raise ValueError("No hay observaciones disponibles con los filtros seleccionados.")
    if any(e <= 0 for e in edades):
        raise ValueError("Todas las edades deben ser positivas para calcular medias geométrica y armónica.")

    pasos, tabla = _construir_intervalos_caso_3(edades, intervalos_override=intervalos)
    ancho_c = pasos["ancho_clase_C"]
    m = len(tabla)

    # Central tendency (grouped)
    media = sum(f["marca_clase_xi"] * f["ni"] for f in tabla) / n
    mediana_info = _interpolar_cuantil_agrupado(tabla, n, ancho_c, 0.5)
    mediana = mediana_info["valor"]

    max_idx = max(range(m), key=lambda i: tabla[i]["ni"])
    li_mo = tabla[max_idx]["limite_inferior"]
    ni_mo = tabla[max_idx]["ni"]
    ni_prev = tabla[max_idx - 1]["ni"] if max_idx > 0 else 0
    ni_next = tabla[max_idx + 1]["ni"] if max_idx < m - 1 else 0
    d1 = ni_mo - ni_prev
    d2 = ni_mo - ni_next
    moda = li_mo + (d1 / (d1 + d2)) * ancho_c if (d1 + d2) > 0 else tabla[max_idx]["marca_clase_xi"]

    mg = math.exp(sum(f["ni"] * math.log(f["marca_clase_xi"]) for f in tabla if f["ni"] > 0) / n)
    mh = n / sum(f["ni"] / f["marca_clase_xi"] for f in tabla if f["ni"] > 0)
    mc = math.sqrt(sum(f["ni"] * (f["marca_clase_xi"] ** 2) for f in tabla) / n)

    relacion_ok = (mh <= mg + 1e-9) and (mg <= media + 1e-9) and (media <= mc + 1e-9)

    # Position measures (Quartiles, Deciles, Percentiles)
    cuartiles = []
    for k in range(1, 4):
        p = k / 4.0
        q_res = _interpolar_cuantil_agrupado(tabla, n, ancho_c, p)
        cuartiles.append(
            {
                "nombre": f"Q{k}",
                "orden": k,
                "proporcion": p,
                "posicion_objetivo": _r(q_res["posicion_objetivo"], 4),
                "clase": q_res["clase"],
                "etiqueta_intervalo": q_res["etiqueta_intervalo"],
                "valor": _r(q_res["valor"], 4),
            }
        )
    ric = cuartiles[2]["valor"] - cuartiles[0]["valor"]

    deciles = []
    for k in range(1, 10):
        p = k / 10.0
        d_res = _interpolar_cuantil_agrupado(tabla, n, ancho_c, p)
        deciles.append(
            {
                "nombre": f"D{k}",
                "orden": k,
                "proporcion": p,
                "posicion_objetivo": _r(d_res["posicion_objetivo"], 4),
                "clase": d_res["clase"],
                "etiqueta_intervalo": d_res["etiqueta_intervalo"],
                "valor": _r(d_res["valor"], 4),
            }
        )

    percentiles_dict: dict[str, float] = {}
    percentiles_clave = []
    claves_destacadas = {5, 10, 25, 50, 75, 90, 95, 99}
    for k in range(1, 100):
        p = k / 100.0
        p_res = _interpolar_cuantil_agrupado(tabla, n, ancho_c, p)
        val_r = _r(p_res["valor"], 4)
        percentiles_dict[f"P{k}"] = val_r
        if k in claves_destacadas:
            percentiles_clave.append(
                {
                    "nombre": f"P{k}",
                    "orden": k,
                    "proporcion": p,
                    "posicion_objetivo": _r(p_res["posicion_objetivo"], 4),
                    "clase": p_res["clase"],
                    "etiqueta_intervalo": p_res["etiqueta_intervalo"],
                    "valor": val_r,
                }
            )

    # Dispersion (grouped)
    ss_grouped = sum(f["ni"] * ((f["marca_clase_xi"] - media) ** 2) for f in tabla)
    var_p = ss_grouped / n
    var_s = ss_grouped / (n - 1) if n > 1 else None
    sd_p = math.sqrt(var_p)
    sd_s = math.sqrt(var_s) if var_s is not None else None
    dm = sum(f["ni"] * abs(f["marca_clase_xi"] - media) for f in tabla) / n
    cv_p = (sd_p / media) * 100.0 if media > 0 else 0.0
    cv_s = (sd_s / media) * 100.0 if (sd_s is not None and media > 0) else None

    # Charts: Histogram + Ogive (<) + Ogive (>) + Equilibrium Point
    histograma = [
        {
            "clase": f["clase"],
            "etiqueta_intervalo": f["etiqueta_intervalo"],
            "limite_inferior": f["limite_inferior"],
            "limite_superior": f["limite_superior"],
            "marca_clase_xi": f["marca_clase_xi"],
            "ni": f["ni"],
            "fi": f["fi"],
            "porcentaje": f["fi_porcentaje"],
        }
        for f in tabla
    ]

    ojiva_menor = [
        {
            "limite_x": tabla[0]["limite_inferior"],
            "y_ni": 0,
            "y_fi": 0.0,
            "y_porcentaje": 0.0,
        }
    ]
    for f in tabla:
        ojiva_menor.append(
            {
                "limite_x": f["limite_superior"],
                "y_ni": f["Ni_menor_que"],
                "y_fi": f["Fi_menor_que"],
                "y_porcentaje": f["Fi_menor_que_porcentaje"],
            }
        )

    ojiva_mayor = []
    for f in tabla:
        ojiva_mayor.append(
            {
                "limite_x": f["limite_inferior"],
                "y_ni": f["Ni_mayor_que"],
                "y_fi": f["Fi_mayor_que"],
                "y_porcentaje": f["Fi_mayor_que_porcentaje"],
            }
        )
    ojiva_mayor.append(
        {
            "limite_x": tabla[-1]["limite_superior"],
            "y_ni": 0,
            "y_fi": 0.0,
            "y_porcentaje": 0.0,
        }
    )

    punto_equilibrio = {
        "x": _r(mediana, 4),
        "y_ni": _r(n / 2.0, 2),
        "y_fi": 0.5,
        "y_porcentaje": 50.0,
        "interpretacion": (
            f"Las ojivas 'menor que' y 'mayor que' se intersecan en Edad = {mediana:.2f} años "
            f"(y = {n / 2.0:.1f} observaciones, 50% de la muestra), coincidiendo con la Mediana (Me)."
        ),
    }

    return {
        "codigo": pregunta["codigo"],
        "orden": pregunta["orden"],
        "nombre_variable": pregunta["nombre_variable"],
        "enunciado": pregunta["enunciado"],
        "unidad": pregunta.get("unidad"),
        "caso": "caso_3",
        "tipo_variable": pregunta["tipo"],
        "total_n": n,
        "filtros_aplicados": filtros_aplicados or {},
        "pasos_construccion": pasos,
        "tabla_frecuencias": tabla,
        "totales": {
            "n": n,
            "suma_fi": _r(sum(f["ni"] / n for f in tabla), 4),
            "suma_fi_porcentaje": _r(sum((f["ni"] / n) * 100.0 for f in tabla), 2),
        },
        "medidas": {
            "tendencia_central": {
                "media_aritmetica": _r(media, 4),
                "mediana": _r(mediana, 4),
                "moda": _r(moda, 4),
                "media_geometrica": _r(mg, 4),
                "media_armonica": _r(mh, 4),
                "media_cuadratica": _r(mc, 4),
                "relacion_medias_verificada": relacion_ok,
                "detalle_relacion": (
                    f"MH ({mh:.2f}) <= MG ({mg:.2f}) <= X_barra ({media:.2f}) <= MC ({mc:.2f})"
                ),
                "interpretacion_tendencia_central": (
                    f"La edad promedio agrupada es {media:.2f} años, mientras que el 50% de los "
                    f"encuestados tiene {mediana:.2f} años o menos (Me) y la edad más frecuente "
                    f"se concentra alrededor de {moda:.2f} años (Mo) en el intervalo {tabla[max_idx]['etiqueta_intervalo']}."
                ),
            },
            "posicion": {
                "cuartiles": cuartiles,
                "rango_intercuartilico_RIC": _r(ric, 4),
                "deciles": deciles,
                "percentiles_clave": percentiles_clave,
                "percentiles": percentiles_dict,
            },
            "dispersion": {
                "rango": float(pasos["recorrido_R"]),
                "varianza_poblacional": _r(var_p, 4),
                "varianza_muestral": _r(var_s, 4) if var_s is not None else None,
                "desviacion_estandar_poblacional": _r(sd_p, 4),
                "desviacion_estandar_muestral": _r(sd_s, 4) if sd_s is not None else None,
                "desviacion_media": _r(dm, 4),
                "coeficiente_variacion_poblacional_pct": _r(cv_p, 2),
                "coeficiente_variacion_muestral_pct": _r(cv_s, 2) if cv_s is not None else None,
            },
            "referencia_no_agrupada": _medidas_no_agrupadas(edades),
        },
        "graficos": {
            "tipos_permitidos": [
                "histograma",
                "ojiva_menor_que",
                "ojiva_mayor_que",
                "ojivas_punto_equilibrio",
            ],
            "tipos_prohibidos": ["circular"],
            "nota_prohibicion_circular": (
                "En el Caso 3 (variable cuantitativa agrupada en intervalos) NO corresponde utilizar "
                "diagrama circular; deben emplearse histograma, ojiva menor que, ojiva mayor que y punto de equilibrio."
            ),
            "histograma": histograma,
            "ojiva_menor_que": ojiva_menor,
            "ojiva_mayor_que": ojiva_mayor,
            "punto_equilibrio": punto_equilibrio,
        },
    }


def calcular_cuantil_caso_3(
    pregunta: dict[str, Any],
    edades: list[int],
    tipo: str,
    k: int,
    intervalos: int | None = None,
) -> dict[str, Any]:
    """Compute a single grouped quartile, decile, or percentile with full interpolation trace."""
    if not edades:
        raise ValueError("No hay observaciones disponibles con los filtros seleccionados.")

    tipo_norm = tipo.strip().lower()
    if tipo_norm == "cuartil":
        if not (1 <= k <= 3):
            raise ValueError("Para cuartiles, k debe estar entre 1 y 3.")
        proporcion = k / 4.0
        nombre = f"Q{k}"
    elif tipo_norm == "decil":
        if not (1 <= k <= 9):
            raise ValueError("Para deciles, k debe estar entre 1 y 9.")
        proporcion = k / 10.0
        nombre = f"D{k}"
    elif tipo_norm == "percentil":
        if not (1 <= k <= 99):
            raise ValueError("Para percentiles, k debe estar entre 1 y 99.")
        proporcion = k / 100.0
        nombre = f"P{k}"
    else:
        raise ValueError("El parámetro 'tipo' debe ser 'cuartil', 'decil' o 'percentil'.")

    pasos, tabla = _construir_intervalos_caso_3(edades, intervalos_override=intervalos)
    n = len(edades)
    ancho_c = pasos["ancho_clase_C"]
    res = _interpolar_cuantil_agrupado(tabla, n, ancho_c, proporcion)
    pct = proporcion * 100.0

    return {
        "variable": pregunta["nombre_variable"],
        "tipo": tipo_norm,
        "k": k,
        "nombre": nombre,
        "n": n,
        "proporcion": proporcion,
        "posicion_objetivo": _r(res["posicion_objetivo"], 4),
        "clase_seleccionada": res["clase"],
        "etiqueta_intervalo": res["etiqueta_intervalo"],
        "limite_inferior": res["limite_inferior"],
        "frecuencia_acumulada_anterior": res["frecuencia_acumulada_anterior"],
        "frecuencia_clase_ni": res["frecuencia_clase_ni"],
        "ancho_clase_C": ancho_c,
        "valor_calculado": _r(res["valor"], 4),
        "interpretacion": (
            f"El {nombre} vale {res['valor']:.2f} años: aproximadamente el {pct:.0f}% de las "
            f"personas encuestadas tiene {res['valor']:.2f} años o menos."
        ),
    }


def _etiquetar_valores_para_cruce(
    pregunta: dict[str, Any], valores: list[Any]
) -> tuple[list[str], list[str]]:
    """Map raw column values to ordered human labels (intervals for p1, option labels for p2..p15)."""
    if pregunta["codigo"] == "p1":
        edades = [int(v) for v in valores]
        _, tabla = _construir_intervalos_caso_3(edades)
        categorias = [f["etiqueta_intervalo"] for f in tabla]
        etiquetados: list[str] = []
        for edad in edades:
            for f in tabla:
                li, ls = f["limite_inferior"], f["limite_superior"]
                if (li <= edad <= ls) if f["cerrado_derecha"] else (li <= edad < ls):
                    etiquetados.append(f["etiqueta_intervalo"])
                    break
        return categorias, etiquetados

    mapa = {opt["codigo_opcion"]: opt["etiqueta"] for opt in pregunta["opciones"]}
    categorias = [opt["etiqueta"] for opt in pregunta["opciones"]]
    etiquetados = [mapa[str(v)] for v in valores]
    return categorias, etiquetados


def analizar_cruce(
    pregunta_fila: dict[str, Any],
    pregunta_col: dict[str, Any],
    pares: list[tuple[Any, Any]],
) -> dict[str, Any]:
    """Compute cross-tabulation table with row/col/total percentages, Chi-square, and Cramer's V."""
    n = len(pares)
    if n == 0:
        raise ValueError("No hay observaciones disponibles para realizar el cruce.")

    vals_fila = [p[0] for p in pares]
    vals_col = [p[1] for p in pares]

    cats_fila_all, etiq_fila = _etiquetar_valores_para_cruce(pregunta_fila, vals_fila)
    cats_col_all, etiq_col = _etiquetar_valores_para_cruce(pregunta_col, vals_col)

    conteo_pares = Counter(zip(etiq_fila, etiq_col))
    totales_fila_map = Counter(etiq_fila)
    totales_col_map = Counter(etiq_col)

    cats_fila = [c for c in cats_fila_all if totales_fila_map[c] > 0]
    cats_col = [c for c in cats_col_all if totales_col_map[c] > 0]

    tabla: list[dict[str, Any]] = []
    chi2 = 0.0

    for cf in cats_fila:
        tf = totales_fila_map[cf]
        celdas: list[dict[str, Any]] = []
        for cc in cats_col:
            tc = totales_col_map[cc]
            ni = conteo_pares.get((cf, cc), 0)
            esperada = (tf * tc) / n
            if esperada > 0:
                chi2 += ((ni - esperada) ** 2) / esperada
            celdas.append(
                {
                    "categoria_columna": cc,
                    "ni": ni,
                    "porcentaje_fila": _r((ni / tf) * 100.0, 2) if tf else 0.0,
                    "porcentaje_columna": _r((ni / tc) * 100.0, 2) if tc else 0.0,
                    "porcentaje_total": _r((ni / n) * 100.0, 2),
                    "frecuencia_esperada": _r(esperada, 2),
                }
            )
        tabla.append(
            {
                "categoria_fila": cf,
                "total_fila": tf,
                "porcentaje_fila_sobre_n": _r((tf / n) * 100.0, 2),
                "celdas": celdas,
            }
        )

    gl = max(0, (len(cats_fila) - 1) * (len(cats_col) - 1))
    min_dim = min(len(cats_fila) - 1, len(cats_col) - 1)
    v_cramer = math.sqrt(chi2 / (n * min_dim)) if (n > 0 and min_dim > 0) else 0.0

    par_top, freq_top = conteo_pares.most_common(1)[0]
    fuerza = (
        "despreciable"
        if v_cramer < 0.10
        else "débil"
        if v_cramer < 0.20
        else "moderada"
        if v_cramer < 0.40
        else "fuerte"
    )

    return {
        "variable_fila": pregunta_fila["nombre_variable"],
        "variable_columna": pregunta_col["nombre_variable"],
        "total_n": n,
        "categorias_fila": cats_fila,
        "categorias_columna": cats_col,
        "tabla": tabla,
        "totales_columna": {cc: totales_col_map[cc] for cc in cats_col},
        "chi_cuadrado": _r(chi2, 4),
        "grados_libertad": gl,
        "v_cramer": _r(v_cramer, 4),
        "interpretacion": (
            f"La combinación más frecuente entre '{pregunta_fila['nombre_variable']}' y "
            f"'{pregunta_col['nombre_variable']}' es ('{par_top[0]}' × '{par_top[1]}') con "
            f"{freq_top} observaciones ({(freq_top / n) * 100.0:.2f}% del total). "
            f"El estadístico Chi-cuadrado es {chi2:.4f} (gl={gl}) con V de Cramér = {v_cramer:.4f} "
            f"(asociación {fuerza})."
        ),
    }


def analizar_regresion_correlacion(
    valores_x: list[float],
    valores_y: list[float],
    nombre_x: str = "Variable X",
    nombre_y: str = "Variable Y",
    predecir_x: float | None = None,
) -> dict[str, Any]:
    """Compute simple linear regression (Y = a + bX) and Pearson correlation r."""
    if len(valores_x) != len(valores_y):
        raise ValueError(
            f"Las listas deben tener la misma longitud (X={len(valores_x)}, Y={len(valores_y)})."
        )
    n = len(valores_x)
    if n < 2:
        raise ValueError("Se requieren al menos 2 pares de observaciones (X, Y).")

    sum_x = sum(valores_x)
    sum_y = sum(valores_y)
    sum_x2 = sum(x * x for x in valores_x)
    sum_y2 = sum(y * y for y in valores_y)
    sum_xy = sum(x * y for x, y in zip(valores_x, valores_y))

    mean_x = sum_x / n
    mean_y = sum_y / n

    sxx = sum((x - mean_x) ** 2 for x in valores_x)
    syy = sum((y - mean_y) ** 2 for y in valores_y)
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(valores_x, valores_y))

    if sxx == 0:
        raise ValueError("No se puede ajustar la regresión lineal porque todos los valores de X son iguales.")

    b = sxy / sxx
    a = mean_y - b * mean_x
    r = sxy / math.sqrt(sxx * syy) if syy > 0 else 0.0
    r = max(-1.0, min(1.0, r))
    r2 = r * r

    cov_muestral = sxy / (n - 1)
    sd_x = math.sqrt(sxx / (n - 1))
    sd_y = math.sqrt(syy / (n - 1))

    puntos = []
    sse = 0.0
    for x, y in zip(valores_x, valores_y):
        y_est = a + b * x
        residuo = y - y_est
        sse += residuo * residuo
        puntos.append(
            {
                "x": _r(x, 4),
                "y": _r(y, 4),
                "y_estimado": _r(y_est, 4),
                "residuo": _r(residuo, 4),
            }
        )

    see = math.sqrt(sse / (n - 2)) if n > 2 else None
    xmin, xmax = min(valores_x), max(valores_x)
    recta = [
        {"x": _r(xmin, 4), "y": _r(a + b * xmin, 4)},
        {"x": _r(xmax, 4), "y": _r(a + b * xmax, 4)},
    ]

    signo = "+" if b >= 0 else "-"
    ecuacion = f"Y = {a:.4f} {signo} {abs(b):.4f}X"

    abs_r = abs(r)
    if abs_r >= 0.9:
        fuerza = "muy fuerte"
    elif abs_r >= 0.7:
        fuerza = "fuerte"
    elif abs_r >= 0.4:
        fuerza = "moderada"
    elif abs_r >= 0.2:
        fuerza = "débil"
    else:
        fuerza = "muy débil o nula"
    direccion = "positiva (directa)" if r > 0 else "negativa (inversa)" if r < 0 else "nula"

    prediccion = None
    if predecir_x is not None:
        prediccion = {
            "x": _r(predecir_x, 4),
            "y_estimado": _r(a + b * predecir_x, 4),
        }

    return {
        "nombre_x": nombre_x,
        "nombre_y": nombre_y,
        "n": n,
        "media_x": _r(mean_x, 4),
        "media_y": _r(mean_y, 4),
        "sumatorias": {
            "sum_x": _r(sum_x, 4),
            "sum_y": _r(sum_y, 4),
            "sum_x2": _r(sum_x2, 4),
            "sum_y2": _r(sum_y2, 4),
            "sum_xy": _r(sum_xy, 4),
        },
        "covarianza_muestral_Sxy": _r(cov_muestral, 4),
        "desviacion_x": _r(sd_x, 4),
        "desviacion_y": _r(sd_y, 4),
        "pendiente_b": _r(b, 4),
        "intercepto_a": _r(a, 4),
        "ecuacion": ecuacion,
        "coeficiente_correlacion_r": _r(r, 4),
        "coeficiente_determinacion_r2": _r(r2, 4),
        "r2_porcentaje": _r(r2 * 100.0, 2),
        "error_estandar_estimacion": _r(see, 4) if see is not None else None,
        "interpretacion_correlacion": (
            f"Correlación lineal {direccion} y {fuerza} (r = {r:.4f}). "
            f"El modelo explica el {r2 * 100.0:.2f}% de la variabilidad de '{nombre_y}' "
            f"a partir de '{nombre_x}'."
        ),
        "puntos": puntos,
        "recta_tendencia": recta,
        "prediccion": prediccion,
    }
