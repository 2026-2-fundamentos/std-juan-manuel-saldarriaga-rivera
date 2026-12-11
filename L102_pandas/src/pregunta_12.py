from pathlib import Path
import pandas as pd


def pregunta_12():
    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl2.tsv"
    df = pd.read_csv(ruta, sep="\t")

    df["c5"] = df["c5a"].astype(str) + ":" + df["c5b"].astype(str)

    resultado = (
        df.groupby("c0")["c5"]
        .apply(lambda valores: ",".join(sorted(valores)))
        .reset_index()
    )

    return resultado[["c0", "c5"]].sort_values("c0").reset_index(drop=True)