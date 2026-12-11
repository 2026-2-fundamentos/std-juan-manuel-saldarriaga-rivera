from pathlib import Path
import pandas as pd


def pregunta_07():
    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(ruta, sep="\t")
    return df.groupby("c1")["c2"].sum().sort_index()
