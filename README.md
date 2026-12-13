# Proyecto de Estadística — Conocimiento de la Población sobre las Computadoras

**Universidad Mayor de San Andrés (U.M.S.A.)**  
Facultad de Ciencias Puras y Naturales (FCPN) — Carrera de Informática · La Paz, Bolivia

Aplicación web interactiva y didáctica (**SQLite + FastAPI + React/Vite**) desarrollada para el análisis estadístico de **122 boletas** y **15 variables** del cuestionario *"Conocimiento de la Población sobre las Computadoras"*.

---

## Características principales

- **Base de datos limpia en SQLite (`data/estadistica.db`):**
  - Transcripción automatizada desde Excel mediante `data/importar_datos.py` con registro de auditoría de **39 celdas depuradas** (`log_limpieza`) y diccionario completo de variables y etiquetas reales (`preguntas` y `opciones_pregunta`).
- **Backend en FastAPI (`backend/`):**
  - **Caso 1 (`P-2` a `P-15`, variables cualitativas):** tablas de frecuencias ($n_i$, $f_i$, $f_i\%$), **Moda ($M_o$)** con interpretación automática, diagrama de barras y diagrama circular (sin mostrar códigos crudos `a, b, c`).
  - **Caso 3 (`P-1` Edad, cuantitativa agrupada):** cálculo paso a paso de Recorrido ($R$), regla de Sturges ($m$) y ancho ($C$); tabla agrupada completa; medidas de tendencia central ($\bar{X}$, $M_e$, $M_o$, $MG$, $MH$, $MC$), posición (Cuartiles, Deciles y Percentiles + $RIC$), dispersión ($S^2$, $\sigma^2$, $S$, $\sigma$, $DM$, $CV\%$); **Histograma**, **Polígono**, **Ojivas menor/mayor que** y **Punto de Equilibrio** (prohibiendo diagrama circular).
  - **Módulos interactivos:** calculadora paso a paso de cuantiles, tablas de contingencia con $\chi^2$ y V de Cramér, regresión lineal simple ($Y = a + bX$) y correlación de Pearson ($r, R^2$), explorador de boletas y auditoría de limpieza.
- **Frontend didáctico en React + Vite (`frontend/`):**
  - Gráficos SVG interactivos, tema claro/oscuro y **Modo Didáctico** con fórmulas paso a paso.

---

## Requisitos para ejecutarlo en tu PC

- **Python 3.11+** (probado en Python 3.14)
- **Node.js 18+** (incluye `npm`)

---

## Cómo instalar y correr el proyecto (para integrantes del grupo)

### 1. Clonar el repositorio

```bash
git clone https://github.com/johannqf-rgb/Proyecto-De-Estadistica.git
cd Proyecto-De-Estadistica
```

### 2. Crear entorno virtual e instalar dependencias del Backend

**En Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

**En Windows (PowerShell / CMD):**

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
```

### 3. Instalar dependencias del Frontend

```bash
cd frontend
npm install
cd ..
```

### 4. Iniciar toda la aplicación con un solo comando

```bash
python iniciar_app.py
```

*(Si usas PyCharm, abre la carpeta del proyecto, selecciona el intérprete `.venv` y haz clic en **Run** sobre `iniciar_app.py`).*

Una vez iniciado, abre en tu navegador:
- **Aplicación Web Interactiva:** `http://localhost:5173`
- **Documentación interactiva de la API (Swagger):** `http://127.0.0.1:8000/docs`

---

## Ejecutar pruebas automáticas

```bash
pytest -v
```
