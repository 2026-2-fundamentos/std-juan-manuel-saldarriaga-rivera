from pathlib import Path
import pandas as pd


def pregunta_06():
    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl1.tsv"
    df = pd.read_csv(ruta, sep="\t")
    return sorted(df["c4"].dropna().str.upper().unique().tolist())
