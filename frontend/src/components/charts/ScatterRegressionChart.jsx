import React, { useState } from "react";

/** Diagrama de dispersión con recta de regresión Y = a + bX y predicción opcional. */
export default function ScatterRegressionChart({
  puntos = [],
  recta = [],
  prediccion = null,
  nombreX = "X",
  nombreY = "Y",
}) {
  const [hoverIdx, setHoverIdx] = useState(null);
  if (!puntos.length) return null;

  const width = 660;
  const height = 340;
  const pad = { top: 24, right: 28, bottom: 52, left: 60 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const allX = [
    ...puntos.map((p) => p.x),
    ...(recta.map((r) => r.x)),
    ...(prediccion ? [prediccion.x] : []),
  ];
  const allY = [
    ...puntos.map((p) => p.y),
    ...(recta.map((r) => r.y)),
    ...(prediccion ? [prediccion.y_estimado] : []),
  ];

  const minX = Math.min(...allX);
  const maxX = Math.max(...allX);
  const minY = Math.min(...allY);
  const maxY = Math.max(...allY);

  const padX = Math.max(1, (maxX - minX) * 0.08);
  const padY = Math.max(1, (maxY - minY) * 0.12);
  const x0 = minX - padX;
  const x1 = maxX + padX;
  const y0 = minY - padY;
  const y1 = maxY + padY;

  const xScale = (x) => pad.left + ((x - x0) / Math.max(1e-6, x1 - x0)) * plotW;
  const yScale = (y) => pad.top + plotH - ((y - y0) / Math.max(1e-6, y1 - y0)) * plotH;

  return (
    <div className="chart-box">
      <svg viewBox={`0 0 ${width} ${height}`} width="100%" role="img" aria-label="Diagrama de dispersión y regresión lineal">
        {[0, 0.25, 0.5, 0.75, 1].map((f, i) => {
          const yVal = y0 + (y1 - y0) * f;
          const yPx = yScale(yVal);
          return (
            <g key={i}>
              <line x1={pad.left} y1={yPx} x2={width - pad.right} y2={yPx} stroke="var(--border-color)" strokeDasharray="3 3" />
              <text x={pad.left - 8} y={yPx + 4} textAnchor="end" fontSize="11" fill="var(--text-muted)">
                {yVal.toFixed(1)}
              </text>
            </g>
          );
        })}

        {recta.length === 2 && (
          <line
            x1={xScale(recta[0].x)}
            y1={yScale(recta[0].y)}
            x2={xScale(recta[1].x)}
            y2={yScale(recta[1].y)}
            stroke="#b42334"
            strokeWidth="2.6"
          />
        )}

        {puntos.map((p, idx) => (
          <circle
            key={idx}
            cx={xScale(p.x)}
            cy={yScale(p.y)}
            r={hoverIdx === idx ? 6.5 : 4.5}
            fill="#1f5fd1"
            fillOpacity="0.82"
            stroke="#ffffff"
            strokeWidth="1.2"
            style={{ cursor: "pointer" }}
            onMouseEnter={() => setHoverIdx(idx)}
            onMouseLeave={() => setHoverIdx(null)}
          />
        ))}

        {prediccion && (
          <g>
            <circle
              cx={xScale(prediccion.x)}
              cy={yScale(prediccion.y_estimado)}
              r="7.5"
              fill="#0e8a5c"
              stroke="#ffffff"
              strokeWidth="2"
            />
            <text
              x={xScale(prediccion.x)}
              y={yScale(prediccion.y_estimado) - 12}
              textAnchor="middle"
              fontSize="11"
              fontWeight="700"
              fill="#0e8a5c"
            >
              Ŷ={prediccion.y_estimado.toFixed(2)}
            </text>
          </g>
        )}

        <line x1={pad.left} y1={pad.top + plotH} x2={width - pad.right} y2={pad.top + plotH} stroke="var(--text-secondary)" strokeWidth="1.5" />
        <line x1={pad.left} y1={pad.top} x2={pad.left} y2={pad.top + plotH} stroke="var(--text-secondary)" strokeWidth="1.5" />

        {[0, 0.25, 0.5, 0.75, 1].map((f, i) => {
          const xVal = x0 + (x1 - x0) * f;
          return (
            <text key={i} x={xScale(xVal)} y={pad.top + plotH + 18} textAnchor="middle" fontSize="11" fill="var(--text-secondary)">
              {xVal.toFixed(1)}
            </text>
          );
        })}

        <text x={pad.left + plotW / 2} y={height - 8} textAnchor="middle" fontSize="12" fontWeight="700" fill="var(--text-secondary)">
          {nombreX}
        </text>
      </svg>

      {hoverIdx !== null && puntos[hoverIdx] && (
        <div className="chart-tooltip" style={{ top: 12, right: 12 }}>
          <div><strong>Punto #{hoverIdx + 1}</strong></div>
          <div>{nombreX}: {puntos[hoverIdx].x}</div>
          <div>{nombreY} obs.: {puntos[hoverIdx].y}</div>
          <div>Ŷ estimado: {puntos[hoverIdx].y_estimado.toFixed(3)}</div>
          <div>Residuo (e): {puntos[hoverIdx].residuo.toFixed(3)}</div>
        </div>
      )}
    </div>
  );
}
