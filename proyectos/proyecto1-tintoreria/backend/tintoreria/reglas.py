TELAS_SIN_AGUA = ("lana", "cachemira", "seda")
VALOR_MAXIMO_AGUA = 10000
ANTIGUEDAD_VINTAGE = 25


def regla_que_lo_impide(programa, prenda):
    if prenda["tela"] == "piel" and programa != "cuidado_artesanal":
        return "La piel solo se limpia con cuidado artesanal."
    if prenda["tipo_prenda"] == "vestido_novia" and programa != "cuidado_artesanal":
        return "Los vestidos de novia solo reciben cuidado artesanal."

    if programa == "lavado_agua":
        if prenda["tela"] in TELAS_SIN_AGUA:
            return f"La {prenda['tela']} se encoge o se deforma en lavado con agua."
        if prenda["valor_prenda_mxn"] >= VALOR_MAXIMO_AGUA:
            return f"Prendas de ${VALOR_MAXIMO_AGUA:,} o más no van a lavado en agua."

    if programa in ("lavado_agua", "lavado_en_seco"):
        if prenda["tiene_adornos"]:
            return "La pedrería, lentejuela o encaje se dañan en máquina y con solventes."
        if prenda["antiguedad_anios"] >= ANTIGUEDAD_VINTAGE:
            return (f"Una prenda de {ANTIGUEDAD_VINTAGE} años o más (vintage) solo admite "
                    "lavado delicado o cuidado artesanal.")

    return None


def es_posible(programa, prenda):
    return regla_que_lo_impide(programa, prenda) is None
