
def pregunta_01():

    import os
    import pandas as pd

    os.makedirs("submission", exist_ok=True)

    for division in ("train", "test"):
        filas = []
        ruta_division = os.path.join("data", division)

        for sentimiento in sorted(os.listdir(ruta_division)):
            ruta_sentimiento = os.path.join(ruta_division, sentimiento)
            if not os.path.isdir(ruta_sentimiento):
                continue

            for nombre in sorted(os.listdir(ruta_sentimiento)):
                if not nombre.endswith(".txt"):
                    continue

                ruta_archivo = os.path.join(ruta_sentimiento, nombre)
                with open(ruta_archivo, "r", encoding="utf-8") as f:
                    frase = f.read().strip()

                filas.append({"phrase": frase, "target": sentimiento})

        df = pd.DataFrame(filas, columns=["phrase", "target"])
        df.to_csv(f"submission/{division}_dataset.csv", index=False)
