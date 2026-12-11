import gzip
from pathlib import Path


def pregunta_10():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    resultado = []

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            letra = columnas[0]
            cantidad_codigos = len(columnas[3].split(","))
            cantidad_metricas = len(columnas[4].split(","))

            resultado.append((letra, cantidad_codigos, cantidad_metricas))

    return resultado