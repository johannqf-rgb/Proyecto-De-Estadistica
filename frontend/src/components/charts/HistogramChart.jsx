import React, { useState } from "react";

/**
 * Histograma estadístico real (barras contiguas sin separación entre intervalos)
 * con Polígono de Frecuencias opcional y líneas de tendencia central.
 */
export default function HistogramChart({
  data = [],
  modo = "ni",
  mostrarPoligono = true,
  medias = null,
}) {
  const [hoverIdx, setHoverIdx] = useState(null);

  if (!data.length) return null;

  const width = 680;
  const height = 330;
  const pad = { top: 26, right: 26, bottom: 52, left: 56 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const minX = data[0].limite_inferior;
  const maxX = data[data.length - 1].limite_superior;
  const spanX = Math.max(1, maxX - minX);

  const values = data.map((d) => (modo === "porcentaje" ? d.porcentaje : d.ni));
  const rawMaxY = Math.max(...values, 1);
  const maxY = modo === "porcentaje" ? Math.min(100, Math.ceil(rawMaxY / 10) * 10 || 10) : Math.ceil(rawMaxY * 1.12);

  const xScale = (x) => pad.left + ((x - minX) / spanX) * plotW;
  const yScale = (y) => pad.top + plotH - (y / maxY) * plotH;

  const ticksY = 5;
  const boundaries = [data[0].limite_inferior, ...data.map((d) => d.limite_superior)];

  const polygonPoints = data
    .map((d, idx) => `${xScale(d.marca_clase_xi)},${yScale(values[idx])}`)
    .join(" ");

  const refLines = medias
    ? [
        { label: "Mo", val: medias.moda, color: "#0e8a5c" },
        { label: "Me", val: medias.mediana, color: "#c9820a" },
        { label: "X̄", val: medias.media_aritmetica, color: "#b42334" },
      ].filter((r) => r.val >= minX && r.val <= maxX)
    : [];

  return (
    <div className="chart-box">
      <svg viewBox={`0 0 ${width} ${height}`} width="100%" role="img" aria-label="Histograma de edades">
        {/* Grid Y */}
        {Array.from({ length: ticksY + 1 }).map((_, idx) => {
          const val = (maxY / ticksY) * idx;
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

        {/* Contiguous Histogram Bars */}
        {data.map((d, idx) => {
          const x1 = xScale(d.limite_inferior);
          const x2 = xScale(d.limite_superior);
          const barW = Math.max(2, x2 - x1);
          const val = values[idx];
          const y = yScale(val);
          const barH = Math.max(0, pad.top + plotH - y);
          const isHover = hoverIdx === idx;
          return (
            <g
              key={d.clase}
              onMouseEnter={() => setHoverIdx(idx)}
              onMouseLeave={() => setHoverIdx(null)}
              style={{ cursor: "pointer" }}
            >
              <rect
                x={x1}
                y={y}
                width={barW}
                height={barH}
                fill={isHover ? "#164ab0" : "#2563eb"}
                fillOpacity={isHover ? 0.92 : 0.78}
                stroke="var(--bg-surface)"
                strokeWidth="1.5"
              />
              {val > 0 && (
                <text
                  x={x1 + barW / 2}
                  y={Math.max(pad.top + 12, y - 6)}
                  textAnchor="middle"
                  fontSize="11"
                  fontWeight="700"
                  fill="var(--text-primary)"
                >
                  {modo === "porcentaje" ? `${val.toFixed(1)}%` : val}
                </text>
              )}
            </g>
          );
        })}

        {/* Frequency Polygon */}
        {mostrarPoligono && data.length > 1 && (
          <g>
            <polyline
              fill="none"
              stroke="#d97706"
              strokeWidth="2.5"
              points={polygonPoints}
            />
            {data.map((d, idx) => (
              <circle
                key={`poly-${d.clase}`}
                cx={xScale(d.marca_clase_xi)}
                cy={yScale(values[idx])}
                r="4"
                fill="#d97706"
                stroke="#ffffff"
                strokeWidth="1.5"
              />
            ))}
          </g>
        )}

        {/* Reference lines for X̄, Me, Mo */}
        {refLines.map((ref, idx) => {
          const rx = xScale(ref.val);
          return (
            <g key={ref.label}>
              <line
                x1={rx}
                y1={pad.top}
                x2={rx}
                y2={pad.top + plotH}
                stroke={ref.color}
                strokeWidth="1.8"
                strokeDasharray="5 4"
              />
              <text
                x={rx + 4}
                y={pad.top + 12 + idx * 14}
                fontSize="10.5"
                fontWeight="700"
                fill={ref.color}
              >
                {ref.label}={ref.val.toFixed(1)}
              </text>
            </g>
          );
        })}

        {/* Axes */}
        <line x1={pad.left} y1={pad.top + plotH} x2={width - pad.right} y2={pad.top + plotH} stroke="var(--text-secondary)" strokeWidth="1.5" />
        <line x1={pad.left} y1={pad.top} x2={pad.left} y2={pad.top + plotH} stroke="var(--text-secondary)" strokeWidth="1.5" />

        {/* Boundary X ticks */}
        {boundaries.map((b, i) => (
          <g key={`${b}-${i}`}>
            <line x1={xScale(b)} y1={pad.top + plotH} x2={xScale(b)} y2={pad.top + plotH + 5} stroke="var(--text-secondary)" />
            <text x={xScale(b)} y={pad.top + plotH + 19} textAnchor="middle" fontSize="11" fill="var(--text-secondary)">
              {b}
            </text>
          </g>
        ))}

        <text x={pad.left + plotW / 2} y={height - 8} textAnchor="middle" fontSize="12" fontWeight="700" fill="var(--text-secondary)">
          Edad (años) — Límites reales de clase
        </text>
      </svg>

      {hoverIdx !== null && data[hoverIdx] && (
        <div className="chart-tooltip" style={{ top: 14, right: 14 }}>
          <div><strong>Intervalo {data[hoverIdx].etiqueta_intervalo}</strong></div>
          <div>Marca de clase (xᵢ): {data[hoverIdx].marca_clase_xi}</div>
          <div>Frecuencia (nᵢ): {data[hoverIdx].ni}</div>
          <div>Porcentaje (fᵢ%): {data[hoverIdx].porcentaje.toFixed(2)}%</div>
        </div>
      )}
    </div>
  );
}
