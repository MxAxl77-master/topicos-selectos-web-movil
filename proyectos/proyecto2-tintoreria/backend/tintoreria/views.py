import json
import re
import uuid

from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .asistente import responder as responder_asistente
from .asistente import sin_acentos
from .models import Pedido, Servicio
from .programas import crear_programa
from .recomendador import CAMPOS, CAMPOS_NUMERICOS, CAMPOS_TEXTO, OPCIONES, obtener_recomendador


def responder(datos, status=200):
    return JsonResponse(datos, status=status, json_dumps_params={"ensure_ascii": False})


@require_GET
def servicios(request):
    lista = list(Servicio.objects.order_by("nombre").values(
        "id", "nombre", "programa", "precio", "dias_entrega"))
    return responder({"servicios": lista})


@require_GET
def servicio_detalle(request, servicio_id):
    servicio = Servicio.objects.filter(id=servicio_id).values().first()
    if servicio is None:
        return responder({"error": "servicio no encontrado"}, status=404)
    return responder(servicio)


def leer_prenda(request):
    try:
        datos = json.loads(request.body)
    except json.JSONDecodeError:
        return None, responder({"error": "el cuerpo debe ser JSON"}, status=400)

    faltantes = [campo for campo in CAMPOS if campo not in datos]
    if faltantes:
        return None, responder({"error": "faltan campos", "campos": faltantes}, status=400)

    prenda = {}
    for campo in CAMPOS_TEXTO:
        if datos[campo] not in OPCIONES[campo]:
            return None, responder({"error": f"valor no válido en {campo}",
                                    "permitidos": OPCIONES[campo]}, status=400)
        prenda[campo] = datos[campo]

    for campo in CAMPOS_NUMERICOS:
        try:
            prenda[campo] = float(datos[campo])
        except (TypeError, ValueError):
            return None, responder({"error": f"el campo {campo} debe ser un número"}, status=400)
        if prenda[campo] < 0:
            return None, responder({"error": f"el campo {campo} no puede ser negativo"}, status=400)

    return prenda, None


def calcular(prenda):
    recomendacion = obtener_recomendador().sugerir(prenda)
    plan = crear_programa(recomendacion.programa).planear(prenda)
    return {
        "programa": recomendacion.programa,
        "confianza": recomendacion.confianza,
        "corregido": recomendacion.corregido,
        "programa_modelo": recomendacion.programa_modelo,
        "motivo": recomendacion.motivo,
        "ranking": recomendacion.ranking,
        "plan": plan,
    }


@csrf_exempt
@require_POST
def recomendar(request):
    prenda, error = leer_prenda(request)
    if error:
        return error
    return responder(calcular(prenda))


def nuevo_folio():
    return uuid.uuid4().hex[:8].upper()


def pedido_a_dict(pedido):
    return {
        "folio": pedido.folio,
        "cliente": pedido.cliente,
        "estado": pedido.estado,
        "creado": timezone.localtime(pedido.creado).strftime("%Y-%m-%d %H:%M"),
        "prenda": pedido.prenda,
        "programa": pedido.programa,
        "confianza": pedido.confianza,
        "corregido": pedido.corregido,
        "programa_modelo": pedido.programa_modelo,
        "motivo": pedido.motivo,
        "ranking": pedido.ranking,
        "plan": pedido.plan,
    }


@csrf_exempt
@require_POST
def registrar_pedido(request):
    prenda, error = leer_prenda(request)
    if error:
        return error
    cliente = json.loads(request.body).get("cliente", "").strip()
    if not cliente:
        return responder({"error": "falta el nombre del cliente"}, status=400)

    resultado = calcular(prenda)
    pedido = Pedido.objects.create(folio=nuevo_folio(), cliente=cliente, prenda=prenda, **resultado)
    return responder(pedido_a_dict(pedido), status=201)


@require_GET
def pedido_por_folio(request, folio):
    pedido = Pedido.objects.filter(folio=folio.upper()).first()
    if pedido is None:
        return responder({"error": "pedido no encontrado"}, status=404)
    return responder(pedido_a_dict(pedido))


@csrf_exempt
@require_POST
def asistente(request):
    try:
        cuerpo = json.loads(request.body)
    except json.JSONDecodeError:
        return responder({"error": "el cuerpo debe ser JSON"}, status=400)

    texto = cuerpo.get("mensaje") or cuerpo.get("texto") or ""

    def buscar_pedido(folio):
        pedido = Pedido.objects.filter(folio=folio).first()
        return pedido_a_dict(pedido) if pedido else None

    def listar_servicios(texto):
        servicios = list(Servicio.objects.order_by("precio").values(
            "id", "nombre", "descripcion", "programa", "precio", "dias_entrega"))
        palabras = [p for p in re.findall(r"\w+", sin_acentos(texto.lower())) if len(p) >= 4]
        encontrados = [s for s in servicios
                       if any(p in sin_acentos(f"{s['nombre']} {s['descripcion']}".lower()) for p in palabras)]
        return encontrados or servicios

    salida = responder_asistente(texto, buscar_pedido=buscar_pedido, listar_servicios=listar_servicios)
    return responder(salida)
