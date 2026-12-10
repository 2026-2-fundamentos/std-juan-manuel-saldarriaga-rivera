def main():

    import csv
    import gzip
    import json
    import math
    import os
    import re

    requeridas = [
        "supplier_id", "supplier", "country", "city", "purchase_date",
        "amount", "discount", "weight", "units", "unit_price",
        "contact_email",
    ]

    # --- Lectura sin modificar valores ---
    with gzip.open("data/ventas.csv.gz", "rt", encoding="utf-8-sig", newline="") as f:
        lector = csv.reader(f)
        encabezado_crudo = next(lector)
        filas = [fila for fila in lector if fila]

    columnas = [
        h.replace("\ufeff", "").strip().lower().replace(" ", "_")
        for h in encabezado_crudo
    ]
    n_cols = len(columnas)
    filas = [fila + [""] * (n_cols - len(fila)) for fila in filas]

    def es_faltante(valor):
        return valor.strip() in ("", "N/A")

    def columna(nombre):
        if nombre not in columnas:
            return []
        i = columnas.index(nombre)
        return [fila[i] for fila in filas]

    # --- Estructura ---
    faltantes_req = sorted(set(requeridas) - set(columnas))
    inesperadas = sorted(set(columnas) - set(requeridas))

    # --- Duplicados ---
    vistas = set()
    filas_duplicadas = 0
    for fila in filas:
        clave = tuple(fila)
        if clave in vistas:
            filas_duplicadas += 1
        else:
            vistas.add(clave)

    ids = [v for v in columna("supplier_id") if not es_faltante(v)]
    conteo_ids = {}
    for v in ids:
        conteo_ids[v] = conteo_ids.get(v, 0) + 1
    ids_duplicados = sum(c for c in conteo_ids.values() if c > 1)

    # --- Valores faltantes por columna ---
    faltantes_por_columna = {
        nombre: sum(1 for fila in filas if es_faltante(fila[i]))
        for i, nombre in enumerate(columnas)
    }

    # --- Correos inválidos ---
    patron_email = re.compile(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+")
    emails_invalidos = sum(
        1
        for v in columna("contact_email")
        if not es_faltante(v) and not patron_email.fullmatch(v)
    )

    # --- Unidades inválidas ---
    unidades_invalidas = 0
    for v in columna("units"):
        if es_faltante(v):
            continue
        try:
            numero = float(v)
        except ValueError:
            continue
        if not math.isfinite(numero):
            continue
        if not (numero > 0 and numero.is_integer()):
            unidades_invalidas += 1

    # --- Valores de país ---
    paises = sorted({v for v in columna("country") if not es_faltante(v)})

    reporte = {
        "row_count": len(filas),
        "column_count": n_cols,
        "missing_required_columns": faltantes_req,
        "unexpected_columns": inesperadas,
        "duplicate_row_count": filas_duplicadas,
        "duplicate_supplier_id_row_count": ids_duplicados,
        "missing_value_count_by_column": faltantes_por_columna,
        "invalid_email_count": emails_invalidos,
        "invalid_unit_count": unidades_invalidas,
        "country_values": paises,
    }

    os.makedirs("submission", exist_ok=True)
    with open("submission/data_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2)

    return reporte