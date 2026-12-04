# ¿Cómo podemos anticipar si una frase de una noticia financiera comunica una señal positiva, negativa o neutral?

import json
import os
import re

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    f1_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline

# ----------------------------------------------------------------------
# 1. Carga y revisión de datos
# ----------------------------------------------------------------------

dataframe = pd.read_csv("../data/sentences.csv.gz", index_col=False, compression="gzip")

print("Forma original:", dataframe.shape)
print(dataframe.head())

# Duplicados: si una misma frase cae en train y test, las métricas se inflan.
n_dup = dataframe.phrase.duplicated().sum()
print(f"Frases duplicadas: {n_dup}")

# Frases repetidas con etiquetas distintas (ruido de etiquetado)
conflictos = dataframe.groupby("phrase").target.nunique().gt(1).sum()
print(f"Frases con etiquetas contradictorias: {conflictos}")

dataframe = dataframe.drop_duplicates(subset="phrase", keep="first").reset_index(drop=True)
print("Forma sin duplicados:", dataframe.shape)

print("\nDistribución de clases:")
print(dataframe.target.value_counts())
print(dataframe.target.value_counts(normalize=True).round(3))

for label in ["positive", "negative", "neutral"]:
    print(f"\nEjemplos de frases '{label}':")
    for phrase in dataframe.loc[dataframe.target == label, "phrase"].head(5):
        print(" -", phrase)

# ----------------------------------------------------------------------
# 2. Partición train / test
# ----------------------------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    dataframe.phrase,
    dataframe.target,
    test_size=0.3,
    random_state=0,
    stratify=dataframe.target,
)

# ----------------------------------------------------------------------
# 3. Preprocesamiento: conservar negaciones y números
# ----------------------------------------------------------------------

# Las negaciones invierten el sentido ("did not increase"), no hay que borrarlas.
NEGACIONES = {
    "no", "not", "nor", "never", "none", "nothing", "nobody", "neither",
    "cannot", "without", "against", "off", "down", "under", "below",
}
STOP_WORDS = sorted(set(ENGLISH_STOP_WORDS) - NEGACIONES)


def normalizar(texto: str) -> str:
    """Minúsculas y normalización de cifras.

    Los números exactos son demasiado dispersos para aprender de ellos, pero
    saber que hay un porcentaje o una cifra monetaria sí aporta señal.
    Se define a nivel de módulo para que el pipeline sea serializable.
    """
    texto = texto.lower()
    texto = re.sub(r"\d+(?:[.,]\d+)*\s?%", " numpct ", texto)
    texto = re.sub(r"\d+(?:[.,]\d+)*", " num ", texto)
    return texto


# ----------------------------------------------------------------------
# 4. Pipeline + validación cruzada para elegir hiperparámetros
# ----------------------------------------------------------------------

pipeline = Pipeline(
    steps=[
        (
            "tfidf",
            TfidfVectorizer(
                preprocessor=normalizar,
                stop_words=STOP_WORDS,
                token_pattern=r"(?u)\b\w+\b",  # incluye tokens de 1 carácter
                ngram_range=(1, 2),
                max_df=0.99,
                min_df=2,
                sublinear_tf=True,
            ),
        ),
        (
            "clf",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=0,
            ),
        ),
    ]
)

param_grid = {
    "tfidf__ngram_range": [(1, 1), (1, 2)],
    "clf__C": [0.1, 1, 10, 100],
}

search = GridSearchCV(
    pipeline,
    param_grid=param_grid,
    scoring="f1_macro",  # no premia solo a la clase mayoritaria
    cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=0),
    n_jobs=-1,
)
search.fit(X_train, y_train)

model = search.best_estimator_
print("\nMejores hiperparámetros:", search.best_params_)
print(f"Macro-F1 en validación cruzada: {search.best_score_:.3f}")

# ----------------------------------------------------------------------
# 5. Evaluación: train vs test (brecha de generalización)
# ----------------------------------------------------------------------

train_pred = model.predict(X_train)
predictions = model.predict(X_test)

train_accuracy = accuracy_score(y_train, train_pred)
train_macro_f1 = f1_score(y_train, train_pred, average="macro")

test_accuracy = accuracy_score(y_test, predictions)
test_balanced_accuracy = balanced_accuracy_score(y_test, predictions)
test_macro_f1 = f1_score(y_test, predictions, average="macro")

print(f"\nTrain -> accuracy: {train_accuracy:.3f} | macro-F1: {train_macro_f1:.3f}")
print(f"Test  -> accuracy: {test_accuracy:.3f} | macro-F1: {test_macro_f1:.3f}")
print(f"Test  -> balanced accuracy: {test_balanced_accuracy:.3f}")
print(f"Brecha macro-F1 (train - test): {train_macro_f1 - test_macro_f1:.3f}")

print("\nReporte por clase:")
print(classification_report(y_test, predictions, digits=3))

# Matriz de confusión normalizada por fila (recall por clase)
disp = ConfusionMatrixDisplay.from_predictions(
    y_test,
    predictions,
    cmap="Greens",
    normalize="true",
    values_format=".2f",
)
disp.figure_.suptitle("Matriz de confusión (normalizada por clase real)")
disp.figure_.savefig("confusion_matrix.png", dpi=150, bbox_inches="tight")

# ----------------------------------------------------------------------
# 6. Interpretación: términos más influyentes por clase
# ----------------------------------------------------------------------

terms = model.named_steps["tfidf"].get_feature_names_out()
coefs = model.named_steps["clf"].coef_
classes = model.named_steps["clf"].classes_

print("\nTérminos con mayor peso por clase:")
for i, cls in enumerate(classes):
    top = np.argsort(coefs[i])[-10:][::-1]
    print(f"  {cls}: {', '.join(terms[top])}")

# ----------------------------------------------------------------------
# 7. Guardado del modelo y las métricas
# ----------------------------------------------------------------------

os.makedirs("../submission", exist_ok=True)

# Un solo archivo: vectorizador + clasificador viajan juntos.
# Nota: para cargarlo, la función `normalizar` debe estar importable.
joblib.dump(model, "../submission/model.joblib")

metrics = {
    "best_params": {k: str(v) for k, v in search.best_params_.items()},
    "cv_macro_f1": float(search.best_score_),
    "train_accuracy": float(train_accuracy),
    "train_macro_f1": float(train_macro_f1),
    "test_accuracy": float(test_accuracy),
    "test_balanced_accuracy": float(test_balanced_accuracy),
    "test_macro_f1": float(test_macro_f1),
    "test_size": int(len(y_test)),
}

with open("../submission/metrics.json", "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=2)

# ----------------------------------------------------------------------
# 8. Verificación: recargar y predecir
# ----------------------------------------------------------------------

loaded = joblib.load("../submission/model.joblib")

proba = loaded.predict_proba(X_test)
results = pd.DataFrame(
    {
        "phrase": X_test.reset_index(drop=True),
        "observed_target": y_test.reset_index(drop=True),
        "predicted_target": loaded.classes_[proba.argmax(axis=1)],
        "confidence": proba.max(axis=1).round(3),
    }
)

assert (results.predicted_target.values == predictions).all(), "El modelo recargado difiere"
print("\nModelo recargado correctamente. Muestra de predicciones:")
print(results.head(10).to_string())

