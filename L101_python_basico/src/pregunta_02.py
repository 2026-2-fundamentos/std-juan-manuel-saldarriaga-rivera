import gzip
from pathlib import Path


def pregunta_02():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    conteo = {}

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            letra = columnas[0]
            conteo[letra] = conteo.get(letra, 0) + 1

    return sorted(conteo.items())