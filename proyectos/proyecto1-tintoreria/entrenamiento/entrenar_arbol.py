import argparse
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier, export_text

NUMERICAS = ["nivel_suciedad", "antiguedad_anios", "valor_prenda_mxn", "tiene_adornos", "tiene_forro"]
CATEGORICAS = ["tipo_prenda", "tela", "color", "tipo_mancha"]
OBJETIVO = "programa_cuidado"

CARPETA = Path(__file__).resolve().parent
MODELO_DJANGO = CARPETA.parent / "backend" / "tintoreria" / "modelo" / "modelo_cuidado.joblib"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--datos", default=CARPETA / "prendas_cuidado.csv")
    parser.add_argument("--profundidad", type=int, default=8)
    parser.add_argument("--salida", default=MODELO_DJANGO)
    args = parser.parse_args()

    datos = pd.read_csv(args.datos)
    x = datos[NUMERICAS + CATEGORICAS]
    y = datos[OBJETIVO]
    print(f"Prendas: {len(datos)}")

    x_entreno, x_prueba, y_entreno, y_prueba = train_test_split(
        x, y, test_size=0.2, stratify=y, random_state=42
    )

    preparacion = ColumnTransformer([
        ("numericas", "passthrough", NUMERICAS),
        ("categoricas", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
    ])

    modelo = Pipeline([
        ("preparacion", preparacion),
        ("arbol", DecisionTreeClassifier(
            max_depth=args.profundidad, min_samples_leaf=5, random_state=42
        )),
    ])

    modelo.fit(x_entreno, y_entreno)

    prediccion = modelo.predict(x_prueba)
    print(f"Exactitud con datos de prueba: {(prediccion == y_prueba).mean():.1%}\n")
    print(classification_report(y_prueba, prediccion, digits=3))

    etiquetas = sorted(y.unique())
    pd.set_option("display.width", 150)
    pd.set_option("display.max_columns", None)
    print("Matriz de confusión (filas: real, columnas: predicción):")
    print(pd.DataFrame(
        confusion_matrix(y_prueba, prediccion, labels=etiquetas),
        index=etiquetas, columns=etiquetas,
    ), end="\n\n")

    nombres = list(modelo.named_steps["preparacion"].get_feature_names_out())
    nombres = [n.split("__", 1)[1] for n in nombres]
    print("Primeros niveles del árbol:")
    print(export_text(modelo.named_steps["arbol"], feature_names=nombres, max_depth=3))

    joblib.dump(modelo, args.salida)
    print(f"Modelo guardado en {args.salida}")


if __name__ == "__main__":
    main()
