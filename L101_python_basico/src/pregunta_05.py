import gzip
from pathlib import Path


def pregunta_05():
    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    valores = {}

    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        for fila in archivo:
            columnas = fila.strip().split("\t")
            letra = columnas[0]
            valor = int(columnas[1])

            if letra not in valores:
                valores[letra] = [valor, valor]
            else:
                valores[letra][0] = max(valores[letra][0], valor)
                valores[letra][1] = min(valores[letra][1], valor)

    return [(letra, valores[letra][0], valores[letra][1])
            for letra in sorted(valores)]