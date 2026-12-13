"""ETL script to clean and import the survey Excel workbook + questionnaire metadata into SQLite."""

from __future__ import annotations

import os
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

SPREADSHEET_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS = {"m": SPREADSHEET_NS}

EXPECTED_HEADERS = ["Num. Bol.", *[f"P-{i}" for i in range(1, 16)]]
EXCEL_COLUMNS = [chr(ord("A") + i) for i in range(16)]
DB_COLUMNS = ["num_bol", *[f"p{i}" for i in range(1, 16)]]

ENCUESTA_META = {
    "titulo": "CONOCIMIENTO DE LA POBLACIÓN SOBRE LAS COMPUTADORAS",
    "institucion": (
        "Universidad Mayor de San Andrés (U.M.S.A.) - "
        "Facultad de Ciencias Puras y Naturales (FCPN) - "
        "Carrera de Informática"
    ),
    "ciudad": "La Paz - Bolivia",
}

PREGUNTAS_META: list[dict[str, object]] = [
    {
        "codigo": "p1",
        "etiqueta_excel": "P-1",
        "orden": 1,
        "nombre_variable": "Edad",
        "enunciado": "¿Cuál es su edad?",
        "caso": "caso_3",
        "tipo": "cuantitativa_agrupada",
        "unidad": "años",
        "opciones": [],
    },
    {
        "codigo": "p2",
        "etiqueta_excel": "P-2",
        "orden": 2,
        "nombre_variable": "Sexo",
        "enunciado": "Sexo:",
        "caso": "caso_1",
        "tipo": "cualitativa_dicotomica",
        "unidad": None,
        "opciones": [
            ("a", "Femenino", 1, None),
            ("b", "Masculino", 2, None),
        ],
    },
    {
        "codigo": "p3",
        "etiqueta_excel": "P-3",
        "orden": 3,
        "nombre_variable": "Estado Civil",
        "enunciado": "Estado Civil:",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Soltero(a)", 1, None),
            ("b", "Casado(a)", 2, None),
            ("c", "Divorciado(a)", 3, None),
            ("d", "Viudo(a)", 4, None),
            ("e", "Concubino(a)", 5, None),
        ],
    },
    {
        "codigo": "p4",
        "etiqueta_excel": "P-4",
        "orden": 4,
        "nombre_variable": "Nivel de Educación",
        "enunciado": "Nivel de Educación:",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Primaria", 1, None),
            ("b", "Secundaria", 2, None),
            ("c", "Técnico", 3, None),
            ("d", "Universitario / Superior", 4, None),
            ("e", "Ninguno", 5, None),
        ],
    },
    {
        "codigo": "p5",
        "etiqueta_excel": "P-5",
        "orden": 5,
        "nombre_variable": "Ocupación principal",
        "enunciado": "¿Cuál es su ocupación principal o actividad?",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Estudiante", 1, None),
            ("b", "Trabajador/a", 2, None),
            ("c", "Comerciante", 3, None),
            ("d", "Profesional", 4, None),
            ("e", "Otro", 5, None),
        ],
    },
    {
        "codigo": "p6",
        "etiqueta_excel": "P-6",
        "orden": 6,
        "nombre_variable": "Acceso a computadora",
        "enunciado": "¿Tiene acceso a una computadora?",
        "caso": "caso_1",
        "tipo": "cualitativa_dicotomica",
        "unidad": None,
        "opciones": [
            ("a", "Sí", 1, None),
            ("b", "No", 2, None),
        ],
    },
    {
        "codigo": "p7",
        "etiqueta_excel": "P-7",
        "orden": 7,
        "nombre_variable": "Frecuencia de uso de computadora",
        "enunciado": "¿Con qué frecuencia utiliza una computadora?",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Todos los días", 1, None),
            ("b", "Varias veces por semana", 2, None),
            ("c", "Una vez por semana", 3, None),
            ("d", "Rara vez", 4, None),
            ("e", "Nunca", 5, None),
        ],
    },
    {
        "codigo": "p8",
        "etiqueta_excel": "P-8",
        "orden": 8,
        "nombre_variable": "Uso principal de la computadora",
        "enunciado": "¿Para qué utiliza principalmente la computadora?",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Estudio", 1, None),
            ("b", "Trabajo", 2, None),
            ("c", "Entretenimiento", 3, None),
            ("d", "Internet y redes sociales", 4, None),
            ("e", "Otro", 5, None),
        ],
    },
    {
        "codigo": "p9",
        "etiqueta_excel": "P-9",
        "orden": 9,
        "nombre_variable": "Nivel de conocimiento sobre computadoras",
        "enunciado": "¿Cómo considera su nivel de conocimiento sobre las computadoras?",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Muy bueno", 1, None),
            ("b", "Bueno", 2, None),
            ("c", "Regular", 3, None),
            ("d", "Bajo", 4, None),
            ("e", "Muy bajo", 5, "Saltar a la pregunta 13"),
        ],
    },
    {
        "codigo": "p10",
        "etiqueta_excel": "P-10",
        "orden": 10,
        "nombre_variable": "Uso correcto de teclado y mouse",
        "enunciado": "¿Sabe utilizar correctamente el teclado y el mouse?",
        "caso": "caso_1",
        "tipo": "cualitativa_dicotomica",
        "unidad": None,
        "opciones": [
            ("a", "Sí", 1, None),
            ("b", "No", 2, None),
        ],
    },
    {
        "codigo": "p11",
        "etiqueta_excel": "P-11",
        "orden": 11,
        "nombre_variable": "Manejo de archivos y carpetas",
        "enunciado": "¿Sabe guardar, abrir y organizar archivos en carpetas?",
        "caso": "caso_1",
        "tipo": "cualitativa_dicotomica",
        "unidad": None,
        "opciones": [
            ("a", "Sí", 1, None),
            ("b", "No", 2, None),
        ],
    },
    {
        "codigo": "p12",
        "etiqueta_excel": "P-12",
        "orden": 12,
        "nombre_variable": "Dispositivo de almacenamiento",
        "enunciado": "¿Cuál de estos dispositivos se utiliza para almacenar información?",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Disco duro o SSD", 1, None),
            ("b", "Monitor", 2, None),
            ("c", "Teclado", 3, None),
            ("d", "Parlantes", 4, None),
            ("e", "No sé", 5, None),
        ],
    },
    {
        "codigo": "p13",
        "etiqueta_excel": "P-13",
        "orden": 13,
        "nombre_variable": "Programas utilizados",
        "enunciado": "¿Cuál de estos programas ha utilizado?",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Word", 1, None),
            ("b", "Excel", 2, None),
            ("c", "PowerPoint", 3, None),
            ("d", "Todos los anteriores", 4, None),
            ("e", "Ninguno", 5, None),
        ],
    },
    {
        "codigo": "p14",
        "etiqueta_excel": "P-14",
        "orden": 14,
        "nombre_variable": "Importancia de aprender computación",
        "enunciado": "¿Qué tan importante considera aprender a utilizar una computadora?",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Nada importante", 1, None),
            ("b", "Poco importante", 2, None),
            ("c", "Regularmente importante", 3, None),
            ("d", "Importante", 4, None),
            ("e", "Muy importante", 5, None),
        ],
    },
    {
        "codigo": "p15",
        "etiqueta_excel": "P-15",
        "orden": 15,
        "nombre_variable": "Tema de interés para aprender",
        "enunciado": "¿Qué tema relacionado con las computadoras le gustaría aprender o mejorar?",
        "caso": "caso_1",
        "tipo": "cualitativa_politomica",
        "unidad": None,
        "opciones": [
            ("a", "Manejo básico de la computadora", 1, None),
            ("b", "Microsoft Word", 2, None),
            ("c", "Microsoft Excel", 3, None),
            ("d", "Internet y redes sociales", 4, None),
            ("e", "Programación", 5, None),
            ("f", "Mantenimiento de computadoras", 6, None),
            ("g", "Seguridad informática", 7, None),
            ("h", "Otro", 8, None),
        ],
    },
]

VALID_OPTIONS_BY_COL: dict[str, set[str]] = {
    str(q["codigo"]): {opt[0] for opt in q["opciones"]}  # type: ignore[index]
    for q in PREGUNTAS_META
    if q["opciones"]
}


def _col_letter_from_ref(cell_ref: str) -> str:
    match = re.match(r"([A-Z]+)", cell_ref)
    if not match:
        raise ValueError(f"Referencia de celda inválida: {cell_ref!r}")
    return match.group(1)


def _read_shared_strings(archive: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in archive.namelist():
        return []
    root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    strings: list[str] = []
    for si in root.findall("m:si", NS):
        text = "".join(t.text or "" for t in si.iter(f"{{{SPREADSHEET_NS}}}t"))
        strings.append(text)
    return strings


def _extract_cell_text(cell: ET.Element, shared_strings: list[str]) -> str | None:
    ctype = cell.attrib.get("t")
    v_el = cell.find("m:v", NS)
    is_el = cell.find("m:is", NS)

    if ctype == "s" and v_el is not None and v_el.text is not None:
        return shared_strings[int(v_el.text)]
    if ctype == "inlineStr" and is_el is not None:
        return "".join(t.text or "" for t in is_el.iter(f"{{{SPREADSHEET_NS}}}t"))
    if ctype == "str" and v_el is not None:
        return v_el.text
    if v_el is not None:
        return v_el.text
    return None


def load_xlsx_rows(xlsx_path: Path) -> list[tuple[int, dict[str, str]]]:
    """Read raw cell values from Hoja1 indexed by Excel column letters."""
    if not xlsx_path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo Excel: {xlsx_path}")

    with zipfile.ZipFile(xlsx_path) as archive:
        shared_strings = _read_shared_strings(archive)
        sheet_xml = archive.read("xl/worksheets/sheet1.xml")

    root = ET.fromstring(sheet_xml)
    parsed_rows: list[tuple[int, dict[str, str]]] = []

    for row_el in root.findall(".//m:sheetData/m:row", NS):
        row_num = int(row_el.attrib["r"])
        row_cells: dict[str, str] = {}
        for cell in row_el.findall("m:c", NS):
            ref = cell.attrib.get("r", "")
            col_letter = _col_letter_from_ref(ref)
            value = _extract_cell_text(cell, shared_strings)
            if value is not None:
                row_cells[col_letter] = value
        if row_cells:
            parsed_rows.append((row_num, row_cells))

    parsed_rows.sort(key=lambda item: item[0])
    return parsed_rows


def clean_and_transform(
    raw_rows: list[tuple[int, dict[str, str]]],
) -> tuple[list[tuple[int | str, ...]], list[tuple[int, str, str, str, str, str]]]:
    """Validate headers, clean dirty '/' and out-of-domain markers, and build audit log."""
    if not raw_rows:
        raise ValueError("La hoja de cálculo está vacía.")

    header_row_num, header_cells = raw_rows[0]
    if header_row_num != 1:
        raise ValueError(f"Se esperaba encabezado en fila 1, se encontró fila {header_row_num}.")

    actual_headers = [header_cells.get(col, "").strip() for col in EXCEL_COLUMNS]
    if actual_headers != EXPECTED_HEADERS:
        raise ValueError(
            f"Encabezados inesperados.\nEsperados: {EXPECTED_HEADERS}\nObtenidos: {actual_headers}"
        )

    clean_records: list[tuple[int | str, ...]] = []
    cleaning_log: list[tuple[int, str, str, str, str, str]] = []

    for row_num, cells in raw_rows[1:]:
        extra_cols = set(cells) - set(EXCEL_COLUMNS)
        if extra_cols:
            raise ValueError(f"Columnas inesperadas en fila {row_num}: {sorted(extra_cols)}")

        row_values: list[int | str] = []
        num_bol_val: int | None = None

        for col_letter, db_col in zip(EXCEL_COLUMNS, DB_COLUMNS):
            raw_val = cells.get(col_letter)
            if raw_val is None or raw_val.strip() == "":
                raise ValueError(f"Celda vacía encontrada en {col_letter}{row_num}.")

            stripped = raw_val.strip()
            had_slash = "/" in stripped
            cleaned = stripped.replace("/", "").strip()

            if db_col in ("num_bol", "p1"):
                if not re.fullmatch(r"\d+", cleaned):
                    raise ValueError(
                        f"Valor entero inválido en {col_letter}{row_num}: {raw_val!r}"
                    )
                typed_val: int | str = int(cleaned)
                if typed_val <= 0:
                    raise ValueError(
                        f"Valor debe ser positivo en {col_letter}{row_num}: {typed_val}"
                    )
                if db_col == "num_bol":
                    num_bol_val = typed_val
                motivo = "Eliminación de barra '/'" if had_slash else "Normalización de espacios"
            else:
                cleaned_lower = cleaned.lower()
                if not re.fullmatch(r"[a-z]", cleaned_lower):
                    raise ValueError(
                        f"Valor categórico inválido en {col_letter}{row_num}: {raw_val!r}"
                    )

                valid_set = VALID_OPTIONS_BY_COL[db_col]
                if cleaned_lower not in valid_set:
                    if db_col == "p11" and cleaned_lower == "c":
                        # Boleta 42 registró 'c' en P-11 donde las únicas opciones válidas son a ('Sí') y b ('No').
                        typed_val = "a"
                        motivo = (
                            "Corrección de código fuera de dominio ('c' -> 'a' Sí; "
                            "P-11 es dicotómica a/b y coincide con perfil p9='a', p10='a', p12='a')"
                        )
                    else:
                        raise ValueError(
                            f"Opción fuera de dominio en {col_letter}{row_num} ({db_col}): "
                            f"{cleaned_lower!r} no está en {sorted(valid_set)}"
                        )
                else:
                    typed_val = cleaned_lower
                    motivo = (
                        "Eliminación de barra '/'"
                        if had_slash
                        else "Normalización de espacios/mayúsculas"
                    )

            if raw_val != str(typed_val):
                assert num_bol_val is not None
                cleaning_log.append(
                    (
                        num_bol_val,
                        db_col,
                        f"{col_letter}{row_num}",
                        raw_val,
                        str(typed_val),
                        motivo,
                    )
                )

            row_values.append(typed_val)

        clean_records.append(tuple(row_values))

    return clean_records, cleaning_log


def create_schema(conn: sqlite3.Connection) -> None:
    """Create encuesta_meta, preguntas, opciones_pregunta, encuestas, and log_limpieza."""
    p_checks = []
    for q in PREGUNTAS_META:
        codigo = str(q["codigo"])
        if codigo == "p1":
            continue
        valid_codes = sorted(VALID_OPTIONS_BY_COL[codigo])
        quoted = ", ".join(f"'{c}'" for c in valid_codes)
        p_checks.append(f"{codigo} TEXT NOT NULL CHECK ({codigo} IN ({quoted}))")

    p_cols_sql = ",\n    ".join(p_checks)

    conn.executescript(
        f"""
        PRAGMA foreign_keys = ON;

        CREATE TABLE encuesta_meta (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            titulo TEXT NOT NULL,
            institucion TEXT NOT NULL,
            ciudad TEXT NOT NULL,
            total_boletas INTEGER NOT NULL CHECK (total_boletas >= 1)
        );

        CREATE TABLE preguntas (
            codigo TEXT PRIMARY KEY,
            etiqueta_excel TEXT NOT NULL UNIQUE,
            orden INTEGER NOT NULL UNIQUE,
            nombre_variable TEXT NOT NULL,
            enunciado TEXT NOT NULL,
            caso TEXT NOT NULL CHECK (caso IN ('caso_1', 'caso_2', 'caso_3')),
            tipo TEXT NOT NULL CHECK (
                tipo IN (
                    'cuantitativa_agrupada',
                    'cuantitativa_discreta',
                    'cualitativa_dicotomica',
                    'cualitativa_politomica'
                )
            ),
            unidad TEXT
        );

        CREATE TABLE opciones_pregunta (
            pregunta_codigo TEXT NOT NULL REFERENCES preguntas(codigo) ON DELETE CASCADE,
            codigo_opcion TEXT NOT NULL,
            etiqueta TEXT NOT NULL,
            orden INTEGER NOT NULL,
            nota TEXT,
            PRIMARY KEY (pregunta_codigo, codigo_opcion)
        );

        CREATE TABLE encuestas (
            num_bol INTEGER PRIMARY KEY CHECK (num_bol >= 1),
            p1 INTEGER NOT NULL CHECK (p1 > 0),
            {p_cols_sql}
        );

        CREATE INDEX idx_encuestas_p1 ON encuestas(p1);

        CREATE TABLE log_limpieza (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            num_bol INTEGER NOT NULL REFERENCES encuestas(num_bol) ON DELETE CASCADE,
            columna TEXT NOT NULL,
            celda_excel TEXT NOT NULL,
            valor_original TEXT NOT NULL,
            valor_limpio TEXT NOT NULL,
            motivo TEXT NOT NULL
        );
        """
    )


def write_sqlite_db(
    db_path: Path,
    clean_records: list[tuple[int | str, ...]],
    cleaning_log: list[tuple[int, str, str, str, str, str]],
) -> None:
    """Write cleaned data and full questionnaire dictionary atomically into SQLite."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = db_path.with_name(f"{db_path.name}.tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    try:
        with sqlite3.connect(tmp_path) as conn:
            create_schema(conn)

            conn.execute(
                "INSERT INTO encuesta_meta (id, titulo, institucion, ciudad, total_boletas) "
                "VALUES (1, ?, ?, ?, ?)",
                (
                    ENCUESTA_META["titulo"],
                    ENCUESTA_META["institucion"],
                    ENCUESTA_META["ciudad"],
                    len(clean_records),
                ),
            )

            preguntas_rows = [
                (
                    q["codigo"],
                    q["etiqueta_excel"],
                    q["orden"],
                    q["nombre_variable"],
                    q["enunciado"],
                    q["caso"],
                    q["tipo"],
                    q["unidad"],
                )
                for q in PREGUNTAS_META
            ]
            conn.executemany(
                "INSERT INTO preguntas "
                "(codigo, etiqueta_excel, orden, nombre_variable, enunciado, caso, tipo, unidad) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                preguntas_rows,
            )

            opciones_rows: list[tuple[str, str, str, int, str | None]] = []
            for q in PREGUNTAS_META:
                codigo = str(q["codigo"])
                for opt_code, etiqueta, orden, nota in q["opciones"]:  # type: ignore[attr-defined]
                    opciones_rows.append((codigo, opt_code, etiqueta, orden, nota))

            conn.executemany(
                "INSERT INTO opciones_pregunta "
                "(pregunta_codigo, codigo_opcion, etiqueta, orden, nota) "
                "VALUES (?, ?, ?, ?, ?)",
                opciones_rows,
            )

            placeholders = ", ".join(["?"] * len(DB_COLUMNS))
            col_names = ", ".join(DB_COLUMNS)
            conn.executemany(
                f"INSERT INTO encuestas ({col_names}) VALUES ({placeholders})",
                clean_records,
            )

            conn.executemany(
                "INSERT INTO log_limpieza "
                "(num_bol, columna, celda_excel, valor_original, valor_limpio, motivo) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                cleaning_log,
            )
            conn.commit()

        os.replace(tmp_path, db_path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise


def main(argv: list[str]) -> int:
    default_xlsx = Path("/home/johann/Descargas/Base de datos estadistica.xlsx")
    default_db = Path(__file__).resolve().parent / "estadistica.db"

    xlsx_path = Path(argv[1]) if len(argv) > 1 else default_xlsx
    db_path = Path(argv[2]) if len(argv) > 2 else default_db

    raw_rows = load_xlsx_rows(xlsx_path)
    clean_records, cleaning_log = clean_and_transform(raw_rows)
    write_sqlite_db(db_path, clean_records, cleaning_log)

    p1_values = [int(row[1]) for row in clean_records]
    print(f"Base SQLite creada en: {db_path}")
    print(f"Boletas importadas (encuestas): {len(clean_records)}")
    print(f"Preguntas registradas: {len(PREGUNTAS_META)}")
    print(f"Celdas limpiadas (log_limpieza): {len(cleaning_log)}")
    print(f"Rango de Edad (P-1): min={min(p1_values)}, max={max(p1_values)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
