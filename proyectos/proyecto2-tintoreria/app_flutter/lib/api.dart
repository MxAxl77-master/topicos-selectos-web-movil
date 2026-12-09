import 'dart:convert';

import 'package:http/http.dart' as http;

const String apiBase = String.fromEnvironment(
  'API_BASE',
  defaultValue: 'http://127.0.0.1:8000/tintoreria',
);

class ApiError implements Exception {
  final String mensaje;
  ApiError(this.mensaje);

  @override
  String toString() => mensaje;
}

Future<Map<String, dynamic>> _revisar(Future<http.Response> peticion) async {
  final http.Response respuesta;
  try {
    respuesta = await peticion.timeout(const Duration(seconds: 10));
  } catch (e) {
    throw ApiError('No se pudo conectar con el servidor ($apiBase). '
        'Revisa que Django esté encendido y que la URL base sea correcta.');
  }

  final Map<String, dynamic> datos;
  try {
    datos = jsonDecode(utf8.decode(respuesta.bodyBytes)) as Map<String, dynamic>;
  } catch (e) {
    throw ApiError('Respuesta inesperada del servidor (código ${respuesta.statusCode}).');
  }

  if (respuesta.statusCode >= 400) {
    throw ApiError(datos['error']?.toString() ?? 'Error ${respuesta.statusCode}');
  }
  return datos;
}

Future<Map<String, dynamic>> _get(String ruta) =>
    _revisar(http.get(Uri.parse('$apiBase$ruta')));

Future<Map<String, dynamic>> _post(String ruta, Map<String, dynamic> cuerpo) =>
    _revisar(http.post(
      Uri.parse('$apiBase$ruta'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode(cuerpo),
    ));

Future<List<dynamic>> obtenerServicios() async =>
    (await _get('/servicios/'))['servicios'] as List<dynamic>;

Future<Map<String, dynamic>> obtenerServicio(int id) => _get('/servicios/$id/');

Future<Map<String, dynamic>> recomendar(Map<String, dynamic> prenda) =>
    _post('/recomendar/', prenda);

Future<Map<String, dynamic>> registrarPedido(String cliente, Map<String, dynamic> prenda) =>
    _post('/pedidos/', {'cliente': cliente, ...prenda});

Future<Map<String, dynamic>> buscarPedido(String folio) =>
    _get('/pedidos/${Uri.encodeComponent(folio.trim().toUpperCase())}/');

Future<Map<String, dynamic>> enviarMensaje(String mensaje) =>
    _post('/asistente/', {'mensaje': mensaje});
