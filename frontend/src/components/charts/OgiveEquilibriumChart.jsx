import React, { useState } from "react";

/**
 * Ojiva "menor que", Ojiva "mayor que" y Punto de Equilibrio (intersección = Mediana)
 * graficadas sobre una escala continua lineal en X.
 */
export default function OgiveEquilibriumChart({
  ojivaMenor = [],
  ojivaMayor = [],
  puntoEquilibrio = null,
  vista = "ambas",
  modo = "ni",
}) {
  const [hoverPoint, setHoverPoint] = useState(null);

  if (!ojivaMenor.length) return null;

  const width = 680;
  const height = 340;
  const pad = { top: 28, right: 30, bottom: 54, left: 58 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const minX = ojivaMenor[0].limite_x;
  const maxX = ojivaMenor[ojivaMenor.length - 1].limite_x;
  const spanX = Math.max(1, maxX - minX);

  const totalN = Math.max(...ojivaMenor.map((p) => p.y_ni), 1);
  const maxY = modo === "porcentaje" ? 100 : totalN;

  const xScale = (x) => pad.left + ((x - minX) / spanX) * plotW;
  const yVal = (pt) => (modo === "porcentaje" ? pt.y_porcentaje : pt.y_ni);
  const yScale = (y) => pad.top + plotH - (y / maxY) * plotH;

  const menorCoords = ojivaMenor.map((p) => `${xScale(p.limite_x)},${yScale(yVal(p))}`).join(" ");
  const mayorCoords = ojivaMayor.map((p) => `${xScale(p.limite_x)},${yScale(yVal(p))}`).join(" ");

  const eqX = puntoEquilibrio ? xScale(puntoEquilibrio.x) : null;
  const eqY = puntoEquilibrio
    ? yScale(modo === "porcentaje" ? puntoEquilibrio.y_porcentaje : puntoEquilibrio.y_ni)
    : null;

  return (
    <div className="chart-box">
      <svg viewBox={`0 0 ${width} ${height}`} width="100%" role="img" aria-label="Ojivas y Punto de Equilibrio">
        {[0, 0.25, 0.5, 0.75, 1].map((frac, idx) => {
          const val = maxY * frac;
          const y = yScale(val);
          return (
            <g key={idx}>
              <line x1={pad.left} y1={y} x2={width - pad.right} y2={y} stroke="var(--border-color)" strokeDasharray="3 3" />
              <text x={pad.left - 8} y={y + 4} textAnchor="end" fontSize="11" fill="var(--text-muted)">
                {modo === "porcentaje" ? `${val.toFixed(0)}%` : Math.round(val)}
              </text>
            </g>
          );
        })}

        {/* Ojiva Menor Que */}
        {(vista === "ambas" || vista === "menor") && (
          <g>
            <polyline fill="none" stroke="#2563eb" strokeWidth="2.8" points={menorCoords} />
            {ojivaMenor.map((p, i) => (
              <circle
                key={`men-${i}`}
                cx={xScale(p.limite_x)}
                cy={yScale(yVal(p))}
                r="4.5"
                fill="#2563eb"
                stroke="#ffffff"
                strokeWidth="1.5"
                style={{ cursor: "pointer" }}
                onMouseEnter={() => setHoverPoint({ serie: 'Ojiva "menor que" (Nᵢ)', ...p })}
                onMouseLeave={() => setHoverPoint(null)}
              />
            ))}
          </g>
        )}

        {/* Ojiva Mayor Que */}
        {(vista === "ambas" || vista === "mayor") && (
          <g>
            <polyline fill="none" stroke="#b42334" strokeWidth="2.8" points={mayorCoords} />
            {ojivaMayor.map((p, i) => (
              <circle
                key={`may-${i}`}
                cx={xScale(p.limite_x)}
                cy={yScale(yVal(p))}
                r="4.5"
                fill="#b42334"
                stroke="#ffffff"
                strokeWidth="1.5"
                style={{ cursor: "pointer" }}
                onMouseEnter={() => setHoverPoint({ serie: 'Ojiva "mayor que" (Nᵢ*)', ...p })}
                onMouseLeave={() => setHoverPoint(null)}
              />
            ))}
          </g>
        )}

        {/* Equilibrium Point */}
        {vista === "ambas" && puntoEquilibrio && eqX !== null && eqY !== null && (
          <g>
            <line x1={eqX} y1={eqY} x2={eqX} y2={pad.top + plotH} stroke="#0e8a5c" strokeWidth="1.8" strokeDasharray="5 4" />
            <line x1={pad.left} y1={eqY} x2={eqX} y2={eqY} stroke="#0e8a5c" strokeWidth="1.8" strokeDasharray="5 4" />
            <circle cx={eqX} cy={eqY} r="7" fill="#0e8a5c" stroke="#ffffff" strokeWidth="2.2" />
            <rect
              x={Math.min(width - 210, eqX + 12)}
              y={Math.max(pad.top + 4, eqY - 34)}
              width="186"
              height="30"
              rx="7"
              fill="#0e8a5c"
            />
            <text
              x={Math.min(width - 210, eqX + 12) + 9}
              y={Math.max(pad.top + 4, eqY - 34) + 19}
              fontSize="11.5"
              fontWeight="700"
              fill="#ffffff"
            >
              Equilibrio = Me ({puntoEquilibrio.x.toFixed(2)} años)
            </text>
          </g>
        )}

        {/* Axes */}
        <line x1={pad.left} y1={pad.top + plotH} x2={width - pad.right} y2={pad.top + plotH} stroke="var(--text-secondary)" strokeWidth="1.5" />
        <line x1={pad.left} y1={pad.top} x2={pad.left} y2={pad.top + plotH} stroke="var(--text-secondary)" strokeWidth="1.5" />

        {ojivaMenor.map((p, idx) => (
          <g key={`tick-${idx}`}>
            <line x1={xScale(p.limite_x)} y1={pad.top + plotH} x2={xScale(p.limite_x)} y2={pad.top + plotH + 5} stroke="var(--text-secondary)" />
            <text x={xScale(p.limite_x)} y={pad.top + plotH + 19} textAnchor="middle" fontSize="11" fill="var(--text-secondary)">
              {p.limite_x}
            </text>
          </g>
        ))}

        <text x={pad.left + plotW / 2} y={height - 8} textAnchor="middle" fontSize="12" fontWeight="700" fill="var(--text-secondary)">
          Edad (años) — Fronteras de clase
        </text>
      </svg>

      <div style={{ display: "flex", flexWrap: "wrap", gap: 14, marginTop: 8, fontSize: "0.82rem" }}>
        {(vista === "ambas" || vista === "menor") && (
          <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
            <span className="legend-dot" style={{ background: "#2563eb" }} />
            Ojiva &ldquo;menor que&rdquo; (Nᵢ)
          </span>
        )}
        {(vista === "ambas" || vista === "mayor") && (
          <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
            <span className="legend-dot" style={{ background: "#b42334" }} />
            Ojiva &ldquo;mayor que&rdquo; (Nᵢ*)
          </span>
        )}
        {vista === "ambas" && puntoEquilibrio && (
          <span style={{ display: "inline-flex", alignItems: "center", gap: 6, color: "var(--accent-emerald)", fontWeight: 700 }}>
            <span className="legend-dot" style={{ background: "#0e8a5c", borderRadius: "999px" }} />
            Punto de equilibrio: x = {puntoEquilibrio.x.toFixed(2)} años, y = {puntoEquilibrio.y_ni} ({puntoEquilibrio.y_porcentaje}%)
          </span>
        )}
      </div>

      {hoverPoint && (
        <div className="chart-tooltip" style={{ top: 14, right: 14 }}>
          <div><strong>{hoverPoint.serie}</strong></div>
          <div>Edad límite: {hoverPoint.limite_x} años</div>
          <div>Acumulado: {hoverPoint.y_ni} ({hoverPoint.y_porcentaje.toFixed(2)}%)</div>
        </div>
      )}
    </div>
  );
}
