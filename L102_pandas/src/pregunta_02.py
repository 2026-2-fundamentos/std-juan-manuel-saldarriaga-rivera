from pathlib import Path
import pandas as pd


def pregunta_02():
    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(ruta, sep="\t")
    return int(len(df.columns))
