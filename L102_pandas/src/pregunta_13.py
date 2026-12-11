from pathlib import Path
import pandas as pd


def pregunta_13():
    base = Path(__file__).resolve().parents[1] / "data"

    tbl0 = pd.read_csv(base / "tbl0.tsv", sep="\t")
    tbl2 = pd.read_csv(base / "tbl2.tsv", sep="\t")

    combinado = pd.merge(tbl0, tbl2, on="c0")
    return combinado.groupby("c1")["c5b"].sum().sort_index()
