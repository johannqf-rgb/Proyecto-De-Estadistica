import React, { useEffect, useState } from "react";
import { GitCompareArrows } from "lucide-react";
import { fetchCruce } from "../api/client";

export default function CruceView({ preguntas = [], modoDidactico }) {
  const [fila, setFila] = useState("p2");
  const [columna, setColumna] = useState("p9");
  const [metrica, setMetrica] = useState("ni");
  const [sexo, setSexo] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!fila || !columna || fila === columna) return;
    let active = true;
    setLoading(true);
    setError("");
    fetchCruce({ fila, columna, sexo: sexo || undefined })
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
  }, [fila, columna, sexo]);

  const handleFilaChange = (nextFila) => {
    setFila(nextFila);
    if (nextFila === columna) {
      const alt = preguntas.find((q) => q.codigo !== nextFila);
      if (alt) setColumna(alt.codigo);
    }
  };

  const handleColChange = (nextCol) => {
    setColumna(nextCol);
    if (nextCol === fila) {
      const alt = preguntas.find((q) => q.codigo !== nextCol);
      if (alt) setFila(alt.codigo);
    }
  };

  const renderCell = (c) => {
    if (metrica === "ni") return `${c.ni} (${c.porcentaje_fila.toFixed(1)}%)`;
    if (metrica === "porcentaje_fila") return `${c.porcentaje_fila.toFixed(2)}%`;
    if (metrica === "porcentaje_columna") return `${c.porcentaje_columna.toFixed(2)}%`;
    if (metrica === "porcentaje_total") return `${c.porcentaje_total.toFixed(2)}%`;
    return c.frecuencia_esperada.toFixed(2);
  };

  return (
    <div className="section-stack">
      <div className="card">
        <div className="card-header">
          <div>
            <span className="badge badge-caso1" style={{ marginBottom: 6 }}>
              Análisis Bivariado · Tablas de Contingencia
            </span>
            <h2 className="card-title" style={{ fontSize: "1.24rem" }}>
              <GitCompareArrows size={20} /> Cruce Interactivo entre Variables y Chi-Cuadrado (χ²)
            </h2>
            <p className="card-subtitle">
              Cruza dos preguntas cualesquiera (incluyendo Edad agrupada contra variables cualitativas).
            </p>
          </div>
        </div>

        <div className="controls-bar">
          <div className="field" style={{ flex: "1 1 220px" }}>
            <label htmlFor="cr-fila">Variable en Filas</label>
            <select id="cr-fila" className="select" value={fila} onChange={(e) => handleFilaChange(e.target.value)}>
              {preguntas.map((q) => (
                <option key={q.codigo} value={q.codigo}>
                  {q.orden}. {q.nombre_variable}
                </option>
              ))}
            </select>
          </div>

          <div className="field" style={{ flex: "1 1 220px" }}>
            <label htmlFor="cr-col">Variable en Columnas</label>
            <select id="cr-col" className="select" value={columna} onChange={(e) => handleColChange(e.target.value)}>
              {preguntas.map((q) => (
                <option key={q.codigo} value={q.codigo}>
                  {q.orden}. {q.nombre_variable}
                </option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="cr-metrica">Mostrar en celdas</label>
            <select id="cr-metrica" className="select" value={metrica} onChange={(e) => setMetrica(e.target.value)}>
              <option value="ni">Frecuencia nᵢ (% Fila)</option>
              <option value="porcentaje_fila">% por Fila</option>
              <option value="porcentaje_columna">% por Columna</option>
              <option value="porcentaje_total">% del Total (n)</option>
              <option value="frecuencia_esperada">Frecuencia Esperada (Eᵢⱼ)</option>
            </select>
          </div>

          <div className="field">
            <label htmlFor="cr-sexo">Submuestra Sexo</label>
            <select id="cr-sexo" className="select" value={sexo} onChange={(e) => setSexo(e.target.value)}>
              <option value="">Toda la muestra</option>
              <option value="Femenino">Solo Femenino</option>
              <option value="Masculino">Solo Masculino</option>
            </select>
          </div>
        </div>
      </div>

      {loading && <div className="loading-box">Calculando tabla de contingencia y Chi-cuadrado...</div>}
      {error && <div className="error-box">{error}</div>}

      {data && !loading && !error && (
        <>
          <div className="grid-4">
            <div className="kpi-card">
              <span className="kpi-label">Observaciones</span>
              <span className="kpi-value">{data.total_n}</span>
              <span className="kpi-foot">{data.variable_fila} × {data.variable_columna}</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-label">Chi-Cuadrado (χ²)</span>
              <span className="kpi-value">{data.chi_cuadrado.toFixed(4)}</span>
              <span className="kpi-foot">Grados de libertad (gl) = {data.grados_libertad}</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-label">V de Cramér</span>
              <span className="kpi-value">{data.v_cramer.toFixed(4)}</span>
              <span className="kpi-foot">Fuerza de asociación (0 a 1)</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-label">Dimensión Matriz</span>
              <span className="kpi-value">{data.categorias_fila.length} × {data.categorias_columna.length}</span>
              <span className="kpi-foot">Categorías activas observadas</span>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">
                  Tabla de Contingencia: {data.variable_fila} vs. {data.variable_columna}
                </h3>
              </div>
            </div>

            <div className="table-wrap">
              <table className="stats-table">
                <thead>
                  <tr>
                    <th>{data.variable_fila} \ {data.variable_columna}</th>
                    {data.categorias_columna.map((cc) => (
                      <th key={cc} className="num">{cc}</th>
                    ))}
                    <th className="num">Total Fila</th>
                  </tr>
                </thead>
                <tbody>
                  {data.tabla.map((row) => (
                    <tr key={row.categoria_fila}>
                      <td style={{ fontWeight: 700 }}>{row.categoria_fila}</td>
                      {row.celdas.map((cel) => (
                        <td key={cel.categoria_columna} className="num">
                          {renderCell(cel)}
                        </td>
                      ))}
                      <td className="num" style={{ fontWeight: 700 }}>
                        {row.total_fila} ({row.porcentaje_fila_sobre_n.toFixed(1)}%)
                      </td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr>
                    <td>Total Columna</td>
                    {data.categorias_columna.map((cc) => (
                      <td key={cc} className="num">{data.totales_columna[cc]}</td>
                    ))}
                    <td className="num">{data.total_n} (100%)</td>
                  </tr>
                </tfoot>
              </table>
            </div>

            <div className="didactic-box emerald" style={{ marginTop: 14 }}>
              <strong>Interpretación del cruce:</strong> {data.interpretacion}
              {modoDidactico && (
                <div className="formula-pill">
                  χ² = Σ [(Oᵢⱼ − Eᵢⱼ)² / Eᵢⱼ] = {data.chi_cuadrado.toFixed(4)} · V = √[χ² / (n · min(f−1, c−1))] = {data.v_cramer.toFixed(4)}
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
