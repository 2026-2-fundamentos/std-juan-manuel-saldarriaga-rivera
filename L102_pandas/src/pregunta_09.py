from pathlib import Path
import pandas as pd


def pregunta_09():
    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(ruta, sep="\t")
    df["year"] = df["c3"].astype(str).str[:4]
    return df
