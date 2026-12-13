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

/** Diagrama de barras horizontal o vertical para variables cualitativas (Caso 1). */
export default function BarChartCaso1({ data = [], categoriasModales = [] }) {
  const [hoverIdx, setHoverIdx] = useState(null);
  if (!data.length) return null;

  const width = 560;
  const rowH = 38;
  const pad = { top: 18, right: 94, bottom: 26, left: 175 };
  const plotW = width - pad.left - pad.right;
  const height = pad.top + pad.bottom + data.length * rowH;

  const maxNi = Math.max(...data.map((d) => d.ni), 1);

  return (
    <div className="chart-box">
      <svg viewBox={`0 0 ${width} ${height}`} width="100%" role="img" aria-label="Diagrama de barras Caso 1">
        {data.map((item, idx) => {
          const y = pad.top + idx * rowH + 6;
          const barH = rowH - 12;
          const barW = (item.ni / maxNi) * plotW;
          const isModal = categoriasModales.includes(item.categoria);
          const color = isModal ? "#0e8a5c" : PALETTE[idx % PALETTE.length];
          const label =
            item.categoria.length > 24 ? `${item.categoria.slice(0, 22)}…` : item.categoria;

          return (
            <g
              key={item.categoria}
              onMouseEnter={() => setHoverIdx(idx)}
              onMouseLeave={() => setHoverIdx(null)}
              style={{ cursor: "pointer" }}
            >
              <text
                x={pad.left - 10}
                y={y + barH / 2 + 4}
                textAnchor="end"
                fontSize="12"
                fontWeight={isModal ? "700" : "500"}
                fill="var(--text-primary)"
              >
                {label}
              </text>
              <rect
                x={pad.left}
                y={y}
                width={plotW}
                height={barH}
                rx="6"
                fill="var(--bg-muted)"
              />
              <rect
                x={pad.left}
                y={y}
                width={Math.max(item.ni > 0 ? 4 : 0, barW)}
                height={barH}
                rx="6"
                fill={color}
                fillOpacity={hoverIdx === idx ? 1 : 0.88}
              />
              <text
                x={pad.left + Math.max(barW, 4) + 8}
                y={y + barH / 2 + 4}
                fontSize="11.5"
                fontWeight="700"
                fill="var(--text-primary)"
              >
                {item.ni} ({item.porcentaje.toFixed(1)}%)
              </text>
            </g>
          );
        })}
      </svg>

      {hoverIdx !== null && data[hoverIdx] && (
        <div className="chart-tooltip" style={{ top: 10, right: 10 }}>
          <div><strong>{data[hoverIdx].categoria}</strong></div>
          <div>Frecuencia absoluta (nᵢ): {data[hoverIdx].ni}</div>
          <div>Porcentaje (fᵢ%): {data[hoverIdx].porcentaje.toFixed(2)}%</div>
        </div>
      )}
    </div>
  );
}
