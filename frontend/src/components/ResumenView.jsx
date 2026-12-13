import React from "react";
import { ArrowRight, BookOpen, CheckCircle2, Database, Layers, ShieldCheck, Sparkles } from "lucide-react";

export default function ResumenView({
  resumen,
  preguntas = [],
  modoDidactico,
  onSelectPregunta,
  onNavigate,
}) {
  if (!resumen) return null;

  const { encuesta, edad_resumen, hallazgos_clave, auditoria_limpieza } = resumen;

  return (
    <div className="section-stack">
      {/* Banner principal */}
      <div className="card" style={{ background: "linear-gradient(135deg, var(--umsa-blue-soft) 0%, var(--bg-surface) 70%)" }}>
        <div className="card-header" style={{ marginBottom: 8 }}>
          <div>
            <span className="badge badge-caso1" style={{ marginBottom: 8 }}>
              <Sparkles size={13} /> Estudio Estadístico Descriptivo e Inferencial
            </span>
            <h2 style={{ margin: "4px 0 4px", fontSize: "1.35rem", fontWeight: 800 }}>
              {encuesta.titulo}
            </h2>
            <p className="card-subtitle" style={{ fontSize: "0.92rem" }}>
              {encuesta.institucion} · {encuesta.ciudad}
            </p>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button type="button" className="btn btn-primary" onClick={() => onNavigate("caso3")}>
              Explorar Caso 3 (Edad) <ArrowRight size={15} />
            </button>
            <button type="button" className="btn" onClick={() => onNavigate("caso1")}>
              Explorar Caso 1 (P2–P15)
            </button>
          </div>
        </div>
      </div>

      {/* KPIs */}
      <div className="grid-4">
        <div className="kpi-card">
          <span className="kpi-label">Boletas Encuestadas</span>
          <span className="kpi-value">{encuesta.total_boletas}</span>
          <span className="kpi-foot">Muestra completa n = {encuesta.total_boletas} boletas</span>
        </div>
        <div className="kpi-card">
          <span className="kpi-label">Variables del Cuestionario</span>
          <span className="kpi-value">{resumen.total_preguntas}</span>
          <span className="kpi-foot">
            {resumen.preguntas_caso_3} Caso 3 (Edad) · {resumen.preguntas_caso_1} Caso 1 (Cualitativas)
          </span>
        </div>
        <div className="kpi-card">
          <span className="kpi-label">Edad Promedio / Mediana</span>
          <span className="kpi-value">{edad_resumen.media_aritmetica.toFixed(2)} años</span>
          <span className="kpi-foot">
            Me = {edad_resumen.mediana.toFixed(2)} · Rango [{edad_resumen.minimo}–{edad_resumen.maximo}]
          </span>
        </div>
        <div className="kpi-card">
          <span className="kpi-label">Calidad de Datos SQLite</span>
          <span className="kpi-value">{auditoria_limpieza.total_celdas_corregidas}</span>
          <span className="kpi-foot" style={{ color: "var(--accent-emerald)", fontWeight: 600 }}>
            <CheckCircle2 size={13} style={{ verticalAlign: "middle", marginRight: 4 }} />
            {auditoria_limpieza.estado}
          </span>
        </div>
      </div>

      {/* Guía didáctica Caso 1 vs Caso 3 */}
      {modoDidactico && (
        <div className="grid-2">
          <div className="didactic-box">
            <div style={{ fontWeight: 800, marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
              <BookOpen size={16} /> ¿Qué exige la metodología para el Caso 1 (P-2 a P-15)?
            </div>
            <p style={{ margin: "4px 0" }}>
              Aplica a <strong>variables cualitativas</strong> (Sexo, Estado Civil, Nivel Educativo, etc.). Los códigos internos (<code>a, b, c...</code>) solo cuentan frecuencias; las tablas y gráficos muestran siempre los <strong>nombres reales</strong>.
            </p>
            <ul style={{ margin: "6px 0 0 18px", padding: 0 }}>
              <li>Tabla de frecuencias: Categoría, <code>nᵢ</code>, <code>fᵢ</code> y <code>fᵢ%</code>.</li>
              <li>Medida permitida: <strong>únicamente la Moda (M₀)</strong> + interpretación.</li>
              <li>Gráficos: Diagrama de barras y Diagrama circular.</li>
            </ul>
          </div>

          <div className="didactic-box emerald">
            <div style={{ fontWeight: 800, marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
              <Layers size={16} /> ¿Qué exige la metodología para el Caso 3 (P-1 Edad)?
            </div>
            <p style={{ margin: "4px 0" }}>
              Aplica a <strong>variables cuantitativas agrupadas en intervalos</strong> usando Recorrido (<code>R</code>), Sturges (<code>m</code>) y Ancho de clase (<code>C</code>).
            </p>
            <ul style={{ margin: "6px 0 0 18px", padding: 0 }}>
              <li>Medidas completas: Media aritmética, Mediana, Moda, Geométrica, Armónica, Cuadrática, Q/D/P, Varianza, Desviación estándar y Desviación media.</li>
              <li>Gráficos: Histograma, Ojiva menor que, Ojiva mayor que y Punto de Equilibrio. <strong>Prohibido el diagrama circular.</strong></li>
            </ul>
          </div>
        </div>
      )}

      {/* Mapa interactivo de las 15 preguntas */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">
              <Database size={18} /> Mapa Interactivo de las 15 Variables del Cuestionario
            </h3>
            <p className="card-subtitle">
              Haz clic en cualquier variable para abrir inmediatamente su análisis estadístico completo.
            </p>
          </div>
        </div>

        <div className="question-chip-grid">
          {preguntas.map((q) => (
            <button
              key={q.codigo}
              type="button"
              className="question-chip"
              onClick={() => onSelectPregunta(q)}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                <span className="mono" style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)" }}>
                  Pregunta {q.orden}
                </span>
                <span className={`badge ${q.caso === "caso_3" ? "badge-caso3" : "badge-caso1"}`}>
                  {q.caso === "caso_3" ? "Caso 3 · Agrupada" : "Caso 1 · Cualitativa"}
                </span>
              </div>
              <div style={{ fontWeight: 700, fontSize: "0.95rem", color: "var(--text-primary)" }}>
                {q.nombre_variable}
              </div>
              <div style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>{q.enunciado}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Hallazgos clave */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">
              <ShieldCheck size={18} /> Hallazgos Clave por Variable (Modas e Interpretaciones)
            </h3>
            <p className="card-subtitle">
              Síntesis automática generada a partir de las 122 boletas limpias en SQLite.
            </p>
          </div>
        </div>

        <div className="grid-2">
          {hallazgos_clave.map((h) => (
            <div key={h.codigo} className="measure-item" style={{ padding: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", gap: 8, alignItems: "center" }}>
                <span style={{ fontWeight: 700, color: "var(--umsa-blue)" }}>{h.variable}</span>
                <span className="badge badge-ok">
                  {h.frecuencia_maxima} ({h.porcentaje.toFixed(1)}%)
                </span>
              </div>
              <div style={{ fontWeight: 700, fontSize: "1rem", marginTop: 4 }}>
                Moda: {h.moda.join(", ")}
              </div>
              <p style={{ margin: "6px 0 0", fontSize: "0.84rem", color: "var(--text-secondary)" }}>
                {h.interpretacion}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
