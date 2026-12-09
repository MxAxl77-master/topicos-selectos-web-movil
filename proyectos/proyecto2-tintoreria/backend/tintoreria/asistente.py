import re
import unicodedata
from pathlib import Path

import joblib

FOLIO = re.compile(r"\b([0-9A-F]{8})\b", re.I)
_ruta = Path(__file__).resolve().parent / "modelo" / "modelo_asistente.joblib"
_modelo = None

NOMBRES = {
    "lavado_agua": "lavado en agua",
    "lavado_delicado": "lavado delicado",
    "lavado_en_seco": "lavado en seco",
    "cuidado_artesanal": "cuidado artesanal",
}


def obtener_modelo():
    global _modelo
    if _modelo is None:
        _modelo = joblib.load(_ruta)
    return _modelo


def sacar_folio(texto):
    m = FOLIO.search(texto or "")
    return m.group(1).upper() if m else None


def sin_acentos(texto):
    return unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode()


def describir_prenda(prenda):
    return f"{prenda['tipo_prenda'].replace('_', ' ')} de {prenda['tela']}"


def explicar(pedido):
    prenda = describir_prenda(pedido["prenda"])
    programa = NOMBRES[pedido["programa"]]
    if pedido["corregido"]:
        primera = pedido["ranking"][0]
        return (f"Para tu {prenda} (folio {pedido['folio']}), el modelo propuso "
                f"{NOMBRES[pedido['programa_modelo']]} con {primera['probabilidad']:.0%} de probabilidad, "
                f"pero la regla «{primera['regla'].rstrip('.')}» lo impide. Por eso quedó {programa}, "
                f"la siguiente opción permitida del ranking.")
    return (f"Para tu {prenda} (folio {pedido['folio']}), el modelo eligió {programa} "
            f"con {pedido['confianza']:.0%} de confianza y esa opción cumple todas las reglas del negocio.")


def responder(texto, buscar_pedido=None, listar_servicios=None):
    texto = (texto or "").strip()
    if not texto:
        return {"intencion": "no_se", "respuesta": "Escríbeme una pregunta sobre tu pedido o nuestros servicios.",
                "folio": None}

    intencion = obtener_modelo().predict([texto])[0]
    folio = sacar_folio(texto)
    salida = {"intencion": intencion, "folio": folio}

    if intencion == "saludo":
        salida["respuesta"] = ("Hola, soy el asistente de la Tintorería fina. Puedo mostrarte servicios y precios, "
                               "decirte cómo va tu pedido con el folio o explicarte el programa que le tocó a tu prenda.")

    elif intencion == "buscar_servicio":
        servicios = listar_servicios(texto) if listar_servicios else []
        if not servicios:
            salida["respuesta"] = "Aún no hay servicios cargados en el catálogo."
        else:
            lista = "; ".join(f"{s['nombre']} (${s['precio']}, {s['dias_entrega']} día(s))" for s in servicios[:5])
            salida["respuesta"] = f"Esto tenemos en el catálogo: {lista}."
            salida["servicios"] = servicios[:5]

    elif intencion in ("rastreo_folio", "explicar_recomendacion"):
        if not folio:
            salida["respuesta"] = "Pásame el folio de tu pedido (8 caracteres, por ejemplo F89AAE51) y te ayudo."
        else:
            pedido = buscar_pedido(folio) if buscar_pedido else None
            if not pedido:
                salida["respuesta"] = f"No encontré el folio {folio} en el sistema. Revisa que esté bien escrito."
            elif intencion == "rastreo_folio":
                salida["respuesta"] = (
                    f"El pedido {folio} de {pedido['cliente']} ({describir_prenda(pedido['prenda'])}) "
                    f"está en estado «{pedido['estado']}». Programa: {NOMBRES[pedido['programa']]}, "
                    f"listo en unos {pedido['plan']['dias_estimados']} día(s) desde que se recibió ({pedido['creado']}).")
                salida["pedido"] = pedido
            else:
                salida["respuesta"] = explicar(pedido)
                salida["pedido"] = pedido

    elif intencion == "pedir_recomendacion":
        salida["respuesta"] = ("El programa de cuidado lo decide el recomendador (modelo + reglas) con los datos de tu "
                               "prenda: tipo, tela, color, mancha, antigüedad, valor, adornos y forro. Abre la pestaña "
                               "«Recomendar», llena el formulario y te dará el programa y por qué.")
        salida["accion"] = "ir_a_recomendar"

    else:
        salida["respuesta"] = ("Eso se sale de lo que puedo atender. Pregúntame por nuestros servicios, "
                               "el estado de un pedido con su folio o el programa de cuidado de tu prenda.")

    return salida
