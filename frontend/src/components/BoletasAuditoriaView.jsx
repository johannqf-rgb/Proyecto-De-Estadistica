import React, { useEffect, useState } from "react";
import { CheckCircle2, ClipboardCheck, Eye, FileSpreadsheet, Search, X } from "lucide-react";
import { fetchAuditoriaLimpieza, fetchEncuestaDetalle, fetchEncuestas } from "../api/client";

export default function BoletasAuditoriaView() {
  const [subTab, setSubTab] = useState("boletas");

  // Boletas
  const [boletasData, setBoletasData] = useState(null);
  const [sexo, setSexo] = useState("");
  const [edadMin, setEdadMin] = useState("");
  const [edadMax, setEdadMax] = useState("");
  const [offset, setOffset] = useState(0);
  const limit = 15;

  // Detalle modal
  const [detalle, setDetalle] = useState(null);

  // Auditoría
  const [auditoria, setAuditoria] = useState(null);
  const [busquedaAudit, setBusquedaAudit] = useState("");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (subTab !== "boletas") return;
    let active = true;
    setLoading(true);
    setError("");
    fetchEncuestas({
      limit,
      offset,
      sexo: sexo || undefined,
      edad_min: edadMin ? Number(edadMin) : undefined,
      edad_max: edadMax ? Number(edadMax) : undefined,
    })
      .then((res) => {
        if (active) setBoletasData(res);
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
  }, [subTab, offset, sexo, edadMin, edadMax]);

  useEffect(() => {
    if (subTab !== "auditoria") return;
    let active = true;
    setLoading(true);
    setError("");
    fetchAuditoriaLimpieza()
      .then((res) => {
        if (active) setAuditoria(res);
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
  }, [subTab]);

  const abrirDetalle = async (numBol) => {
    try {
      const det = await fetchEncuestaDetalle(numBol);
      setDetalle(det);
    } catch (err) {
      setError(err.message);
    }
  };

  const registrosFiltrados = auditoria
    ? auditoria.registros.filter((r) => {
        const q = busquedaAudit.trim().toLowerCase();
        if (!q) return true;
        return (
          String(r.num_bol).includes(q) ||
          r.columna.toLowerCase().includes(q) ||
          r.celda_excel.toLowerCase().includes(q) ||
          r.valor_original.toLowerCase().includes(q) ||
          r.motivo.toLowerCase().includes(q)
        );
      })
    : [];

  return (
    <div className="section-stack">
      <div className="card">
        <div className="card-header" style={{ marginBottom: 0 }}>
          <div>
            <span className="badge badge-ok" style={{ marginBottom: 6 }}>
              <CheckCircle2 size={13} /> Trazabilidad y Datos Limpios SQLite
            </span>
            <h2 className="card-title" style={{ fontSize: "1.24rem" }}>
              <FileSpreadsheet size={20} /> Explorador de Boletas y Auditoría de Limpieza
            </h2>
            <p className="card-subtitle">
              Consulta las 122 boletas decodificadas y las 39 celdas depuradas desde el Excel original.
            </p>
          </div>
          <div className="segmented">
            <button type="button" className={subTab === "boletas" ? "active" : ""} onClick={() => setSubTab("boletas")}>
              Boletas Decodificadas (122)
            </button>
            <button type="button" className={subTab === "auditoria" ? "active" : ""} onClick={() => setSubTab("auditoria")}>
              Auditoría de Limpieza (39)
            </button>
          </div>
        </div>
      </div>

      {subTab === "boletas" && (
        <>
          <div className="controls-bar">
            <div className="field">
              <label htmlFor="bol-sexo">Sexo</label>
              <select
                id="bol-sexo"
                className="select"
                value={sexo}
                onChange={(e) => {
                  setOffset(0);
                  setSexo(e.target.value);
                }}
              >
                <option value="">Todos</option>
                <option value="Femenino">Femenino</option>
                <option value="Masculino">Masculino</option>
              </select>
            </div>
            <div className="field" style={{ minWidth: 110 }}>
              <label htmlFor="bol-emin">Edad mín.</label>
              <input
                id="bol-emin"
                type="number"
                className="input"
                value={edadMin}
                onChange={(e) => {
                  setOffset(0);
                  setEdadMin(e.target.value);
                }}
              />
            </div>
            <div className="field" style={{ minWidth: 110 }}>
              <label htmlFor="bol-emax">Edad máx.</label>
              <input
                id="bol-emax"
                type="number"
                className="input"
                value={edadMax}
                onChange={(e) => {
                  setOffset(0);
                  setEdadMax(e.target.value);
                }}
              />
            </div>
          </div>

          {loading && <div className="loading-box">Cargando boletas...</div>}
          {error && <div className="error-box">{error}</div>}

          {boletasData && !loading && !error && (
            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">
                    Mostrando {boletasData.boletas.length} de {boletasData.total_filtradas} boletas
                  </h3>
                  <p className="card-subtitle">Haz clic en &ldquo;Ver detalle&rdquo; para inspeccionar las 15 respuestas completas.</p>
                </div>
                <div style={{ display: "flex", gap: 8 }}>
                  <button
                    type="button"
                    className="btn btn-sm"
                    disabled={offset === 0}
                    onClick={() => setOffset((o) => Math.max(0, o - limit))}
                  >
                    Anterior
                  </button>
                  <button
                    type="button"
                    className="btn btn-sm"
                    disabled={offset + limit >= boletasData.total_filtradas}
                    onClick={() => setOffset((o) => o + limit)}
                  >
                    Siguiente
                  </button>
                </div>
              </div>

              <div className="table-wrap">
                <table className="stats-table">
                  <thead>
                    <tr>
                      <th>Boleta</th>
                      <th className="num">Edad</th>
                      <th>Sexo</th>
                      <th>Nivel Educación</th>
                      <th>Acceso PC</th>
                      <th>Conocimiento</th>
                      <th>Tema de Interés</th>
                      <th>Acción</th>
                    </tr>
                  </thead>
                  <tbody>
                    {boletasData.boletas.map((b) => (
                      <tr key={b.num_bol}>
                        <td className="mono" style={{ fontWeight: 700 }}>#{b.num_bol}</td>
                        <td className="num">{b.respuestas["Edad"]}</td>
                        <td>{b.respuestas["Sexo"]}</td>
                        <td>{b.respuestas["Nivel de Educación"]}</td>
                        <td>{b.respuestas["Acceso a computadora"]}</td>
                        <td>{b.respuestas["Nivel de conocimiento sobre computadoras"]}</td>
                        <td>{b.respuestas["Tema de interés para aprender"]}</td>
                        <td>
                          <button type="button" className="btn btn-sm" onClick={() => abrirDetalle(b.num_bol)}>
                            <Eye size={13} /> Ver detalle
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}

      {subTab === "auditoria" && (
        <>
          {loading && <div className="loading-box">Cargando auditoría de limpieza...</div>}
          {error && <div className="error-box">{error}</div>}

          {auditoria && !loading && !error && (
            <>
              <div className="grid-3">
                <div className="kpi-card">
                  <span className="kpi-label">Total Celdas Limpiadas</span>
                  <span className="kpi-value">{auditoria.total_correcciones}</span>
                  <span className="kpi-foot">Sobre 1,952 celdas del Excel original</span>
                </div>
                <div className="kpi-card">
                  <span className="kpi-label">Por Motivo</span>
                  {Object.entries(auditoria.resumen_por_motivo).map(([m, c]) => (
                    <div key={m} style={{ fontSize: "0.82rem", display: "flex", justifyContent: "space-between", gap: 8 }}>
                      <span>{m}</span>
                      <strong className="mono">{c}</strong>
                    </div>
                  ))}
                </div>
                <div className="kpi-card">
                  <span className="kpi-label">Columnas Depuradas</span>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 4 }}>
                    {Object.entries(auditoria.resumen_por_columna).map(([col, c]) => (
                      <span key={col} className="badge badge-caso1 mono">
                        {col}: {c}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="card">
                <div className="card-header">
                  <div>
                    <h3 className="card-title">
                      <ClipboardCheck size={18} /> Registro Completo de Limpieza (ETL)
                    </h3>
                  </div>
                  <div className="field" style={{ minWidth: 240 }}>
                    <div style={{ position: "relative", display: "flex", alignItems: "center" }}>
                      <Search size={15} style={{ position: "absolute", left: 10, color: "var(--text-muted)" }} />
                      <input
                        className="input"
                        style={{ paddingLeft: 32, width: "100%" }}
                        placeholder="Buscar boleta, columna o celda..."
                        value={busquedaAudit}
                        onChange={(e) => setBusquedaAudit(e.target.value)}
                      />
                    </div>
                  </div>
                </div>

                <div className="table-wrap">
                  <table className="stats-table">
                    <thead>
                      <tr>
                        <th>Boleta</th>
                        <th>Columna</th>
                        <th>Celda Excel</th>
                        <th>Valor Original</th>
                        <th>Valor Limpio</th>
                        <th>Motivo</th>
                      </tr>
                    </thead>
                    <tbody>
                      {registrosFiltrados.map((r) => (
                        <tr key={r.id}>
                          <td className="mono">#{r.num_bol}</td>
                          <td className="mono">{r.columna}</td>
                          <td className="mono">{r.celda_excel}</td>
                          <td><span className="badge badge-danger mono">{r.valor_original}</span></td>
                          <td><span className="badge badge-ok mono">{r.valor_limpio}</span></td>
                          <td>{r.motivo}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </>
      )}

      {/* Modal de detalle de boleta */}
      {detalle && (
        <div className="modal-backdrop" onClick={() => setDetalle(null)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="card-header">
              <div>
                <h3 className="card-title">Boleta de Encuesta #{detalle.num_bol}</h3>
                <p className="card-subtitle">Respuestas decodificadas con nombres y etiquetas reales.</p>
              </div>
              <button type="button" className="btn btn-sm" onClick={() => setDetalle(null)}>
                <X size={15} /> Cerrar
              </button>
            </div>

            {detalle.correcciones_aplicadas.length > 0 && (
              <div className="didactic-box gold" style={{ marginBottom: 14 }}>
                <strong>Correcciones aplicadas en limpieza:</strong>
                <ul style={{ margin: "6px 0 0 18px", padding: 0 }}>
                  {detalle.correcciones_aplicadas.map((c) => (
                    <li key={c.id}>
                      Celda <code>{c.celda_excel}</code> ({c.columna}): <code>{c.valor_original}</code> → <code>{c.valor_limpio}</code> ({c.motivo})
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div className="table-wrap">
              <table className="stats-table">
                <thead>
                  <tr>
                    <th>Variable</th>
                    <th>Respuesta Registrada</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(detalle.respuestas).map(([variable, val]) => (
                    <tr key={variable}>
                      <td style={{ fontWeight: 700 }}>{variable}</td>
                      <td>{variable === "Edad" ? `${val} años` : val}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
