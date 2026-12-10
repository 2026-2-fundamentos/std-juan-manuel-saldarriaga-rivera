def pregunta_01():
    """
    (docstring del enunciado)
    """
    import os
    import re
    import gzip
    import pandas as pd

    ruta = "data/solicitudes_de_credito.csv.gz"

    # Detecta el separador a partir de la primera línea
    with gzip.open(ruta, "rt", encoding="utf-8-sig") as f:
        primera = f.readline()
    sep = ";" if primera.count(";") >= primera.count(",") else ","

    df = pd.read_csv(
        ruta, sep=sep, dtype=str, encoding="utf-8-sig",
        keep_default_na=False,
    )

    # Normaliza encabezados y elimina la columna de índice
    df.columns = [c.replace("\ufeff", "").strip().lower() for c in df.columns]
    columnas = [
        "sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio",
        "estrato", "comuna_ciudadano", "fecha_de_beneficio",
        "monto_del_credito", "línea_credito",
    ]
    df = df[columnas].copy()

    # Celdas vacías o "N/A" -> faltante
    def a_faltante(x):
        x = x.strip()
        return pd.NA if x == "" or x.upper() in ("N/A", "NA", "NAN", "NONE") else x

    df = df.apply(lambda col: col.map(a_faltante))

    # --- Campos de texto ---
    def limpiar_texto(x):
        if pd.isna(x):
            return x
        x = x.lower().replace("_", " ").replace("-", " ")
        return re.sub(r"\s+", " ", x).strip()

    for c in ["sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio", "línea_credito"]:
        df[c] = df[c].map(limpiar_texto)

    # comuna_ciudadano: se conserva el faltante; "10.0" -> "10"
    def limpiar_comuna(x):
        x = limpiar_texto(x)
        if pd.isna(x):
            return x
        return re.sub(r"\.0+$", "", x)

    df["comuna_ciudadano"] = df["comuna_ciudadano"].map(limpiar_comuna)

    # --- Estrato: entero ---
    def limpiar_estrato(x):
        if pd.isna(x):
            return x
        m = re.search(r"\d+", x)
        return int(m.group()) if m else pd.NA

    df["estrato"] = df["estrato"].map(limpiar_estrato)

    # --- Monto: entero sin símbolos ni separadores ---
    def limpiar_monto(x):
        if pd.isna(x):
            return x
        x = re.sub(r"[^\d.,]", "", x)
        x = re.sub(r"[.,]\d{1,2}$", "", x)
        x = re.sub(r"[.,]", "", x)
        return int(x) if x else pd.NA

    df["monto_del_credito"] = df["monto_del_credito"].map(limpiar_monto)

    # --- Fechas: formato AAAA-MM-DD ---
    def limpiar_fecha(x):
        if pd.isna(x):
            return x
        x = x.strip()
        m = re.fullmatch(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", x)
        if m:
            a, mes, d = m.groups()
        else:
            m = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})", x)
            if not m:
                return pd.NA
            d, mes, a = m.groups()
        try:
            return pd.Timestamp(int(a), int(mes), int(d)).strftime("%Y-%m-%d")
        except ValueError:
            return pd.NA

    df["fecha_de_beneficio"] = df["fecha_de_beneficio"].map(limpiar_fecha)

    # --- Incompletos (excepto comuna_ciudadano) y duplicados ---
    obligatorias = [c for c in columnas if c != "comuna_ciudadano"]
    df = df.dropna(subset=obligatorias)
    df = df.drop_duplicates()

    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(int)

    os.makedirs("submission", exist_ok=True)
    df.to_csv("submission/solicitudes_de_credito.csv", sep=";", index=False)