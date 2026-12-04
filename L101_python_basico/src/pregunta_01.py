
import gzip
from pathlib import Path


def pregunta_01():
    """
    Calcule la suma de los valores de la segunda columna
    del archivo data/data.csv.gz y retorne un entero.
    """

    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    total = 0

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            total += int(columnas[1])

    return total
