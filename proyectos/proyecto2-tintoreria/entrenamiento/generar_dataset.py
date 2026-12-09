"""Genera un dataset sintético de prendas con el programa de cuidado recomendado.

Adaptado de proyectos/dataset-medios/generar_dataset.py (apuntes del curso).
Cada fila es una prenda que llega a la tintorería. La etiqueta
(programa_cuidado) se calcula en dos pasos, igual que en el ejemplo de clase:

1. Qué programas son posibles (reglas del negocio: tela, adornos, antigüedad...).
2. Cuál de los posibles conviene más (un costo: menor es mejor).

Después se agrega ruido para que se parezca a decisiones humanas.

Uso:
    python generar_dataset.py
    python generar_dataset.py --filas 8000 --semilla 7 --salida prendas.csv
"""

import argparse
import csv
import math
import random
from pathlib import Path

PROGRAMAS = ("lavado_agua", "lavado_delicado", "lavado_en_seco", "cuidado_artesanal")

PRENDAS = (
    ("camisa", 0.25), ("pantalon", 0.18), ("traje", 0.15), ("vestido", 0.15),
    ("abrigo", 0.10), ("chamarra", 0.10), ("vestido_novia", 0.07),
)
TELAS_POR_PRENDA = {
    "camisa": (("algodon", 0.5), ("lino", 0.2), ("poliester", 0.2), ("seda", 0.1)),
    "pantalon": (("algodon", 0.4), ("poliester", 0.3), ("lana", 0.2), ("lino", 0.1)),
    "traje": (("lana", 0.6), ("poliester", 0.2), ("lino", 0.1), ("cachemira", 0.1)),
    "vestido": (("seda", 0.35), ("poliester", 0.3), ("algodon", 0.2), ("lino", 0.15)),
    "abrigo": (("lana", 0.5), ("cachemira", 0.3), ("poliester", 0.2)),
    "chamarra": (("piel", 0.5), ("poliester", 0.3), ("algodon", 0.2)),
    "vestido_novia": (("seda", 0.6), ("poliester", 0.4)),
}
COLORES = (("blanco", 0.25), ("claro", 0.35), ("oscuro", 0.40))
MANCHAS = (("ninguna", 0.40), ("grasa", 0.20), ("vino", 0.15), ("tinta", 0.10), ("sudor", 0.15))

VALOR_TIPICO = {
    "camisa": 700, "pantalon": 800, "traje": 4500, "vestido": 2500,
    "abrigo": 5000, "chamarra": 3500, "vestido_novia": 18000,
}
PROB_ADORNOS = {"vestido": 0.15, "vestido_novia": 0.70}
PROB_FORRO = {"traje": 0.9, "abrigo": 0.9, "vestido": 0.4, "vestido_novia": 0.8, "chamarra": 0.5}

COLUMNAS = [
    "id_prenda", "tipo_prenda", "tela", "color", "tipo_mancha", "nivel_suciedad",
    "antiguedad_anios", "valor_prenda_mxn", "tiene_adornos", "tiene_forro",
    "programa_cuidado",
]


def elegir(rng, opciones):
    valores, pesos = zip(*opciones)
    return rng.choices(valores, weights=pesos, k=1)[0]


def generar_prenda(rng):
    tipo = elegir(rng, PRENDAS)

    if rng.random() < 0.03:
        antiguedad = rng.randint(25, 60)
    else:
        antiguedad = rng.randint(0, 12)

    valor = rng.lognormvariate(math.log(VALOR_TIPICO[tipo]), 0.5)

    return {
        "tipo_prenda": tipo,
        "tela": elegir(rng, TELAS_POR_PRENDA[tipo]),
        "color": elegir(rng, COLORES),
        "tipo_mancha": elegir(rng, MANCHAS),
        "nivel_suciedad": rng.randint(1, 5),
        "antiguedad_anios": antiguedad,
        "valor_prenda_mxn": round(min(max(valor, 150), 60000)),
        "tiene_adornos": int(rng.random() < PROB_ADORNOS.get(tipo, 0.03)),
        "tiene_forro": int(rng.random() < PROB_FORRO.get(tipo, 0.05)),
    }


def es_posible(programa, p):
    if p["tela"] == "piel" and programa != "cuidado_artesanal":
        return False
    if p["tipo_prenda"] == "vestido_novia" and programa != "cuidado_artesanal":
        return False
    if programa == "lavado_agua":
        if p["tela"] in ("lana", "cachemira", "seda"):
            return False
        if p["valor_prenda_mxn"] >= 10000:
            return False
    if programa in ("lavado_agua", "lavado_en_seco"):
        if p["tiene_adornos"]:
            return False
        if p["antiguedad_anios"] >= 25:
            return False
    return True


def costo(programa, p, rng):
    total = {"lavado_agua": 1.0, "lavado_delicado": 2.0,
             "lavado_en_seco": 2.5, "cuidado_artesanal": 5.0}[programa]

    if p["tipo_prenda"] in ("traje", "abrigo"):
        total += {"lavado_agua": 3.0, "lavado_delicado": 2.0}.get(programa, 0)
    if p["tiene_forro"]:
        total += {"lavado_agua": 2.0, "lavado_delicado": 0.5}.get(programa, 0)

    if p["tela"] in ("seda", "cachemira"):
        total += {"lavado_en_seco": 0.8}.get(programa, 0)
    if p["tela"] == "lino":
        total += {"lavado_agua": 0.8}.get(programa, 0)

    mancha = p["tipo_mancha"]
    if mancha == "grasa":
        total += {"lavado_en_seco": -1.0, "lavado_agua": 0.5}.get(programa, 0)
    elif mancha == "sudor":
        total += {"lavado_agua": -0.5, "lavado_en_seco": 1.0}.get(programa, 0)
    elif mancha in ("vino", "tinta"):
        if p["valor_prenda_mxn"] > 5000 or p["tela"] == "seda":
            total += {"cuidado_artesanal": -2.5}.get(programa, 0)
        else:
            total += {"lavado_agua": 0.7}.get(programa, 0)

    if p["nivel_suciedad"] >= 4:
        total += {"lavado_agua": -0.5, "lavado_delicado": 0.5}.get(programa, 0)
    if p["color"] == "blanco" and p["tela"] == "algodon":
        total += {"lavado_agua": -0.5}.get(programa, 0)

    if p["valor_prenda_mxn"] >= 8000:
        total += {"cuidado_artesanal": -2.0}.get(programa, 0)

    return total * rng.gauss(1.0, 0.08)


def recomendar(p, rng, ruido_etiqueta):
    posibles = [prog for prog in PROGRAMAS if es_posible(prog, p)]
    mejor = min(posibles, key=lambda prog: costo(prog, p, rng))
    if len(posibles) > 1 and rng.random() < ruido_etiqueta:
        mejor = rng.choice([prog for prog in posibles if prog != mejor])
    return mejor


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--filas", type=int, default=6000)
    parser.add_argument("--semilla", type=int, default=42)
    parser.add_argument("--ruido", type=float, default=0.03,
                        help="proporción de etiquetas cambiadas por otro programa posible (0.03 = 3%%)")
    parser.add_argument("--salida", default=Path(__file__).resolve().parent / "prendas_cuidado.csv")
    args = parser.parse_args()

    rng = random.Random(args.semilla)
    conteo = {prog: 0 for prog in PROGRAMAS}

    with open(args.salida, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS)
        escritor.writeheader()
        for i in range(1, args.filas + 1):
            prenda = generar_prenda(rng)
            programa = recomendar(prenda, rng, args.ruido)
            conteo[programa] += 1
            escritor.writerow({"id_prenda": f"PRE-{i:05d}", **prenda, "programa_cuidado": programa})

    print(f"Se escribieron {args.filas} filas en {args.salida}")
    for programa, n in conteo.items():
        print(f"  {programa:<18} {n:>5}  ({n / args.filas:.1%})")


if __name__ == "__main__":
    main()
