import gzip
from pathlib import Path


def pregunta_09():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    conteo = {}

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")

            for par in columnas[4].split(","):
                clave, valor = par.split(":")
                conteo[clave] = conteo.get(clave, 0) + 1

    return dict(sorted(conteo.items()))