import gzip
from pathlib import Path


def pregunta_04():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    conteo = {}

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            mes = columnas[2].split("-")[1]
            conteo[mes] = conteo.get(mes, 0) + 1

    return sorted(conteo.items())