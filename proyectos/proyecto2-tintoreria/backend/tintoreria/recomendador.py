from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from .reglas import regla_que_lo_impide

RUTA_MODELO = Path(__file__).resolve().parent / "modelo" / "modelo_cuidado.joblib"

CAMPOS_NUMERICOS = ["nivel_suciedad", "antiguedad_anios", "valor_prenda_mxn", "tiene_adornos", "tiene_forro"]
CAMPOS_TEXTO = ["tipo_prenda", "tela", "color", "tipo_mancha"]
CAMPOS = CAMPOS_NUMERICOS + CAMPOS_TEXTO

OPCIONES = {
    "tipo_prenda": ["camisa", "pantalon", "traje", "vestido", "abrigo", "chamarra", "vestido_novia"],
    "tela": ["algodon", "poliester", "lino", "lana", "seda", "cachemira", "piel"],
    "color": ["blanco", "claro", "oscuro"],
    "tipo_mancha": ["ninguna", "grasa", "vino", "tinta", "sudor"],
}


@dataclass(frozen=True)
class Recomendacion:
    programa: str
    confianza: float
    corregido: bool
    programa_modelo: str
    motivo: str
    ranking: list


class RecomendadorIA(ABC):
    @abstractmethod
    def sugerir(self, prenda: dict) -> Recomendacion:
        pass


class RecomendadorArbol(RecomendadorIA):
    def __init__(self, ruta=RUTA_MODELO):
        self._modelo = joblib.load(ruta)

    def sugerir(self, prenda):
        datos = pd.DataFrame([prenda], columns=CAMPOS)
        probabilidades = self._modelo.predict_proba(datos)[0]
        orden = sorted(zip(self._modelo.classes_, probabilidades), key=lambda par: -par[1])

        ranking = []
        for programa, probabilidad in orden:
            regla = regla_que_lo_impide(programa, prenda)
            ranking.append({
                "programa": str(programa),
                "probabilidad": round(float(probabilidad), 3),
                "permitido": regla is None,
                "regla": regla,
            })

        preferido = ranking[0]
        for opcion in ranking:
            if opcion["permitido"]:
                corregido = opcion["programa"] != preferido["programa"]
                motivo = f"árbol de decisión, confianza {opcion['probabilidad']:.0%}"
                if corregido:
                    motivo += f"; se descartó {preferido['programa']}: {preferido['regla']}"
                return Recomendacion(opcion["programa"], opcion["probabilidad"], corregido,
                                     preferido["programa"], motivo, ranking)

        return Recomendacion("cuidado_artesanal", 0.0, True, preferido["programa"],
                             "ningún programa sugerido era posible", ranking)


@lru_cache(maxsize=1)
def obtener_recomendador() -> RecomendadorIA:
    return RecomendadorArbol()
