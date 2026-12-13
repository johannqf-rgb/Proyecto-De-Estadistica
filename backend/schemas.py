"""Modelos Pydantic v2 para respuestas y peticiones del backend estadístico."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class EncuestaMetaSchema(BaseModel):
    titulo: str
    institucion: str
    ciudad: str
    total_boletas: int


class OpcionPreguntaSchema(BaseModel):
    codigo_opcion: str
    etiqueta: str
    orden: int
    nota: str | None = None


class PreguntaResumenSchema(BaseModel):
    codigo: str
    etiqueta_excel: str
    orden: int
    nombre_variable: str
    enunciado: str
    caso: Literal["caso_1", "caso_2", "caso_3"]
    tipo: str
    unidad: str | None = None
    graficos_permitidos: list[str]
    graficos_prohibidos: list[str]
    medidas_permitidas: list[str]
    opciones: list[OpcionPreguntaSchema] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Caso 1: Variables Cualitativas
# ---------------------------------------------------------------------------


class FilaFrecuenciaCaso1(BaseModel):
    categoria: str
    ni: int
    fi: float
    fi_porcentaje: float


class TotalesCaso1(BaseModel):
    n: int
    suma_fi: float
    suma_fi_porcentaje: float


class ModaCaso1(BaseModel):
    tipo_distribucion: Literal["unimodal", "bimodal", "multimodal", "amodal"]
    categorias: list[str]
    frecuencia_maxima: int
    porcentaje: float
    interpretacion: str


class PuntoGraficoBarras(BaseModel):
    categoria: str
    ni: int
    fi: float
    porcentaje: float


class PuntoGraficoCircular(BaseModel):
    categoria: str
    ni: int
    fi: float
    porcentaje: float
    angulo_grados: float


class GraficosCaso1(BaseModel):
    tipos_permitidos: list[str]
    tipos_prohibidos: list[str]
    diagrama_barras: list[PuntoGraficoBarras]
    diagrama_circular: list[PuntoGraficoCircular]


class AnalisisCaso1Response(BaseModel):
    codigo: str
    orden: int
    nombre_variable: str
    enunciado: str
    caso: Literal["caso_1"] = "caso_1"
    tipo_variable: str
    total_n: int
    filtros_aplicados: dict[str, Any] = Field(default_factory=dict)
    tabla_frecuencias: list[FilaFrecuenciaCaso1]
    totales: TotalesCaso1
    moda: ModaCaso1
    nota_metodologica: str
    graficos: GraficosCaso1


# ---------------------------------------------------------------------------
# Caso 3: Variables Cuantitativas Agrupadas en Intervalos (Edad - P1)
# ---------------------------------------------------------------------------


class PasosConstruccionCaso3(BaseModel):
    n: int
    valor_minimo: int
    valor_maximo: int
    recorrido_R: int
    formula_sturges_exacta: float
    numero_intervalos_m: int
    intervalos_personalizados: bool = False
    ancho_exacto: float
    ancho_clase_C: int
    regla_intervalos: str


class FilaFrecuenciaCaso3(BaseModel):
    clase: int
    etiqueta_intervalo: str
    limite_inferior: float
    limite_superior: float
    cerrado_derecha: bool
    marca_clase_xi: float
    ni: int
    Ni_menor_que: int
    Ni_mayor_que: int
    fi: float
    Fi_menor_que: float
    Fi_mayor_que: float
    fi_porcentaje: float
    Fi_menor_que_porcentaje: float
    Fi_mayor_que_porcentaje: float


class TotalesCaso3(BaseModel):
    n: int
    suma_fi: float
    suma_fi_porcentaje: float


class TendenciaCentralCaso3(BaseModel):
    media_aritmetica: float
    mediana: float
    moda: float
    media_geometrica: float
    media_armonica: float
    media_cuadratica: float
    relacion_medias_verificada: bool
    detalle_relacion: str
    interpretacion_tendencia_central: str


class CuantilItem(BaseModel):
    nombre: str
    orden: int
    proporcion: float
    posicion_objetivo: float
    clase: int
    etiqueta_intervalo: str
    valor: float


class PosicionCaso3(BaseModel):
    cuartiles: list[CuantilItem]
    rango_intercuartilico_RIC: float
    deciles: list[CuantilItem]
    percentiles_clave: list[CuantilItem]
    percentiles: dict[str, float]


class DispersionCaso3(BaseModel):
    rango: float
    varianza_poblacional: float
    varianza_muestral: float | None = None
    desviacion_estandar_poblacional: float
    desviacion_estandar_muestral: float | None = None
    desviacion_media: float
    coeficiente_variacion_poblacional_pct: float
    coeficiente_variacion_muestral_pct: float | None = None


class MedidasNoAgrupadasReferencia(BaseModel):
    media_aritmetica: float
    mediana: float
    modas: list[int]
    media_geometrica: float
    media_armonica: float
    media_cuadratica: float
    varianza_poblacional: float
    varianza_muestral: float | None = None
    desviacion_estandar_poblacional: float
    desviacion_estandar_muestral: float | None = None
    desviacion_media: float


class MedidasCaso3(BaseModel):
    tendencia_central: TendenciaCentralCaso3
    posicion: PosicionCaso3
    dispersion: DispersionCaso3
    referencia_no_agrupada: MedidasNoAgrupadasReferencia


class BarraHistograma(BaseModel):
    clase: int
    etiqueta_intervalo: str
    limite_inferior: float
    limite_superior: float
    marca_clase_xi: float
    ni: int
    fi: float
    porcentaje: float


class PuntoOjiva(BaseModel):
    limite_x: float
    y_ni: int
    y_fi: float
    y_porcentaje: float


class PuntoEquilibrioOjivas(BaseModel):
    x: float
    y_ni: float
    y_fi: float
    y_porcentaje: float
    interpretacion: str


class GraficosCaso3(BaseModel):
    tipos_permitidos: list[str]
    tipos_prohibidos: list[str]
    nota_prohibicion_circular: str
    histograma: list[BarraHistograma]
    ojiva_menor_que: list[PuntoOjiva]
    ojiva_mayor_que: list[PuntoOjiva]
    punto_equilibrio: PuntoEquilibrioOjivas


class AnalisisCaso3Response(BaseModel):
    codigo: str
    orden: int
    nombre_variable: str
    enunciado: str
    unidad: str | None = None
    caso: Literal["caso_3"] = "caso_3"
    tipo_variable: str
    total_n: int
    filtros_aplicados: dict[str, Any] = Field(default_factory=dict)
    pasos_construccion: PasosConstruccionCaso3
    tabla_frecuencias: list[FilaFrecuenciaCaso3]
    totales: TotalesCaso3
    medidas: MedidasCaso3
    graficos: GraficosCaso3


class CuantilDetalleResponse(BaseModel):
    variable: str
    tipo: Literal["cuartil", "decil", "percentil"]
    k: int
    nombre: str
    n: int
    proporcion: float
    posicion_objetivo: float
    clase_seleccionada: int
    etiqueta_intervalo: str
    limite_inferior: float
    frecuencia_acumulada_anterior: int
    frecuencia_clase_ni: int
    ancho_clase_C: int
    valor_calculado: float
    interpretacion: str


# ---------------------------------------------------------------------------
# Cruce de variables (Tablas de Contingencia + Chi-cuadrado)
# ---------------------------------------------------------------------------


class CeldaCruce(BaseModel):
    categoria_columna: str
    ni: int
    porcentaje_fila: float
    porcentaje_columna: float
    porcentaje_total: float
    frecuencia_esperada: float


class FilaCruce(BaseModel):
    categoria_fila: str
    total_fila: int
    porcentaje_fila_sobre_n: float
    celdas: list[CeldaCruce]


class CruceResponse(BaseModel):
    variable_fila: str
    variable_columna: str
    total_n: int
    categorias_fila: list[str]
    categorias_columna: list[str]
    tabla: list[FilaCruce]
    totales_columna: dict[str, int]
    chi_cuadrado: float
    grados_libertad: int
    v_cramer: float
    interpretacion: str


# ---------------------------------------------------------------------------
# Regresión y Correlación (Módulo cuantitativo bivariado)
# ---------------------------------------------------------------------------


class RegresionRequest(BaseModel):
    nombre_x: str = Field(default="Variable X", min_length=1, max_length=100)
    nombre_y: str = Field(default="Variable Y", min_length=1, max_length=100)
    valores_x: list[float] = Field(..., min_length=2)
    valores_y: list[float] = Field(..., min_length=2)
    predecir_x: float | None = None


class PuntoDispersion(BaseModel):
    x: float
    y: float
    y_estimado: float
    residuo: float


class RegresionResponse(BaseModel):
    nombre_x: str
    nombre_y: str
    n: int
    media_x: float
    media_y: float
    sumatorias: dict[str, float]
    covarianza_muestral_Sxy: float
    desviacion_x: float
    desviacion_y: float
    pendiente_b: float
    intercepto_a: float
    ecuacion: str
    coeficiente_correlacion_r: float
    coeficiente_determinacion_r2: float
    r2_porcentaje: float
    error_estandar_estimacion: float | None = None
    interpretacion_correlacion: str
    puntos: list[PuntoDispersion]
    recta_tendencia: list[dict[str, float]]
    prediccion: dict[str, float] | None = None


# ---------------------------------------------------------------------------
# Boletas decodificadas, Resumen Ejecutivo y Auditoría
# ---------------------------------------------------------------------------


class RegistroLimpiezaSchema(BaseModel):
    id: int
    num_bol: int
    columna: str
    celda_excel: str
    valor_original: str
    valor_limpio: str
    motivo: str


class AuditoriaLimpiezaResponse(BaseModel):
    total_correcciones: int
    resumen_por_motivo: dict[str, int]
    resumen_por_columna: dict[str, int]
    registros: list[RegistroLimpiezaSchema]


class BoletaSchema(BaseModel):
    num_bol: int
    respuestas: dict[str, int | str]
    codigos_originales: dict[str, int | str] | None = None


class EncuestasPaginadasResponse(BaseModel):
    total_filtradas: int
    limit: int
    offset: int
    filtros_aplicados: dict[str, Any] = Field(default_factory=dict)
    boletas: list[BoletaSchema]


class BoletaDetalleResponse(BaseModel):
    num_bol: int
    respuestas: dict[str, int | str]
    codigos_limpios: dict[str, int | str]
    correcciones_aplicadas: list[RegistroLimpiezaSchema]


class ResumenEjecutivoResponse(BaseModel):
    encuesta: EncuestaMetaSchema
    total_preguntas: int
    preguntas_caso_1: int
    preguntas_caso_3: int
    edad_resumen: dict[str, Any]
    hallazgos_clave: list[dict[str, Any]]
    auditoria_limpieza: dict[str, Any]
