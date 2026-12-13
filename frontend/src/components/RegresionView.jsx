import React, { useEffect, useState } from "react";
import { Plus, Trash2, TrendingUp } from "lucide-react";
import { calcularRegresion, fetchRegresionEjemplo } from "../api/client";
import ScatterRegressionChart from "./charts/ScatterRegressionChart";

export default function RegresionView({ modoDidactico }) {
  const [nombreX, setNombreX] = useState("Edad (años)");
  const [nombreY, setNombreY] = useState("Índice de dominio computacional (0–11 pts)");
  const [pares, setPares] = useState([]);
  const [predecirX, setPredecirX] = useState("25");
  const [res, setRes] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [esEjemploEncuesta, setEsEjemploEncuesta] = useState(true);

  const cargarEjemploEncuesta = () => {
    setLoading(true);
    setError("");
    fetchRegresionEjemplo()
      .then((data) => {
        setRes(data);
        setNombreX(data.nombre_x);
        setNombreY(data.nombre_y);
        setPares(data.puntos.map((p) => ({ x: String(p.x), y: String(p.y) })));
        setPredecirX(data.prediccion ? String(data.prediccion.x) : "25");
        setEsEjemploEncuesta(true);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    cargarEjemploEncuesta();
  }, []);

  const cargarEjemploClase = () => {
    const sample = [
      { x: "2", y: "55" },
      { x: "4", y: "64" },
      { x: "6", y: "72" },
      { x: "8", y: "83" },
      { x: "10", y: "91" },
      { x: "12", y: "96" },
    ];
    setNombreX("Horas semanales de práctica en PC");
    setNombreY("Calificación en evaluación práctica");
    setPares(sample);
    setPredecirX("9");
    setEsEjemploEncuesta(false);
    ejecutarCalculo("Horas semanales de práctica en PC", "Calificación en evaluación práctica", sample, "9");
  };

  const ejecutarCalculo = async (nx = nombreX, ny = nombreY, rows = pares, pred = predecirX) => {
    setError("");
    const xs = rows.map((r) => Number(r.x));
    const ys = rows.map((r) => Number(r.y));
    if (xs.some(Number.isNaN) || ys.some(Number.isNaN)) {
      setError("Todos los valores de X e Y deben ser números válidos.");
      return;
    }
    setLoading(true);
    try {
      const data = await calcularRegresion({
        nombre_x: nx,
        nombre_y: ny,
        valores_x: xs,
        valores_y: ys,
        predecir_x: pred !== "" && !Number.isNaN(Number(pred)) ? Number(pred) : null,
      });
      setRes(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const updatePar = (idx, field, val) => {
    setPares((prev) => prev.map((row, i) => (i === idx ? { ...row, [field]: val } : row)));
  };

  const addPar = () => {
    setPares((prev) => [...prev, { x: "0", y: "0" }]);
    setEsEjemploEncuesta(false);
  };

  const removePar = (idx) => {
    setPares((prev) => prev.filter((_, i) => i !== idx));
    setEsEjemploEncuesta(false);
  };

  return (
    <div className="section-stack">
      <div className="card">
        <div className="card-header">
          <div>
            <span className="badge badge-caso3" style={{ marginBottom: 6 }}>
              Módulo Bivariado · Regresión y Correlación Lineal
            </span>
            <h2 className="card-title" style={{ fontSize: "1.24rem" }}>
              <TrendingUp size={20} /> Regresión Lineal Simple (Y = a + bX) y Correlación de Pearson (r)
            </h2>
            <p className="card-subtitle">
              Carga los datos reales de tu encuesta (Edad vs. Índice de dominio) o edita tus propios pares (X, Y).
            </p>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button type="button" className="btn btn-sm" onClick={cargarEjemploEncuesta}>
              Datos reales de la encuesta (n=122)
            </button>
            <button type="button" className="btn btn-sm" onClick={cargarEjemploClase}>
              Ejemplo práctico (6 pares)
            </button>
          </div>
        </div>

        <div className="controls-bar">
          <div className="field" style={{ flex: "1 1 200px" }}>
            <label htmlFor="reg-nx">Nombre variable X</label>
            <input id="reg-nx" className="input" value={nombreX} onChange={(e) => setNombreX(e.target.value)} />
          </div>
          <div className="field" style={{ flex: "1 1 200px" }}>
            <label htmlFor="reg-ny">Nombre variable Y</label>
            <input id="reg-ny" className="input" value={nombreY} onChange={(e) => setNombreY(e.target.value)} />
          </div>
          <div className="field" style={{ minWidth: 130 }}>
            <label htmlFor="reg-pred">Predecir Y para X =</label>
            <input
              id="reg-pred"
              type="number"
              className="input"
              value={predecirX}
              onChange={(e) => setPredecirX(e.target.value)}
            />
          </div>
          <button type="button" className="btn btn-primary" onClick={() => ejecutarCalculo()}>
            Calcular Modelo
          </button>
        </div>
      </div>

      {loading && <div className="loading-box">Ajustando recta de mínimos cuadrados y correlación...</div>}
      {error && <div className="error-box">{error}</div>}

      {res && !loading && !error && (
        <>
          <div className="grid-4">
            <div className="kpi-card">
              <span className="kpi-label">Ecuación de la Recta</span>
              <span className="kpi-value" style={{ fontSize: "1.12rem", fontFamily: "var(--font-mono)" }}>
                {res.ecuacion}
              </span>
              <span className="kpi-foot">a = {res.intercepto_a.toFixed(4)} · b = {res.pendiente_b.toFixed(4)}</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-label">Correlación (r)</span>
              <span className="kpi-value">{res.coeficiente_correlacion_r.toFixed(4)}</span>
              <span className="kpi-foot">Covarianza Sₓᵧ = {res.covarianza_muestral_Sxy.toFixed(4)}</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-label">Determinación (R²)</span>
              <span className="kpi-value">{res.r2_porcentaje.toFixed(2)}%</span>
              <span className="kpi-foot">R² = {res.coeficiente_determinacion_r2.toFixed(4)}</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-label">Predicción Ŷ</span>
              <span className="kpi-value">
                {res.prediccion ? res.prediccion.y_estimado.toFixed(4) : "—"}
              </span>
              <span className="kpi-foot">
                {res.prediccion ? `Para X = ${res.prediccion.x}` : "Ingresa un valor en X"}
              </span>
            </div>
          </div>

          <div className="grid-2">
            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">Gráfico de Dispersión y Recta de Tendencia</h3>
                  <p className="card-subtitle">n = {res.n} pares observados.</p>
                </div>
              </div>
              <ScatterRegressionChart
                puntos={res.puntos}
                recta={res.recta_tendencia}
                prediccion={res.prediccion}
                nombreX={res.nombre_x}
                nombreY={res.nombre_y}
              />
              <div className="didactic-box" style={{ marginTop: 12 }}>
                <strong>Interpretación:</strong> {res.interpretacion_correlacion}
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">Sumatorias y Parámetros del Modelo</h3>
                  <p className="card-subtitle">Resultados intermedios para verificar cálculos manuales.</p>
                </div>
              </div>

              <div className="measure-grid" style={{ marginBottom: 14 }}>
                <div className="measure-item">
                  <div className="m-label">ΣX</div>
                  <div className="m-val">{res.sumatorias.sum_x.toFixed(2)}</div>
                </div>
                <div className="measure-item">
                  <div className="m-label">ΣY</div>
                  <div className="m-val">{res.sumatorias.sum_y.toFixed(2)}</div>
                </div>
                <div className="measure-item">
                  <div className="m-label">ΣX²</div>
                  <div className="m-val">{res.sumatorias.sum_x2.toFixed(2)}</div>
                </div>
                <div className="measure-item">
                  <div className="m-label">ΣY²</div>
                  <div className="m-val">{res.sumatorias.sum_y2.toFixed(2)}</div>
                </div>
                <div className="measure-item">
                  <div className="m-label">ΣXY</div>
                  <div className="m-val">{res.sumatorias.sum_xy.toFixed(2)}</div>
                </div>
                <div className="measure-item">
                  <div className="m-label">Medias (X̄, Ȳ)</div>
                  <div className="m-val" style={{ fontSize: "0.95rem" }}>
                    ({res.media_x.toFixed(2)}, {res.media_y.toFixed(2)})
                  </div>
                </div>
              </div>

              {modoDidactico && (
                <div className="didactic-box emerald" style={{ marginBottom: 14 }}>
                  <div className="mono" style={{ fontSize: "0.78rem" }}>
                    b = Sₓᵧ / Sₓ² = {res.pendiente_b.toFixed(4)} · a = Ȳ − b·X̄ = {res.intercepto_a.toFixed(4)}
                  </div>
                </div>
              )}

              {/* Editor de pares (cuando es dataset editable o primeros pares) */}
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                <span style={{ fontWeight: 700, fontSize: "0.9rem" }}>
                  {esEjemploEncuesta ? "Muestra de pares (122 boletas activas)" : "Editor interactivo de pares (X, Y)"}
                </span>
                {!esEjemploEncuesta && (
                  <button type="button" className="btn btn-sm" onClick={addPar}>
                    <Plus size={14} /> Agregar par
                  </button>
                )}
              </div>

              <div className="table-wrap" style={{ maxHeight: 230 }}>
                <table className="stats-table">
                  <thead>
                    <tr>
                      <th>#</th>
                      <th className="num">X</th>
                      <th className="num">Y</th>
                      <th className="num">Ŷ</th>
                      {!esEjemploEncuesta && <th className="num">Quitar</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {(esEjemploEncuesta ? pares.slice(0, 12) : pares).map((row, idx) => (
                      <tr key={idx}>
                        <td className="mono">{idx + 1}</td>
                        <td className="num">
                          {esEjemploEncuesta ? (
                            row.x
                          ) : (
                            <input
                              type="number"
                              className="input"
                              style={{ height: 30, width: 80, textAlign: "right" }}
                              value={row.x}
                              onChange={(e) => updatePar(idx, "x", e.target.value)}
                            />
                          )}
                        </td>
                        <td className="num">
                          {esEjemploEncuesta ? (
                            row.y
                          ) : (
                            <input
                              type="number"
                              className="input"
                              style={{ height: 30, width: 80, textAlign: "right" }}
                              value={row.y}
                              onChange={(e) => updatePar(idx, "y", e.target.value)}
                            />
                          )}
                        </td>
                        <td className="num">{res.puntos[idx]?.y_estimado.toFixed(2)}</td>
                        {!esEjemploEncuesta && (
                          <td className="num">
                            <button
                              type="button"
                              className="btn btn-sm"
                              onClick={() => removePar(idx)}
                              disabled={pares.length <= 2}
                            >
                              <Trash2 size={13} />
                            </button>
                          </td>
                        )}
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
