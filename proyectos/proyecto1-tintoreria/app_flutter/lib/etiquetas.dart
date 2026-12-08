const Map<String, String> _textos = {
  'lavado_agua': 'Lavado en agua',
  'lavado_delicado': 'Lavado delicado',
  'lavado_en_seco': 'Lavado en seco',
  'cuidado_artesanal': 'Cuidado artesanal',
  'pantalon': 'Pantalón',
  'vestido_novia': 'Vestido de novia',
  'algodon': 'Algodón',
  'poliester': 'Poliéster',
};

String etiqueta(String clave) {
  final texto = _textos[clave] ?? clave.replaceAll('_', ' ');
  return texto[0].toUpperCase() + texto.substring(1);
}

String porcentaje(num valor) => '${(valor * 100).round()} %';
