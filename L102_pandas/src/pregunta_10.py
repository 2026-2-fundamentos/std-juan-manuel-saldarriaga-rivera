from pathlib import Path
import pandas as pd


def pregunta_10():
    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(ruta, sep="\t")

    resultado = (
        df.groupby("c1")["c2"]
        .apply(lambda valores: ":".join(map(str, sorted(valores))))
        .to_frame()
    )

    return resultado.sort_index()