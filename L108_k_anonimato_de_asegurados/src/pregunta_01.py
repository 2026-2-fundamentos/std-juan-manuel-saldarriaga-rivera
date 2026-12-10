def pregunta_01():
    """
    (docstring del enunciado)
    """
    import json
    import os

    import numpy as np
    import pandas as pd

    df = pd.read_csv("data/insurance.csv.gz", compression="gzip")
    df.columns = [c.strip().lower() for c in df.columns]

    es_fumador = df["smoker"].astype(str).str.strip().str.lower() == "yes"

    # ---------- Riesgo original (sin generalizar) ----------
    qi_original = ["age", "sex", "bmi", "children", "region"]
    tam_original = df.groupby(qi_original)["age"].transform("size")
    original_k = int(tam_original.min())
    original_unique = int((tam_original == 1).sum())

    # ---------- Generalización ----------
    df["age_group"] = pd.cut(
        df["age"],
        bins=[17, 29, 39, 49, 64],
        labels=["18-29", "30-39", "40-49", "50-64"],
    ).astype(str)

    df["bmi_group"] = pd.cut(
        df["bmi"],
        bins=[-np.inf, 18.5, 25, 30, np.inf],
        labels=["bajo peso", "normal", "sobrepeso", "obesidad"],
        right=False,
    ).astype(str)

    df["children_group"] = pd.cut(
        df["children"],
        bins=[-np.inf, 0, 2, np.inf],
        labels=["0", "1-2", "3+"],
    ).astype(str)

    esquemas = {
        "with_children": [
            "age_group", "sex", "bmi_group", "children_group", "region"
        ],
        "without_children": [
            "age_group", "sex", "bmi_group", "region"
        ],
    }

    K = 5
    resultados = {}
    publicados = {}

    for nombre, qi in esquemas.items():
        tam = df.groupby(qi)["age"].transform("size")
        mantiene = tam >= K
        pub = df[mantiene]

        # Diversidad del atributo sensible en las clases publicadas
        fum_pub = es_fumador[mantiene]
        prop = fum_pub.groupby([pub[c] for c in qi]).mean()
        sin_div = (prop == 0) | (prop == 1)
        clases_sin_div = int(sin_div.sum())

        claves = pd.MultiIndex.from_frame(pub[qi])
        registros_sin_div = int(claves.isin(sin_div[sin_div].index).sum())

        resultados[nombre] = {
            "quasi_identifiers": qi,
            "equivalence_classes": int(df.groupby(qi).ngroups),
            "k_before_suppression": int(tam.min()),
            "suppressed_records": int((~mantiene).sum()),
            "published_records": int(mantiene.sum()),
            "published_classes": int(pub.groupby(qi).ngroups),
            "classes_without_smoker_diversity": clases_sin_div,
            "records_without_smoker_diversity": registros_sin_div,
        }

        publicados[nombre] = (qi, mantiene)

    # ---------- Esquema seleccionado: el que suprime menos ----------
    seleccionado = min(
        resultados,
        key=lambda n: (
            resultados[n]["suppressed_records"],
            n != "with_children",
        ),
    )

    qi_sel, mantiene_sel = publicados[seleccionado]
    pub_sel = df[mantiene_sel]

    reporte = {
        "original_k": original_k,
        "original_unique_records": original_unique,
        "schemes": resultados,
        "selected_scheme": seleccionado,
        "mean_charges_original": float(df["charges"].mean()),
        "mean_charges_published": float(pub_sel["charges"].mean()),
        "smoker_rate_original": float(es_fumador.mean()),
        "smoker_rate_published": float(es_fumador[mantiene_sel].mean()),
    }

    os.makedirs("submission", exist_ok=True)

    with open("submission/privacy_report.json", "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2)

    salida = pub_sel[qi_sel + ["smoker", "charges"]]
    salida.to_csv("submission/insurance_published.csv", index=False)

    return reporte