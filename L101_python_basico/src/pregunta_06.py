import gzip
from pathlib import Path


def pregunta_06():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    valores = {}

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            pares = columnas[4].split(",")

            for par in pares:
                clave, valor = par.split(":")
                valor = int(valor)

                if clave not in valores:
                    valores[clave] = [valor, valor]
                else:
                    valores[clave][0] = min(valores[clave][0], valor)
                    valores[clave][1] = max(valores[clave][1], valor)

    return [(clave, valores[clave][0], valores[clave][1])
            for clave in sorted(valores)]
