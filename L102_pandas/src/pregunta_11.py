from pathlib import Path
import pandas as pd


def pregunta_11():
    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl1.tsv"
    df = pd.read_csv(ruta, sep="\t")

    resultado = (
        df.groupby("c0")["c4"]
        .apply(lambda letras: ",".join(sorted(letras.astype(str))))
        .reset_index()
    )

    return resultado[["c0", "c4"]].sort_values("c0").reset_index(drop=True)
