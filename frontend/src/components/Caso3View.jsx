import React, { useEffect, useState } from "react";
import { AlertTriangle, Calculator, CheckCircle2, Info, RotateCcw, SlidersHorizontal } from "lucide-react";
import { fetchAnalisisPregunta, fetchCuantilCaso3 } from "../api/client";
import HistogramChart from "./charts/HistogramChart";
import OgiveEquilibriumChart from "./charts/OgiveEquilibriumChart";

export default function Caso3View({ modoDidactico }) {
  const [sexo, setSexo] = useState("");
  const [acceso, setAcceso] = useState("");
  const [intervalos, setIntervalos] = useState("");

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [chartTab, setChartTab] = useState("equilibrio");
  const [modoEje, setModoEje] = useState("ni");
  const [mostrarPoligono, setMostrarPoligono] = useState(true);
  const [mostrarRefMedias, setMostrarRefMedias] = useState(true);
  const [mostrarNoAgrupada, setMostrarNoAgrupada] = useState(false);

  // Calculadora interactiva de cuantiles
  const [qTipo, setQTipo] = useState("cuartil");
  const [qK, setQK] = useState(1);
  const [cuantilRes, setCuantilRes] = useState(null);
  const [cuantilError, setCuantilError] = useState("");

  const maxK = qTipo === "cuartil" ? 3 : qTipo === "decil" ? 9 : 99;

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    const params = {
      sexo: sexo || undefined,
      filtro_pregunta: acceso ? "p6" : undefined,
      filtro_valor: acceso || undefined,
      intervalos: intervalos ? Number(intervalos) : undefined,
    };

    fetchAnalisisPregunta("p1", params)
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [sexo, acceso, intervalos]);

  useEffect(() => {
    let active = true;
    const clampedK = Math.min(Math.max(1, Number(qK) || 1), maxK);
    if (clampedK !== qK) {
      setQK(clampedK);
      return;
    }
    setCuantilError("");
    fetchCuantilCaso3({
      tipo: qTipo,
      k: clampedK,
      sexo: sexo || undefined,
      intervalos: intervalos ? Number(intervalos) : undefined,
    })
      .then((res) => {
        if (active) setCuantilRes(res);
      })
      .catch((err) => {
        if (active) setCuantilError(err.message);
      });

    return () => {
      active = false;
    };
  }, [qTipo, qK, maxK, sexo, intervalos]);

  const resetFiltros = () => {
    setSexo("");
    setAcceso("");
    setIntervalos("");
  };

  const tc = data?.medidas?.tendencia_central;
  const disp = data?.medidas?.dispersion;
  const pos = data?.medidas?.posicion;
  const refRaw = data?.medidas?.referencia_no_agrupada;
  const pasos = data?.pasos_construccion;

  return (
    <div className="section-stack">
      {/* Encabezado y controles */}
      <div className="card">
        <div className="card-header">
          <div>
            <span className="badge badge-caso3" style={{ marginBottom: 6 }}>
              Caso 3 · Variable Cuantitativa Agrupada en Intervalos
            </span>
            <h2 className="card-title" style={{ fontSize: "1.28rem" }}>
              Pregunta 1: Edad de la Población Encuestada
            </h2>
            <p className="card-subtitle">
              {data ? `${data.enunciado} · Unidad: ${data.unidad || "años"} · Observaciones activas: n = ${data.total_n}` : "Cargando análisis..."}
            </p>
          </div>
          <button type="button" className="btn btn-sm" onClick={resetFiltros}>
            <RotateCcw size={14} /> Restablecer filtros
          </button>
        </div>

        <div className="controls-bar">
          <div className="field">
            <label htmlFor="c3-sexo">Filtrar por Sexo</label>
            <select id="c3-sexo" className="select" value={sexo} onChange={(e) => setSexo(e.target.value)}>
              <option value="">Todos (Femenino y Masculino)</option>
              <option value="Femenino">Solo Femenino</option>
              <option value="Masculino">Solo Masculino</option>
            </select>
          </div>

          <div className="field">
            <label htmlFor="c3-acceso">Acceso a computadora (P-6)</label>
            <select id="c3-acceso" className="select" value={acceso} onChange={(e) => setAcceso(e.target.value)}>
              <option value="">Todos</option>
              <option value="Sí">Con acceso (Sí)</option>
              <option value="No">Sin acceso (No)</option>
            </select>
          </div>

          <div className="field">
            <label htmlFor="c3-intervalos">Número de intervalos (m)</label>
            <select
              id="c3-intervalos"
              className="select"
              value={intervalos}
              onChange={(e) => setIntervalos(e.target.value)}
            >
              <option value="">Automático (Regla de Sturges)</option>
              {[4, 5, 6, 7, 8, 9, 10, 12].map((num) => (
                <option key={num} value={num}>
                  {num} intervalos
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {loading && <div className="loading-box">Calculando tabla agrupada, medidas y ojivas...</div>}
      {error && <div className="error-box">{error}</div>}

      {data && !loading && !error && (
        <>
          {/* 3 Pasos de Construcción */}
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">
                  <SlidersHorizontal size={18} /> Pasos Obligatorios de Construcción (R, m, C)
                </h3>
                <p className="card-subtitle">{pasos.regla_intervalos}</p>
              </div>
            </div>

            <div className="grid-3">
              <div className="didactic-box">
                <div style={{ fontWeight: 800 }}>Paso 1: Recorrido o Rango (R)</div>
                <div style={{ fontSize: "1.3rem", fontWeight: 800, marginTop: 4 }}>
                  R = {pasos.recorrido_R} años
                </div>
                {modoDidactico && (
                  <div className="formula-pill">
                    R = Xₘₐₓ − Xₘᵢₙ = {pasos.valor_maximo} − {pasos.valor_minimo} = {pasos.recorrido_R}
                  </div>
                )}
              </div>

              <div className="didactic-box emerald">
                <div style={{ fontWeight: 800 }}>Paso 2: Número de Intervalos (m)</div>
                <div style={{ fontSize: "1.3rem", fontWeight: 800, marginTop: 4 }}>
                  m = {pasos.numero_intervalos_m} clases
                </div>
                {modoDidactico && (
                  <div className="formula-pill">
                    m = 1 + 3.322·log₁₀({pasos.n}) = {pasos.formula_sturges_exacta.toFixed(4)} → {pasos.numero_intervalos_m}
                  </div>
                )}
              </div>

              <div className="didactic-box gold">
                <div style={{ fontWeight: 800 }}>Paso 3: Ancho de Clase (C)</div>
                <div style={{ fontSize: "1.3rem", fontWeight: 800, marginTop: 4 }}>
                  C = {pasos.ancho_clase_C} años
                </div>
                {modoDidactico && (
                  <div className="formula-pill">
                    C = ⌈R / m⌉ = ⌈{pasos.recorrido_R} / {pasos.numero_intervalos_m}⌉ = ⌈{pasos.ancho_exacto.toFixed(2)}⌉ = {pasos.ancho_clase_C}
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Tabla de Frecuencias Agrupada */}
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">Tabla de Distribución de Frecuencias Agrupada</h3>
                <p className="card-subtitle">
                  Incluye marca de clase (xᵢ), frecuencias simples (nᵢ, fᵢ, fᵢ%) y acumuladas &ldquo;menor que&rdquo; (Nᵢ) y &ldquo;mayor que&rdquo; (Nᵢ*).
                </p>
              </div>
            </div>

            <div className="table-wrap">
              <table className="stats-table">
                <thead>
                  <tr>
                    <th>Clase</th>
                    <th>Intervalo [Lᵢ, Lₛ)</th>
                    <th className="num">xᵢ</th>
                    <th className="num">nᵢ</th>
                    <th className="num">Nᵢ (&lt;)</th>
                    <th className="num">Nᵢ* (&gt;)</th>
                    <th className="num">fᵢ</th>
                    <th className="num">Fᵢ (&lt;)</th>
                    <th className="num">Fᵢ* (&gt;)</th>
                    <th className="num">fᵢ%</th>
                    <th className="num">Fᵢ% (&lt;)</th>
                    <th className="num">Fᵢ*% (&gt;)</th>
                  </tr>
                </thead>
                <tbody>
                  {data.tabla_frecuencias.map((f) => (
                    <tr key={f.clase}>
                      <td className="mono">{f.clase}</td>
                      <td className="mono" style={{ fontWeight: 700 }}>{f.etiqueta_intervalo}</td>
                      <td className="num">{f.marca_clase_xi.toFixed(1)}</td>
                      <td className="num" style={{ fontWeight: 700 }}>{f.ni}</td>
                      <td className="num">{f.Ni_menor_que}</td>
                      <td className="num">{f.Ni_mayor_que}</td>
                      <td className="num">{f.fi.toFixed(4)}</td>
                      <td className="num">{f.Fi_menor_que.toFixed(4)}</td>
                      <td className="num">{f.Fi_mayor_que.toFixed(4)}</td>
                      <td className="num">{f.fi_porcentaje.toFixed(2)}%</td>
                      <td className="num">{f.Fi_menor_que_porcentaje.toFixed(2)}%</td>
                      <td className="num">{f.Fi_mayor_que_porcentaje.toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr>
                    <td colSpan={3}>Total</td>
                    <td className="num">{data.totales.n}</td>
                    <td className="num">—</td>
                    <td className="num">—</td>
                    <td className="num">{data.totales.suma_fi.toFixed(4)}</td>
                    <td className="num">—</td>
                    <td className="num">—</td>
                    <td className="num">{data.totales.suma_fi_porcentaje.toFixed(2)}%</td>
                    <td className="num">—</td>
                    <td className="num">—</td>
                  </tr>
                </tfoot>
              </table>
            </div>
          </div>

          {/* Gráficos del Caso 3 + Prohibición de circular */}
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">Gráficos Estadísticos del Caso 3</h3>
                <p className="card-subtitle">
                  Histograma continuo, Polígono de frecuencias, Ojivas (&lt; y &gt;) y Punto de Equilibrio.
                </p>
              </div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center" }}>
                <div className="segmented">
                  <button type="button" className={chartTab === "equilibrio" ? "active" : ""} onClick={() => setChartTab("equilibrio")}>
                    Ojivas + Equilibrio
                  </button>
                  <button type="button" className={chartTab === "histograma" ? "active" : ""} onClick={() => setChartTab("histograma")}>
                    Histograma
                  </button>
                  <button type="button" className={chartTab === "menor" ? "active" : ""} onClick={() => setChartTab("menor")}>
                    Ojiva &lt;
                  </button>
                  <button type="button" className={chartTab === "mayor" ? "active" : ""} onClick={() => setChartTab("mayor")}>
                    Ojiva &gt;
                  </button>
                </div>

                <div className="segmented">
                  <button type="button" className={modoEje === "ni" ? "active" : ""} onClick={() => setModoEje("ni")}>
                    Frecuencia (nᵢ)
                  </button>
                  <button type="button" className={modoEje === "porcentaje" ? "active" : ""} onClick={() => setModoEje("porcentaje")}>
                    Porcentaje (%)
                  </button>
                </div>
              </div>
            </div>

            {chartTab === "histograma" ? (
              <div>
                <div style={{ display: "flex", gap: 14, marginBottom: 10, flexWrap: "wrap" }}>
                  <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: "0.84rem", cursor: "pointer" }}>
                    <input type="checkbox" checked={mostrarPoligono} onChange={(e) => setMostrarPoligono(e.target.checked)} />
                    Mostrar Polígono de Frecuencias
                  </label>
                  <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: "0.84rem", cursor: "pointer" }}>
                    <input type="checkbox" checked={mostrarRefMedias} onChange={(e) => setMostrarRefMedias(e.target.checked)} />
                    Mostrar líneas de X̄, Me y Mo
                  </label>
                </div>
                <HistogramChart
                  data={data.graficos.histograma}
                  modo={modoEje}
                  mostrarPoligono={mostrarPoligono}
                  medias={mostrarRefMedias ? tc : null}
                />
              </div>
            ) : (
              <OgiveEquilibriumChart
                ojivaMenor={data.graficos.ojiva_menor_que}
                ojivaMayor={data.graficos.ojiva_mayor_que}
                puntoEquilibrio={data.graficos.punto_equilibrio}
                vista={chartTab === "equilibrio" ? "ambas" : chartTab}
                modo={modoEje}
              />
            )}

            <div className="didactic-box emerald" style={{ marginTop: 14 }}>
              <strong>Punto de Equilibrio:</strong> {data.graficos.punto_equilibrio.interpretacion}
            </div>

            <div className="didactic-box crimson" style={{ marginTop: 10, display: "flex", alignItems: "flex-start", gap: 10 }}>
              <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>Restricción metodológica:</strong> {data.graficos.nota_prohibicion_circular}
              </div>
            </div>
          </div>

          {/* Medidas de Tendencia Central y Dispersión */}
          <div className="grid-2">
            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">Medidas de Tendencia Central (Agrupadas)</h3>
                  <p className="card-subtitle">Las 6 medidas exigidas para el Caso 3.</p>
                </div>
                {tc.relacion_medias_verificada && (
                  <span className="badge badge-ok">
                    <CheckCircle2 size={13} /> MH ≤ MG ≤ X̄ ≤ MC
                  </span>
                )}
              </div>

              <div className="measure-grid">
                <div className="measure-item">
                  <div className="m-label">Media Aritmética (X̄)</div>
                  <div className="m-val">{tc.media_aritmetica.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">Σ(xᵢ·nᵢ) / n</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Mediana (Me)</div>
                  <div className="m-val">{tc.mediana.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">Lᵢ + [(n/2 − Nᵢ₋₁)/nᵢ]·C</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Moda (Mo)</div>
                  <div className="m-val">{tc.moda.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">Lᵢ + [Δ₁/(Δ₁ + Δ₂)]·C</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Media Geométrica (MG)</div>
                  <div className="m-val">{tc.media_geometrica.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">exp(Σ nᵢ·ln(xᵢ) / n)</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Media Armónica (MH)</div>
                  <div className="m-val">{tc.media_armonica.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">n / Σ(nᵢ / xᵢ)</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Media Cuadrática (MC)</div>
                  <div className="m-val">{tc.media_cuadratica.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">√[Σ(nᵢ·xᵢ²) / n]</div>}
                </div>
              </div>

              <div className="didactic-box" style={{ marginTop: 14 }}>
                <div><strong>Interpretación:</strong> {tc.interpretacion_tendencia_central}</div>
                <div className="mono" style={{ fontSize: "0.78rem", marginTop: 6, color: "var(--text-secondary)" }}>
                  Verificación: {tc.detalle_relacion}
                </div>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">Medidas de Dispersión (Agrupadas)</h3>
                  <p className="card-subtitle">Variabilidad de las edades respecto a la media.</p>
                </div>
                <button
                  type="button"
                  className="btn btn-sm"
                  onClick={() => setMostrarNoAgrupada((v) => !v)}
                >
                  <Info size={14} /> {mostrarNoAgrupada ? "Ocultar" : "Comparar con"} datos sin agrupar
                </button>
              </div>

              <div className="measure-grid">
                <div className="measure-item">
                  <div className="m-label">Varianza Muestral (S²)</div>
                  <div className="m-val">{disp.varianza_muestral !== null ? disp.varianza_muestral.toFixed(4) : "—"}</div>
                  {modoDidactico && <div className="m-formula">Σ nᵢ(xᵢ − X̄)² / (n − 1)</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Varianza Poblacional (σ²)</div>
                  <div className="m-val">{disp.varianza_poblacional.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">Σ nᵢ(xᵢ − X̄)² / n</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Desv. Estándar Muestral (S)</div>
                  <div className="m-val">{disp.desviacion_estandar_muestral !== null ? disp.desviacion_estandar_muestral.toFixed(4) : "—"}</div>
                  {modoDidactico && <div className="m-formula">√S²</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Desv. Estándar Pobl. (σ)</div>
                  <div className="m-val">{disp.desviacion_estandar_poblacional.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">√σ²</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Desviación Media (DM)</div>
                  <div className="m-val">{disp.desviacion_media.toFixed(4)}</div>
                  {modoDidactico && <div className="m-formula">Σ nᵢ|xᵢ − X̄| / n</div>}
                </div>
                <div className="measure-item">
                  <div className="m-label">Coef. Variación (CV%)</div>
                  <div className="m-val">
                    {disp.coeficiente_variacion_muestral_pct !== null
                      ? `${disp.coeficiente_variacion_muestral_pct.toFixed(2)}%`
                      : `${disp.coeficiente_variacion_poblacional_pct.toFixed(2)}%`}
                  </div>
                  {modoDidactico && <div className="m-formula">(S / X̄) · 100</div>}
                </div>
              </div>

              {mostrarNoAgrupada && refRaw && (
                <div className="didactic-box gold" style={{ marginTop: 14 }}>
                  <strong>Referencia exacta sin agrupar (datos originales):</strong>
                  <div className="mono" style={{ fontSize: "0.79rem", marginTop: 6 }}>
                    X̄ = {refRaw.media_aritmetica.toFixed(4)} · Me = {refRaw.mediana.toFixed(2)} · Modas = [{refRaw.modas.join(", ")}] · S = {refRaw.desviacion_estandar_muestral?.toFixed(4)} · DM = {refRaw.desviacion_media.toFixed(4)}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Medidas de Posición y Calculadora Interactiva de Cuantiles */}
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">
                  <Calculator size={18} /> Medidas de Posición: Cuartiles (Q), Deciles (D) y Percentiles (P)
                </h3>
                <p className="card-subtitle">
                  Calculadora interactiva con sustitución paso a paso de la fórmula de interpolación agrupada.
                </p>
              </div>
              <span className="badge badge-caso3">
                RIC (Q₃ − Q₁) = {pos.rango_intercuartilico_RIC.toFixed(4)} años
              </span>
            </div>

            <div className="controls-bar" style={{ marginBottom: 16 }}>
              <div className="field">
                <label htmlFor="q-tipo">Tipo de Cuantil</label>
                <select id="q-tipo" className="select" value={qTipo} onChange={(e) => setQTipo(e.target.value)}>
                  <option value="cuartil">Cuartil (Q₁ – Q₃)</option>
                  <option value="decil">Decil (D₁ – D₉)</option>
                  <option value="percentil">Percentil (P₁ – P₉₉)</option>
                </select>
              </div>

              <div className="field" style={{ minWidth: 220 }}>
                <label htmlFor="q-k">
                  Seleccionar k (1 a {maxK}): <span className="mono">{qTipo === "cuartil" ? `Q${qK}` : qTipo === "decil" ? `D${qK}` : `P${qK}`}</span>
                </label>
                <input
                  id="q-k"
                  type="range"
                  min={1}
                  max={maxK}
                  value={qK}
                  onChange={(e) => setQK(Number(e.target.value))}
                />
              </div>

              <div className="field" style={{ minWidth: 110 }}>
                <label htmlFor="q-k-num">Valor exacto k</label>
                <input
                  id="q-k-num"
                  type="number"
                  className="input"
                  min={1}
                  max={maxK}
                  value={qK}
                  onChange={(e) => setQK(Number(e.target.value))}
                />
              </div>
            </div>

            {cuantilError && <div className="error-box">{cuantilError}</div>}

            {cuantilRes && !cuantilError && (
              <div className="didactic-box" style={{ marginBottom: 16 }}>
                <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: 10, alignItems: "center" }}>
                  <div style={{ fontSize: "1.12rem", fontWeight: 800 }}>
                    {cuantilRes.nombre} = {cuantilRes.valor_calculado.toFixed(4)} años
                  </div>
                  <span className="badge badge-caso1">
                    Clase {cuantilRes.clase_seleccionada}: {cuantilRes.etiqueta_intervalo}
                  </span>
                </div>
                <p style={{ margin: "6px 0" }}>{cuantilRes.interpretacion}</p>
                {modoDidactico && (
                  <div className="formula-pill">
                    {cuantilRes.nombre} = Lᵢ + [(p·n − Nᵢ₋₁) / nᵢ] · C = {cuantilRes.limite_inferior} + [({cuantilRes.posicion_objetivo.toFixed(2)} − {cuantilRes.frecuencia_acumulada_anterior}) / {cuantilRes.frecuencia_clase_ni}] · {cuantilRes.ancho_clase_C} = {cuantilRes.valor_calculado.toFixed(4)}
                  </div>
                )}
              </div>
            )}

            <div className="grid-2">
              <div className="table-wrap">
                <table className="stats-table">
                  <thead>
                    <tr>
                      <th>Cuartil</th>
                      <th className="num">Posición (k·n/4)</th>
                      <th>Intervalo</th>
                      <th className="num">Valor (años)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {pos.cuartiles.map((q) => (
                      <tr key={q.nombre}>
                        <td style={{ fontWeight: 700 }}>{q.nombre} ({(q.proporcion * 100).toFixed(0)}%)</td>
                        <td className="num">{q.posicion_objetivo.toFixed(2)}</td>
                        <td className="mono">{q.etiqueta_intervalo}</td>
                        <td className="num" style={{ fontWeight: 700 }}>{q.valor.toFixed(4)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="table-wrap">
                <table className="stats-table">
                  <thead>
                    <tr>
                      <th>Decil</th>
                      <th className="num">Posición (k·n/10)</th>
                      <th>Intervalo</th>
                      <th className="num">Valor (años)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {pos.deciles.map((d) => (
                      <tr key={d.nombre}>
                        <td style={{ fontWeight: 700 }}>{d.nombre} ({(d.proporcion * 100).toFixed(0)}%)</td>
                        <td className="num">{d.posicion_objetivo.toFixed(2)}</td>
                        <td className="mono">{d.etiqueta_intervalo}</td>
                        <td className="num" style={{ fontWeight: 700 }}>{d.valor.toFixed(4)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
