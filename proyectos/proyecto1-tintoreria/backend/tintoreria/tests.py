import json

from django.test import TestCase

from .models import Pedido

ABRIGO_CACHEMIRA = {
    "tipo_prenda": "abrigo", "tela": "cachemira", "color": "claro", "tipo_mancha": "vino",
    "nivel_suciedad": 2, "antiguedad_anios": 11, "valor_prenda_mxn": 4373,
    "tiene_adornos": 0, "tiene_forro": 0,
}
TRAJE_LANA = {
    "tipo_prenda": "traje", "tela": "lana", "color": "oscuro", "tipo_mancha": "grasa",
    "nivel_suciedad": 3, "antiguedad_anios": 4, "valor_prenda_mxn": 4500,
    "tiene_adornos": 0, "tiene_forro": 1,
}


class PruebasTintoreria(TestCase):
    fixtures = ["servicios"]

    def post_json(self, url, datos):
        return self.client.post(url, data=json.dumps(datos), content_type="application/json")

    def test_listado_y_detalle_del_catalogo(self):
        lista = self.client.get("/tintoreria/servicios/").json()["servicios"]
        self.assertEqual(len(lista), 13)
        detalle = self.client.get(f"/tintoreria/servicios/{lista[0]['id']}/").json()
        self.assertIn("descripcion", detalle)
        self.assertEqual(self.client.get("/tintoreria/servicios/999/").status_code, 404)

    def test_recomendacion_sin_correccion(self):
        datos = self.post_json("/tintoreria/recomendar/", TRAJE_LANA).json()
        self.assertEqual(datos["programa"], "lavado_en_seco")
        self.assertFalse(datos["corregido"])
        self.assertEqual(len(datos["ranking"]), 4)

    def test_las_reglas_corrigen_al_modelo(self):
        datos = self.post_json("/tintoreria/recomendar/", ABRIGO_CACHEMIRA).json()
        self.assertEqual(datos["programa_modelo"], "lavado_agua")
        self.assertTrue(datos["corregido"])
        self.assertNotEqual(datos["programa"], "lavado_agua")
        self.assertIn("cachemira", datos["motivo"])

    def test_validaciones(self):
        self.assertEqual(self.post_json("/tintoreria/recomendar/", {"tela": "seda"}).status_code, 400)
        malo = dict(TRAJE_LANA, tela="nylon")
        self.assertEqual(self.post_json("/tintoreria/recomendar/", malo).status_code, 400)
        malo = dict(TRAJE_LANA, valor_prenda_mxn="abc")
        self.assertEqual(self.post_json("/tintoreria/recomendar/", malo).status_code, 400)
        self.assertEqual(self.client.get("/tintoreria/recomendar/").status_code, 405)

    def test_registrar_y_consultar_por_folio(self):
        respuesta = self.post_json("/tintoreria/pedidos/", dict(ABRIGO_CACHEMIRA, cliente="Ana"))
        self.assertEqual(respuesta.status_code, 201)
        folio = respuesta.json()["folio"]
        self.assertEqual(Pedido.objects.count(), 1)

        pedido = self.client.get(f"/tintoreria/pedidos/{folio}/").json()
        self.assertEqual(pedido["cliente"], "Ana")
        self.assertTrue(pedido["corregido"])
        self.assertEqual(self.client.get("/tintoreria/pedidos/NOEXISTE/").status_code, 404)

    def test_pedido_sin_cliente(self):
        self.assertEqual(self.post_json("/tintoreria/pedidos/", TRAJE_LANA).status_code, 400)
