/** Cliente HTTP para consumir la API estadística de FastAPI (vía proxy /api). */

const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

function buildQuery(params = {}) {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      sp.set(key, String(value));
    }
  });
  const qs = sp.toString();
  return qs ? `?${qs}` : "";
}

async function requestJson(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let detail = `Error HTTP ${response.status}`;
    try {
      const payload = await response.json();
      if (payload?.detail) {
        detail = typeof payload.detail === "string"
          ? payload.detail
          : JSON.stringify(payload.detail);
      }
    } catch {
      // Ignore JSON parsing failure on non-JSON error responses
    }
    throw new Error(detail);
  }
  return response.json();
}

export function fetchSalud() {
  return requestJson("/salud");
}

export function fetchResumen() {
  return requestJson("/resumen");
}

export function fetchPreguntas() {
  return requestJson("/preguntas");
}

export function fetchAnalisisPregunta(codigo, params = {}) {
  return requestJson(`/analisis/pregunta/${encodeURIComponent(codigo)}${buildQuery(params)}`);
}

export function fetchCuantilCaso3(params = {}) {
  return requestJson(`/analisis/caso3/p1/cuantil${buildQuery(params)}`);
}

export function fetchCruce(params = {}) {
  return requestJson(`/analisis/cruce${buildQuery(params)}`);
}

export function fetchRegresionEjemplo() {
  return requestJson("/analisis/regresion-correlacion/ejemplo");
}

export function calcularRegresion(payload) {
  return requestJson("/analisis/regresion-correlacion", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchEncuestas(params = {}) {
  return requestJson(`/encuestas${buildQuery(params)}`);
}

export function fetchEncuestaDetalle(numBol) {
  return requestJson(`/encuestas/${encodeURIComponent(numBol)}`);
}

export function fetchAuditoriaLimpieza() {
  return requestJson("/auditoria/limpieza");
}
