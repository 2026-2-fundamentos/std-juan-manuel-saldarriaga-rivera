# ¿Cómo podemos anticipar si una frase de una noticia financiera comunica una señal
positiva, negativa o neutral?
# El archivo contiene frases financieras etiquetadas, por lo que permite vincular el
texto con una tarea predictiva concreta.
import pandas as pd
dataframe = pd.read_csv(
&quot;../data/sentences.csv.gz&quot;,
index_col=False,
compression=&quot;gzip&quot;,
)
# ----
# ¿Cuántas frases están disponibles para entrenar y evaluar el clasificador?
dataframe.shape
# ---
# Se inspeccionan las variables que describen cada mensaje y su sentimiento
observado.
dataframe.head()
# ---
# ¿Las clases de sentimiento están balanceadas?
dataframe.target.value_counts()
# ---
# Se revisan ejemplos de frases positivas para contextualizar la etiqueta.
for i in range(5):
print(dataframe[dataframe.target == &quot;positive&quot;][&quot;phrase&quot;].iloc[i])
# ---
# Se revisan ejemplos de frases negativas para contextualizar la etiqueta.
for i in range(5):
print(dataframe[dataframe.target == &quot;negative&quot;][&quot;phrase&quot;].iloc[i])
# ---
# Se revisan ejemplos de frases neutrales para contextualizar la etiqueta.
for i in range(5):
print(dataframe[dataframe.target == &quot;neutral&quot;][&quot;phrase&quot;].iloc[i])
# ---
# Se reservan mensajes de cada sentimiento para evaluar predicciones sobre datos no
vistos.
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
dataframe.phrase,
dataframe.target,
test_size=0.3,
random_state=0,
stratify=dataframe.target,
)

# ---
# Se construye una matriz documento-término que convierte cada frase en variables
numéricas.
from sklearn.feature_extraction.text import CountVectorizer
vectorizer = CountVectorizer(
lowercase=True,
analyzer=&quot;word&quot;,
token_pattern=r&quot;\b[a-zA-Z]\w+\b&quot;,
stop_words=&quot;english&quot;,
max_df=0.99,
min_df=2,
binary=True,
)
X_train_vectorized = vectorizer.fit_transform(X_train)
vocabulary = vectorizer.get_feature_names_out()
print(f&quot;Frases de entrenamiento: {X_train_vectorized.shape[0]}&quot;)
print(f&quot;Términos del vocabulario: {X_train_vectorized.shape[1]}&quot;)
pd.DataFrame({&quot;term&quot;: vocabulary[:20]})

# ----
# Se ajusta un clasificador que asigne una probabilidad a cada sentimiento posible.
from sklearn.linear_model import LogisticRegression
clf = LogisticRegression(max_iter=1000, random_state=0)
clf.fit(
X_train_vectorized,
y_train,
)

# ----
# Se compara el desempeño de entrenamiento y prueba para detectar una posible brecha
de generalización.
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
# Precisión de entrenamiento:

accuracy_score(
y_true=y_train,
y_pred=clf.predict(X_train_vectorized),
)
# ---
# La precisión por sí sola puede ocultar fallas en clases menos frecuentes.
X_test_vectorized = vectorizer.transform(X_test)
predictions = clf.predict(X_test_vectorized)
test_accuracy = accuracy_score(y_true=y_test, y_pred=predictions)
test_balanced_accuracy = balanced_accuracy_score(y_true=y_test, y_pred=predictions)
test_macro_f1 = f1_score(y_true=y_test, y_pred=predictions, average=&quot;macro&quot;)
test_accuracy, test_balanced_accuracy, test_macro_f1
# ----
# La matriz muestra qué clases confunde el modelo y evita interpretar una única
métrica como evidencia suficiente.
from sklearn.metrics import ConfusionMatrixDisplay
disp = ConfusionMatrixDisplay.from_predictions(
y_test,
predictions,
cmap=&quot;Greens&quot;,
)
disp.figure_.suptitle(&quot;Matriz de confusión&quot;)
print(f&quot;Matriz de confusión:\n{disp.confusion_matrix}&quot;)
#---
# Se guardan el modelo, el vectorizador y las métricas de prueba como evidencia
verificable.
import json
import pickle
with open(&quot;../submission/clf.pkl&quot;, &quot;wb&quot;) as file:
pickle.dump(clf, file)
with open(&quot;../submission/vectorizer.pkl&quot;, &quot;wb&quot;) as file:
pickle.dump(vectorizer, file)
metrics = {
&quot;test_accuracy&quot;: test_accuracy,
&quot;test_balanced_accuracy&quot;: test_balanced_accuracy,
&quot;test_macro_f1&quot;: test_macro_f1,
&quot;test_size&quot;: len(y_test),
}
with open(&quot;../submission/metrics.json&quot;, &quot;w&quot;, encoding=&quot;utf-8&quot;) as file:
json.dump(metrics, file, indent=2)
# ---

# Se comprueba que los objetos almacenados conservan las clases y permiten
interpretar una predicción concreta.
with open(&quot;../submission/clf.pkl&quot;, &quot;rb&quot;) as file:
new_clf = pickle.load(file)
with open(&quot;../submission/vectorizer.pkl&quot;, &quot;rb&quot;) as file:
new_vectorizer = pickle.load(file)
new_predictions = new_clf.predict(new_vectorizer.transform(X_test))
new_predicted_proba = new_clf.predict_proba(new_vectorizer.transform(X_test))
results = pd.DataFrame(
{
&quot;phrase&quot;: X_test.reset_index(drop=True),
&quot;observed_target&quot;: y_test.reset_index(drop=True),
&quot;predicted_target&quot;: new_predictions,
&quot;prediction_probability&quot;: new_predicted_proba.max(axis=1),
}
)
results[&quot;prediction_probability&quot;] = results[&quot;prediction_probability&quot;].round(3)
results.head(10)