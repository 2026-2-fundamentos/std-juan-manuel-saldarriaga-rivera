import gzip
from pathlib import Path


def pregunta_07():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    valores = {}

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            letra = columnas[0]
            valor = int(columnas[1])

            valores.setdefault(valor, []).append(letra)

    return sorted(valores.items())