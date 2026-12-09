from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent
datos = pd.read_csv(ROOT / "preguntas_cliente.csv")
print(f"Frases: {len(datos)}")
print(datos["intencion"].value_counts().to_string(), end="\n\n")

X_train, X_test, y_train, y_test = train_test_split(
    datos["texto"],
    datos["intencion"],
    test_size=0.25,
    random_state=42,
    stratify=datos["intencion"],
)

pipe = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, strip_accents="unicode")),
    ("clf", LogisticRegression(max_iter=2000)),
])
pipe.fit(X_train, y_train)

prediccion = pipe.predict(X_test)
print("Exactitud con frases de prueba:", round(pipe.score(X_test, y_test), 3))
print(classification_report(y_test, prediccion, zero_division=0))

etiquetas = sorted(datos["intencion"].unique())
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)
print("Matriz de confusión (filas: real, columnas: predicción):")
print(pd.DataFrame(confusion_matrix(y_test, prediccion, labels=etiquetas),
                   index=etiquetas, columns=etiquetas), end="\n\n")

for frase in ["hola", "donde esta mi pedido F89AAE51", "por que a mi folio F89AAE51 le toco ese lavado",
              "que lavado le conviene a mi saco de cachemira", "cuanto cuesta el lavado de un traje",
              "receta de tacos"]:
    print(f"{frase!r:55} → {pipe.predict([frase])[0]}")

salida = ROOT.parent / "backend" / "tintoreria" / "modelo" / "modelo_asistente.joblib"
joblib.dump(pipe, salida)
print("\nGuardado en", salida)
