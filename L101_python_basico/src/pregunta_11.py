import gzip
from pathlib import Path


def pregunta_11():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    sumas = {}

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            valor = int(columnas[1])

            for letra in set(columnas[3].split(",")):
                sumas[letra] = sumas.get(letra, 0) + valor

    return dict(sorted(sumas.items()))