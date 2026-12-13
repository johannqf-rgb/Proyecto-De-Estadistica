import React, { useEffect, useState } from "react";
import {
  BarChart3,
  BookOpen,
  FileSpreadsheet,
  GitCompareArrows,
  GraduationCap,
  LayoutDashboard,
  Moon,
  PieChart,
  Sun,
  TrendingUp,
} from "lucide-react";
import { fetchPreguntas, fetchResumen, fetchSalud } from "./api/client";
import ResumenView from "./components/ResumenView";
import Caso3View from "./components/Caso3View";
import Caso1View from "./components/Caso1View";
import CruceView from "./components/CruceView";
import RegresionView from "./components/RegresionView";
import BoletasAuditoriaView from "./components/BoletasAuditoriaView";

const TABS = [
  { id: "resumen", label: "Resumen General", icon: LayoutDashboard },
  { id: "caso3", label: "Caso 3 · Edad (P-1)", icon: BarChart3 },
  { id: "caso1", label: "Caso 1 · Cualitativas (P2–P15)", icon: PieChart },
  { id: "cruce", label: "Cruce de Variables", icon: GitCompareArrows },
  { id: "regresion", label: "Regresión y Correlación", icon: TrendingUp },
  { id: "boletas", label: "Boletas y Auditoría", icon: FileSpreadsheet },
];

export default function App() {
  const [activeTab, setActiveTab] = useState("resumen");
  const [selectedCaso1Code, setSelectedCaso1Code] = useState("p2");
  const [modoDidactico, setModoDidactico] = useState(true);
  const [theme, setTheme] = useState("light");

  const [salud, setSalud] = useState(null);
  const [resumen, setResumen] = useState(null);
  const [preguntas, setPreguntas] = useState([]);
  const [loadingInit, setLoadingInit] = useState(true);
  const [initError, setInitError] = useState("");

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  useEffect(() => {
    let active = true;
    setLoadingInit(true);
    setInitError("");

    Promise.all([fetchSalud(), fetchResumen(), fetchPreguntas()])
      .then(([s, r, p]) => {
        if (!active) return;
        setSalud(s);
        setResumen(r);
        setPreguntas(p);
      })
      .catch((err) => {
        if (!active) return;
        setInitError(err.message);
      })
      .finally(() => {
        if (active) setLoadingInit(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const handleSelectPregunta = (pregunta) => {
    if (pregunta.caso === "caso_3") {
      setActiveTab("caso3");
    } else {
      setSelectedCaso1Code(pregunta.codigo);
      setActiveTab("caso1");
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="topbar-brand-row">
            <div className="brand-left">
              <div className="brand-emblem">
                <GraduationCap size={26} />
              </div>
              <div>
                <div className="brand-kicker">U.M.S.A. · FCPN · Carrera de Informática</div>
                <h1 className="brand-title">
                  {resumen?.encuesta?.titulo || "CONOCIMIENTO DE LA POBLACIÓN SOBRE LAS COMPUTADORAS"}
                </h1>
              </div>
            </div>

            <div className="topbar-actions">
              <span className={`status-badge ${salud ? "" : "offline"}`}>
                {salud ? `API Conectada · ${salud.total_boletas} boletas` : "API sin conexión"}
              </span>

              <button
                type="button"
                className={`pill-toggle ${modoDidactico ? "active" : ""}`}
                onClick={() => setModoDidactico((v) => !v)}
                title="Mostrar u ocultar fórmulas paso a paso y notas metodológicas"
              >
                <BookOpen size={15} />
                Modo Didáctico: {modoDidactico ? "ON" : "OFF"}
              </button>

              <button
                type="button"
                className="pill-toggle"
                onClick={() => setTheme((t) => (t === "light" ? "dark" : "light"))}
                title="Cambiar entre tema claro y oscuro"
              >
                {theme === "light" ? <Moon size={15} /> : <Sun size={15} />}
                {theme === "light" ? "Oscuro" : "Claro"}
              </button>
            </div>
          </div>

          <nav className="nav-tabs" aria-label="Navegación estadística">
            {TABS.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  type="button"
                  className={`nav-tab ${activeTab === tab.id ? "active" : ""}`}
                  onClick={() => setActiveTab(tab.id)}
                >
                  <Icon size={16} />
                  {tab.label}
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      <main className="main-content">
        {loadingInit && (
          <div className="loading-box">Conectando con el backend estadístico (FastAPI + SQLite)...</div>
        )}

        {initError && (
          <div className="error-box">
            <h3 style={{ marginTop: 0 }}>No se pudo conectar con la API de FastAPI</h3>
            <p>{initError}</p>
            <p style={{ marginBottom: 0 }}>
              Asegúrate de iniciar el proyecto ejecutando <code>iniciar_app.py</code> (o <code>run_backend.py</code> en el puerto 8000).
            </p>
          </div>
        )}

        {!loadingInit && !initError && (
          <>
            {activeTab === "resumen" && (
              <ResumenView
                resumen={resumen}
                preguntas={preguntas}
                modoDidactico={modoDidactico}
                onSelectPregunta={handleSelectPregunta}
                onNavigate={setActiveTab}
              />
            )}
            {activeTab === "caso3" && <Caso3View modoDidactico={modoDidactico} />}
            {activeTab === "caso1" && (
              <Caso1View
                preguntas={preguntas}
                selectedCode={selectedCaso1Code}
                onSelectCode={setSelectedCaso1Code}
                modoDidactico={modoDidactico}
              />
            )}
            {activeTab === "cruce" && <CruceView preguntas={preguntas} modoDidactico={modoDidactico} />}
            {activeTab === "regresion" && <RegresionView modoDidactico={modoDidactico} />}
            {activeTab === "boletas" && <BoletasAuditoriaView />}
          </>
        )}
      </main>

      <footer className="footer">
        Proyecto Universitario de Estadística · React + Vite conectado a FastAPI &amp; SQLite (n = 122 boletas limpias)
      </footer>
    </div>
  );
}
