import gzip
from pathlib import Path


def pregunta_12():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    sumas = {}

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            letra = columnas[0]
            total = 0

            for par in columnas[4].split(","):
                clave, valor = par.split(":")
                total += int(valor)

            sumas[letra] = sumas.get(letra, 0) + total

    return dict(sorted(sumas.items()))