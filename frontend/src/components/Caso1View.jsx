import React, { useEffect, useState } from "react";
import { Award, BarChart2, BookOpen, PieChart, RotateCcw } from "lucide-react";
import { fetchAnalisisPregunta } from "../api/client";
import BarChartCaso1 from "./charts/BarChartCaso1";
import PieChartCaso1 from "./charts/PieChartCaso1";

export default function Caso1View({
  preguntas = [],
  selectedCode,
  onSelectCode,
  modoDidactico,
}) {
  const cualitativas = preguntas.filter((q) => q.caso === "caso_1");

  const [sexo, setSexo] = useState("");
  const [edadMin, setEdadMin] = useState("");
  const [edadMax, setEdadMax] = useState("");
  const [incluirCeros, setIncluirCeros] = useState(true);

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!selectedCode) return;
    let active = true;
    setLoading(true);
    setError("");

    fetchAnalisisPregunta(selectedCode, {
      sexo: selectedCode === "p2" ? undefined : sexo || undefined,
      edad_min: edadMin ? Number(edadMin) : undefined,
      edad_max: edadMax ? Number(edadMax) : undefined,
      incluir_ceros: incluirCeros,
    })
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
  }, [selectedCode, sexo, edadMin, edadMax, incluirCeros]);

  const resetFiltros = () => {
    setSexo("");
    setEdadMin("");
    setEdadMax("");
    setIncluirCeros(true);
  };

  return (
    <div className="section-stack">
      {/* Selector de preguntas Caso 1 */}
      <div className="card">
        <div className="card-header">
          <div>
            <span className="badge badge-caso1" style={{ marginBottom: 6 }}>
              Caso 1 · Variables Cualitativas (P-2 a P-15)
            </span>
            <h2 className="card-title" style={{ fontSize: "1.24rem" }}>
              {data ? `Pregunta ${data.orden}: ${data.nombre_variable}` : "Análisis Cualitativo"}
            </h2>
            <p className="card-subtitle">
              {data ? `${data.enunciado} · Observaciones activas: n = ${data.total_n}` : "Selecciona una variable cualitativa"}
            </p>
          </div>
          <button type="button" className="btn btn-sm" onClick={resetFiltros}>
            <RotateCcw size={14} /> Restablecer filtros
          </button>
        </div>

        <div className="controls-bar" style={{ marginBottom: 14 }}>
          <div className="field" style={{ flex: "1 1 260px" }}>
            <label htmlFor="c1-pregunta">Variable Cualitativa</label>
            <select
              id="c1-pregunta"
              className="select"
              value={selectedCode}
              onChange={(e) => onSelectCode(e.target.value)}
            >
              {cualitativas.map((q) => (
                <option key={q.codigo} value={q.codigo}>
                  Pregunta {q.orden} — {q.nombre_variable}
                </option>
              ))}
            </select>
          </div>

          {selectedCode !== "p2" && (
            <div className="field">
              <label htmlFor="c1-sexo">Filtrar por Sexo</label>
              <select id="c1-sexo" className="select" value={sexo} onChange={(e) => setSexo(e.target.value)}>
                <option value="">Todos</option>
                <option value="Femenino">Femenino</option>
                <option value="Masculino">Masculino</option>
              </select>
            </div>
          )}

          <div className="field" style={{ minWidth: 110 }}>
            <label htmlFor="c1-emin">Edad mínima</label>
            <input
              id="c1-emin"
              type="number"
              className="input"
              placeholder="18"
              min={1}
              max={99}
              value={edadMin}
              onChange={(e) => setEdadMin(e.target.value)}
            />
          </div>

          <div className="field" style={{ minWidth: 110 }}>
            <label htmlFor="c1-emax">Edad máxima</label>
            <input
              id="c1-emax"
              type="number"
              className="input"
              placeholder="66"
              min={1}
              max={99}
              value={edadMax}
              onChange={(e) => setEdadMax(e.target.value)}
            />
          </div>

          <label style={{ display: "inline-flex", alignItems: "center", gap: 7, fontSize: "0.85rem", height: 38, cursor: "pointer" }}>
            <input
              type="checkbox"
              checked={incluirCeros}
              onChange={(e) => setIncluirCeros(e.target.checked)}
            />
            Mostrar opciones con 0 respuestas
          </label>
        </div>

        {/* Selector rápido de chips */}
        <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
          {cualitativas.map((q) => (
            <button
              key={q.codigo}
              type="button"
              className={`btn btn-sm ${selectedCode === q.codigo ? "btn-primary" : ""}`}
              onClick={() => onSelectCode(q.codigo)}
            >
              {q.orden}. {q.nombre_variable}
            </button>
          ))}
        </div>
      </div>

      {loading && <div className="loading-box">Calculando tabla de frecuencias y gráficos del Caso 1...</div>}
      {error && <div className="error-box">{error}</div>}

      {data && !loading && !error && (
        <>
          {/* Tabla de Frecuencias + Moda */}
          <div className="grid-2">
            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">Tabla de Frecuencias (Caso 1)</h3>
                  <p className="card-subtitle">
                    Categorías reales sin códigos crudos. La fila resaltada indica la Moda (M₀).
                  </p>
                </div>
              </div>

              <div className="table-wrap">
                <table className="stats-table">
                  <thead>
                    <tr>
                      <th>Categoría</th>
                      <th className="num">nᵢ</th>
                      <th className="num">fᵢ</th>
                      <th className="num">fᵢ%</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.tabla_frecuencias.map((row) => {
                      const esModal = data.moda.categorias.includes(row.categoria);
                      return (
                        <tr key={row.categoria} className={esModal ? "row-modal" : ""}>
                          <td>
                            {row.categoria}
                            {esModal && (
                              <span className="badge badge-ok" style={{ marginLeft: 8 }}>
                                Moda
                              </span>
                            )}
                          </td>
                          <td className="num">{row.ni}</td>
                          <td className="num">{row.fi.toFixed(4)}</td>
                          <td className="num">{row.fi_porcentaje.toFixed(2)}%</td>
                        </tr>
                      );
                    })}
                  </tbody>
                  <tfoot>
                    <tr>
                      <td>Total</td>
                      <td className="num">{data.totales.n}</td>
                      <td className="num">{data.totales.suma_fi.toFixed(4)}</td>
                      <td className="num">{data.totales.suma_fi_porcentaje.toFixed(2)}%</td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>

            <div className="card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", gap: 14 }}>
              <div>
                <div className="card-header">
                  <div>
                    <h3 className="card-title">
                      <Award size={18} /> Medida Estadística Permitida: Moda (M₀)
                    </h3>
                    <p className="card-subtitle">Distribución {data.moda.tipo_distribucion}</p>
                  </div>
                  <span className="badge badge-ok">
                    {data.moda.frecuencia_maxima} ({data.moda.porcentaje.toFixed(2)}%)
                  </span>
                </div>

                <div className="didactic-box emerald">
                  <div style={{ fontSize: "1.12rem", fontWeight: 800, marginBottom: 6 }}>
                    M₀ = {data.moda.categorias.length ? data.moda.categorias.join(" / ") : "Amodal"}
                  </div>
                  <p style={{ margin: 0 }}>{data.moda.interpretacion}</p>
                  {modoDidactico && (
                    <div className="formula-pill">
                      fᵢ = nᵢ / n = {data.moda.frecuencia_maxima} / {data.total_n} = {(data.moda.frecuencia_maxima / data.total_n).toFixed(4)} ({data.moda.porcentaje.toFixed(2)}%)
                    </div>
                  )}
                </div>
              </div>

              <div className="didactic-box">
                <div style={{ fontWeight: 700, display: "flex", alignItems: "center", gap: 6, marginBottom: 4 }}>
                  <BookOpen size={15} /> Regla Metodológica de Caso 1
                </div>
                <p style={{ margin: 0, fontSize: "0.85rem" }}>{data.nota_metodologica}</p>
              </div>
            </div>
          </div>

          {/* Gráficos obligatorios: Barras y Circular */}
          <div className="grid-2">
            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">
                    <BarChart2 size={18} /> Diagrama de Barras
                  </h3>
                  <p className="card-subtitle">Frecuencia absoluta (nᵢ) y porcentaje por categoría.</p>
                </div>
              </div>
              <BarChartCaso1
                data={data.graficos.diagrama_barras}
                categoriasModales={data.moda.categorias}
              />
            </div>

            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">
                    <PieChart size={18} /> Diagrama Circular
                  </h3>
                  <p className="card-subtitle">Ángulos proporcionales (fᵢ × 360° = 360°).</p>
                </div>
              </div>
              <PieChartCaso1 data={data.graficos.diagrama_circular} />
            </div>
          </div>
        </>
      )}
    </div>
  );
}
