"""Suite completa de pruebas para el backend estadístico FastAPI."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_salud_root_y_openapi():
    r_salud = client.get("/api/salud")
    assert r_salud.status_code == 200
    data = r_salud.json()
    assert data["estado"] == "ok"
    assert data["total_boletas"] == 122

    r_root = client.get("/")
    assert r_root.status_code == 200
    assert r_root.json()["total_boletas"] == 122
    assert "CONOCIMIENTO" in r_root.json()["proyecto"]

    r_docs = client.get("/docs")
    assert r_docs.status_code == 200

    r_schema = client.get("/openapi.json")
    assert r_schema.status_code == 200
    assert "/api/analisis/caso3/{codigo}" in r_schema.json()["paths"]


def test_preguntas_metadatos_exactos():
    resp = client.get("/api/preguntas")
    assert resp.status_code == 200
    preguntas = resp.json()
    assert len(preguntas) == 15

    assert preguntas[0]["codigo"] == "p1"
    assert preguntas[0]["nombre_variable"] == "Edad"
    assert preguntas[0]["caso"] == "caso_3"
    assert preguntas[0]["opciones"] == []
    assert "circular" in preguntas[0]["graficos_prohibidos"]

    for q in preguntas[1:]:
        assert q["caso"] == "caso_1"
        assert len(q["opciones"]) >= 2
        assert q["graficos_permitidos"] == ["barras", "circular"]
        assert q["medidas_permitidas"] == ["moda"]

    p2 = client.get("/api/preguntas/P-2").json()
    assert [o["etiqueta"] for o in p2["opciones"]] == ["Femenino", "Masculino"]

    p9 = client.get("/api/preguntas/9").json()
    assert p9["opciones"][-1]["etiqueta"] == "Muy bajo"
    assert p9["opciones"][-1]["nota"] == "Saltar a la pregunta 13"

    p15 = client.get("/api/preguntas/p15").json()
    assert len(p15["opciones"]) == 8
    assert p15["opciones"][4]["etiqueta"] == "Programación"


@pytest.mark.parametrize("codigo", [f"p{i}" for i in range(2, 16)])
def test_caso_1_todas_las_preguntas_cualitativas(codigo: str):
    resp = client.get(f"/api/analisis/caso1/{codigo}")
    assert resp.status_code == 200
    body = resp.json()

    assert body["caso"] == "caso_1"
    assert body["total_n"] == 122
    assert body["totales"]["n"] == 122
    assert body["totales"]["suma_fi"] == pytest.approx(1.0, abs=1e-3)
    assert body["totales"]["suma_fi_porcentaje"] == pytest.approx(100.0, abs=0.1)

    tabla = body["tabla_frecuencias"]
    assert sum(row["ni"] for row in tabla) == 122

    # Ninguna categoría debe mostrarse como código crudo de una sola letra
    for row in tabla:
        assert len(row["categoria"]) > 1, f"Categoría cruda detectada en {codigo}: {row['categoria']}"

    assert body["moda"]["frecuencia_maxima"] > 0
    assert len(body["moda"]["categorias"]) >= 1
    assert body["nombre_variable"] in body["moda"]["interpretacion"]

    assert body["graficos"]["tipos_permitidos"] == ["barras", "circular"]
    assert sum(p["angulo_grados"] for p in body["graficos"]["diagrama_circular"]) == pytest.approx(
        360.0, abs=0.5
    )


def test_caso_1_opciones_cero_y_p11_limpia():
    r_con_ceros = client.get("/api/analisis/caso1/p4?incluir_ceros=true").json()
    cats_con = {r["categoria"]: r["ni"] for r in r_con_ceros["tabla_frecuencias"]}
    assert cats_con["Ninguno"] == 0

    r_sin_ceros = client.get("/api/analisis/caso1/p4?incluir_ceros=false").json()
    cats_sin = {r["categoria"]: r["ni"] for r in r_sin_ceros["tabla_frecuencias"]}
    assert "Ninguno" not in cats_sin

    r_p11 = client.get("/api/analisis/caso1/p11").json()
    cats_p11 = {r["categoria"]: r["ni"] for r in r_p11["tabla_frecuencias"]}
    assert cats_p11 == {"Sí": 89, "No": 33}


def test_caso_3_edad_exacta():
    resp = client.get("/api/analisis/caso3/p1")
    assert resp.status_code == 200
    body = resp.json()

    assert body["caso"] == "caso_3"
    assert body["nombre_variable"] == "Edad"
    assert body["total_n"] == 122

    pasos = body["pasos_construccion"]
    assert pasos["valor_minimo"] == 18
    assert pasos["valor_maximo"] == 66
    assert pasos["recorrido_R"] == 48
    assert pasos["numero_intervalos_m"] == 8
    assert pasos["ancho_clase_C"] == 6

    tabla = body["tabla_frecuencias"]
    assert [f["ni"] for f in tabla] == [109, 4, 2, 1, 2, 2, 1, 1]
    assert tabla[0]["etiqueta_intervalo"] == "[18, 24)"
    assert tabla[-1]["etiqueta_intervalo"] == "[60, 66]"
    assert tabla[-1]["Ni_menor_que"] == 122
    assert tabla[0]["Ni_mayor_que"] == 122

    tc = body["medidas"]["tendencia_central"]
    assert tc["media_armonica"] == pytest.approx(22.0139, abs=1e-3)
    assert tc["media_geometrica"] == pytest.approx(22.4093, abs=1e-3)
    assert tc["media_aritmetica"] == pytest.approx(23.0656, abs=1e-3)
    assert tc["media_cuadratica"] == pytest.approx(24.1501, abs=1e-3)
    assert tc["mediana"] == pytest.approx(21.3578, abs=1e-3)
    assert tc["moda"] == pytest.approx(21.0561, abs=1e-3)
    assert tc["relacion_medias_verificada"] is True

    disp = body["medidas"]["dispersion"]
    assert disp["rango"] == 48.0
    assert disp["varianza_poblacional"] == pytest.approx(51.2088, abs=1e-3)
    assert disp["varianza_muestral"] == pytest.approx(51.6320, abs=1e-3)
    assert disp["desviacion_media"] == pytest.approx(3.6909, abs=1e-3)

    graficos = body["graficos"]
    assert "circular" in graficos["tipos_prohibidos"]
    assert "diagrama_circular" not in graficos
    assert len(graficos["ojiva_menor_que"]) == 9
    assert len(graficos["ojiva_mayor_que"]) == 9
    assert graficos["ojiva_menor_que"][0]["y_ni"] == 0
    assert graficos["ojiva_menor_que"][-1]["y_ni"] == 122
    assert graficos["ojiva_mayor_que"][0]["y_ni"] == 122
    assert graficos["ojiva_mayor_que"][-1]["y_ni"] == 0

    eq = graficos["punto_equilibrio"]
    assert eq["x"] == pytest.approx(tc["mediana"], abs=1e-4)
    assert eq["y_ni"] == 61.0
    assert eq["y_porcentaje"] == 50.0


def test_guardas_metodologicas_y_enrutamiento():
    assert client.get("/api/analisis/caso1/p1").status_code == 400
    assert client.get("/api/analisis/caso3/p2").status_code == 400

    assert client.get("/api/analisis/pregunta/P-1").json()["caso"] == "caso_3"
    assert client.get("/api/analisis/pregunta/p2").json()["caso"] == "caso_1"


def test_filtros_y_casos_borde_edad():
    # Subconjunto donde todas las edades son 18 -> R=0 (n=83)
    r_18 = client.get("/api/analisis/caso3/p1?edad_min=18&edad_max=18")
    assert r_18.status_code == 200
    b_18 = r_18.json()
    assert b_18["total_n"] == 83
    assert b_18["pasos_construccion"]["recorrido_R"] == 0
    assert b_18["pasos_construccion"]["numero_intervalos_m"] == 1

    # Filtro por sexo con etiqueta legible
    r_fem = client.get("/api/analisis/pregunta/p6?sexo=Femenino")
    assert r_fem.status_code == 200
    assert r_fem.json()["total_n"] == 66

    # Rango sin resultados
    r_empty = client.get("/api/analisis/caso3/p1?edad_min=90")
    assert r_empty.status_code == 422


def test_cuantil_interactivo():
    me = client.get("/api/analisis/caso3/p1").json()["medidas"]["tendencia_central"]["mediana"]
    q2 = client.get("/api/analisis/caso3/p1/cuantil?tipo=cuartil&k=2").json()
    d5 = client.get("/api/analisis/caso3/p1/cuantil?tipo=decil&k=5").json()
    p50 = client.get("/api/analisis/caso3/p1/cuantil?tipo=percentil&k=50").json()

    assert q2["valor_calculado"] == pytest.approx(me, abs=1e-4)
    assert d5["valor_calculado"] == pytest.approx(me, abs=1e-4)
    assert p50["valor_calculado"] == pytest.approx(me, abs=1e-4)

    bad = client.get("/api/analisis/caso3/p1/cuantil?tipo=cuartil&k=4")
    assert bad.status_code == 422


def test_cruce_variables():
    r = client.get("/api/analisis/cruce?fila=p2&columna=p6")
    assert r.status_code == 200
    body = r.json()
    assert body["total_n"] == 122
    assert body["variable_fila"] == "Sexo"
    assert body["variable_columna"] == "Acceso a computadora"
    assert body["grados_libertad"] == 1
    assert sum(body["totales_columna"].values()) == 122

    r_edad = client.get("/api/analisis/cruce?fila=p1&columna=p9")
    assert r_edad.status_code == 200
    assert r_edad.json()["total_n"] == 122


def test_regresion_correlacion():
    payload = {
        "nombre_x": "Horas estudio",
        "nombre_y": "Nota",
        "valores_x": [1, 2, 3, 4, 5],
        "valores_y": [3, 5, 7, 9, 11],
        "predecir_x": 6,
    }
    r = client.post("/api/analisis/regresion-correlacion", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert body["pendiente_b"] == pytest.approx(2.0, abs=1e-6)
    assert body["intercepto_a"] == pytest.approx(1.0, abs=1e-6)
    assert body["coeficiente_correlacion_r"] == pytest.approx(1.0, abs=1e-6)
    assert body["prediccion"]["y_estimado"] == pytest.approx(13.0, abs=1e-6)

    # X constante -> error limpio 422
    r_const = client.post(
        "/api/analisis/regresion-correlacion",
        json={"valores_x": [5, 5, 5], "valores_y": [1, 2, 3]},
    )
    assert r_const.status_code == 422

    # Ejemplo integrado
    assert client.get("/api/analisis/regresion-correlacion/ejemplo").status_code == 200


def test_boletas_auditoria_y_resumen():
    r_list = client.get("/api/encuestas?limit=10&offset=0")
    assert r_list.status_code == 200
    assert r_list.json()["total_filtradas"] == 122
    assert len(r_list.json()["boletas"]) == 10

    r_b42 = client.get("/api/encuestas/42")
    assert r_b42.status_code == 200
    b42 = r_b42.json()
    assert b42["respuestas"]["Manejo de archivos y carpetas"] == "Sí"
    assert len(b42["correcciones_aplicadas"]) == 1

    assert client.get("/api/encuestas/999").status_code == 404

    r_audit = client.get("/api/auditoria/limpieza")
    assert r_audit.status_code == 200
    assert r_audit.json()["total_correcciones"] == 39

    r_res = client.get("/api/resumen")
    assert r_res.status_code == 200
    assert r_res.json()["preguntas_caso_1"] == 14
    assert r_res.json()["preguntas_caso_3"] == 1

    r_comp = client.get("/api/analisis/completo")
    assert r_comp.status_code == 200
    assert len(r_comp.json()["resultados"]) == 15
