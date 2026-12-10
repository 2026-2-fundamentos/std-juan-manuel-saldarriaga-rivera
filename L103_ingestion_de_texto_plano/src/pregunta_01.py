
def pregunta_01():

    import re
    import pandas as pd

    inicio = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+(?:[.,]\d+)?)\s*%\s*(.*)$")

    registros = []
    actual = None

    with open("data/clusters_report.txt", "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.rstrip("\r\n")
            m = inicio.match(linea)

            if m:
                if actual:
                    registros.append(actual)

                actual = {
                    "cluster": int(m.group(1)),
                    "cantidad_de_palabras_clave": int(m.group(2)),
                    "porcentaje_de_palabras_clave": float(
                        m.group(3).replace(",", ".")
                    ),
                    "texto": m.group(4).strip(),
                }

            elif actual and linea.strip():
                actual["texto"] += " " + linea.strip()

    if actual:
        registros.append(actual)

    for r in registros:
        texto = re.sub(r"\s+", " ", r.pop("texto")).strip().rstrip(".")
        palabras = [p.strip() for p in texto.split(",") if p.strip()]
        r["principales_palabras_clave"] = ", ".join(palabras)

    return pd.DataFrame(
        registros,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )

