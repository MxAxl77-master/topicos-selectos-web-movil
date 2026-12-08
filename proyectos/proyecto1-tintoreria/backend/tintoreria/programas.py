from abc import ABC, abstractmethod


def dias_por_mancha(prenda):
    return 0 if prenda["tipo_mancha"] == "ninguna" else 1


class ProgramaCuidado(ABC):
    @abstractmethod
    def planear(self, prenda: dict) -> dict:
        pass


class LavadoAgua(ProgramaCuidado):
    def planear(self, prenda):
        return {"programa": "lavado_agua", "dias_estimados": 1 + dias_por_mancha(prenda),
                "indicacion": "Lavado a máquina a 30 °C y planchado a vapor."}


class LavadoDelicado(ProgramaCuidado):
    def planear(self, prenda):
        return {"programa": "lavado_delicado", "dias_estimados": 2 + dias_por_mancha(prenda),
                "indicacion": "Lavado a mano en agua fría con jabón neutro y secado en plano."}


class LavadoEnSeco(ProgramaCuidado):
    def planear(self, prenda):
        indicacion = "Limpieza con solvente y planchado de forma."
        if prenda["tiene_forro"]:
            indicacion += " Revisar costuras del forro."
        return {"programa": "lavado_en_seco", "dias_estimados": 2 + dias_por_mancha(prenda),
                "indicacion": indicacion}


class CuidadoArtesanal(ProgramaCuidado):
    def planear(self, prenda):
        return {"programa": "cuidado_artesanal", "dias_estimados": 5 + dias_por_mancha(prenda),
                "indicacion": "Revisión pieza por pieza, desmanchado a mano y empaque protector."}


PROGRAMAS = {
    "lavado_agua": LavadoAgua,
    "lavado_delicado": LavadoDelicado,
    "lavado_en_seco": LavadoEnSeco,
    "cuidado_artesanal": CuidadoArtesanal,
}


def crear_programa(nombre: str) -> ProgramaCuidado:
    return PROGRAMAS[nombre]()
