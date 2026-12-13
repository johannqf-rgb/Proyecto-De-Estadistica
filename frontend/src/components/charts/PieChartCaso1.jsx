import React, { useState } from "react";

const PALETTE = [
  "#1f5fd1",
  "#0e8a5c",
  "#d97706",
  "#7c3aed",
  "#db2777",
  "#0891b2",
  "#dc2626",
  "#4f46e5",
];

function polarToCartesian(cx, cy, r, angleDeg) {
  const rad = ((angleDeg - 90) * Math.PI) / 180.0;
  return {
    x: cx + r * Math.cos(rad),
    y: cy + r * Math.sin(rad),
  };
}

function describeArcSlice(cx, cy, r, startAngle, endAngle) {
  const start = polarToCartesian(cx, cy, r, endAngle);
  const end = polarToCartesian(cx, cy, r, startAngle);
  const largeArc = endAngle - startAngle <= 180 ? "0" : "1";
  return `M ${cx} ${cy} L ${start.x} ${start.y} A ${r} ${r} 0 ${largeArc} 0 ${end.x} ${end.y} Z`;
}

/** Diagrama circular (torta) permitido únicamente en Caso 1. */
export default function PieChartCaso1({ data = [] }) {
  const [hoverIdx, setHoverIdx] = useState(null);
  const activeSlices = data.filter((d) => d.ni > 0);
  if (!activeSlices.length) return null;

  const totalNi = activeSlices.reduce((acc, s) => acc + s.ni, 0);
  let cursorAngle = 0;

  const slices = activeSlices.map((item, idx) => {
    const angle = item.angulo_grados || (item.ni / totalNi) * 360;
    const start = cursorAngle;
    const end = cursorAngle + angle;
    cursorAngle = end;
    return {
      ...item,
      start,
      end,
      color: PALETTE[idx % PALETTE.length],
    };
  });

  return (
    <div className="chart-box" style={{ display: "grid", gridTemplateColumns: "minmax(200px, 240px) 1fr", gap: 16, alignItems: "center" }}>
      <svg viewBox="0 0 240 240" width="100%" role="img" aria-label="Diagrama circular Caso 1">
        {slices.length === 1 ? (
          <circle cx="120" cy="120" r="98" fill={slices[0].color} />
        ) : (
          slices.map((s, idx) => (
            <path
              key={s.categoria}
              d={describeArcSlice(120, 120, hoverIdx === idx ? 104 : 98, s.start, s.end)}
              fill={s.color}
              stroke="var(--bg-surface)"
              strokeWidth="2"
              style={{ cursor: "pointer", transition: "all 0.15s ease" }}
              onMouseEnter={() => setHoverIdx(idx)}
              onMouseLeave={() => setHoverIdx(null)}
            />
          ))
        )}
        <circle cx="120" cy="120" r="42" fill="var(--bg-surface)" />
        <text x="120" y="116" textAnchor="middle" fontSize="11" fill="var(--text-muted)" fontWeight="700">
          Total
        </text>
        <text x="120" y="135" textAnchor="middle" fontSize="16" fill="var(--text-primary)" fontWeight="800">
          n = {totalNi}
        </text>
      </svg>

      <div className="legend-list">
        {slices.map((s, idx) => (
          <div
            key={s.categoria}
            className="legend-row"
            onMouseEnter={() => setHoverIdx(idx)}
            onMouseLeave={() => setHoverIdx(null)}
            style={{
              borderColor: hoverIdx === idx ? s.color : "var(--border-color)",
            }}
          >
            <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
              <span className="legend-dot" style={{ background: s.color }} />
              <span>{s.categoria}</span>
            </span>
            <span className="mono" style={{ fontSize: "0.79rem", fontWeight: 700 }}>
              {s.porcentaje.toFixed(1)}% ({s.angulo_grados.toFixed(1)}°)
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
