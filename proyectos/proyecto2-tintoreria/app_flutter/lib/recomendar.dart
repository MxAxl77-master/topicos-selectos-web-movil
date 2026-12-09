import 'package:material_ui/material_ui.dart';

import 'api.dart' as api;
import 'etiquetas.dart';
import 'pedido.dart';

const tiposPrenda = ['camisa', 'pantalon', 'traje', 'vestido', 'abrigo', 'chamarra', 'vestido_novia'];
const telas = ['algodon', 'poliester', 'lino', 'lana', 'seda', 'cachemira', 'piel'];
const colores = ['blanco', 'claro', 'oscuro'];
const manchas = ['ninguna', 'grasa', 'vino', 'tinta', 'sudor'];

class PantallaRecomendar extends StatefulWidget {
  const PantallaRecomendar({super.key});

  @override
  State<PantallaRecomendar> createState() => _PantallaRecomendarState();
}

class _PantallaRecomendarState extends State<PantallaRecomendar> {
  final _formulario = GlobalKey<FormState>();
  final _cliente = TextEditingController();
  final _antiguedad = TextEditingController(text: '2');
  final _valor = TextEditingController(text: '1500');

  String tipoPrenda = 'camisa';
  String tela = 'algodon';
  String color = 'claro';
  String mancha = 'ninguna';
  int suciedad = 2;
  bool adornos = false;
  bool forro = false;

  bool enviando = false;
  String? error;

  @override
  void dispose() {
    _cliente.dispose();
    _antiguedad.dispose();
    _valor.dispose();
    super.dispose();
  }

  Map<String, dynamic> prenda() => {
        'tipo_prenda': tipoPrenda,
        'tela': tela,
        'color': color,
        'tipo_mancha': mancha,
        'nivel_suciedad': suciedad,
        'antiguedad_anios': int.parse(_antiguedad.text),
        'valor_prenda_mxn': int.parse(_valor.text),
        'tiene_adornos': adornos ? 1 : 0,
        'tiene_forro': forro ? 1 : 0,
      };

  Future<void> pedirRecomendacion() async {
    if (!_formulario.currentState!.validate()) return;
    setState(() {
      enviando = true;
      error = null;
    });
    try {
      final datosPrenda = prenda();
      final resultado = await api.recomendar(datosPrenda);
      if (!mounted) return;
      Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => PantallaResultado(
            cliente: _cliente.text.trim(),
            prenda: datosPrenda,
            resultado: resultado,
          ),
        ),
      );
    } catch (e) {
      setState(() => error = e.toString());
    } finally {
      if (mounted) setState(() => enviando = false);
    }
  }

  String? validarEntero(String? valor) {
    final numero = int.tryParse(valor ?? '');
    if (numero == null || numero < 0) return 'Escribe un número entero mayor o igual a 0';
    return null;
  }

  Widget lista(String titulo, String valor, List<String> opciones, ValueChanged<String> alCambiar) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: DropdownButtonFormField<String>(
        initialValue: valor,
        decoration: InputDecoration(labelText: titulo, border: const OutlineInputBorder()),
        items: [
          for (final opcion in opciones) DropdownMenuItem(value: opcion, child: Text(etiqueta(opcion))),
        ],
        onChanged: (nuevo) => alCambiar(nuevo!),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Form(
      key: _formulario,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text('Datos de la prenda', style: Theme.of(context).textTheme.titleLarge),
          const SizedBox(height: 12),
          TextFormField(
            controller: _cliente,
            decoration: const InputDecoration(labelText: 'Nombre del cliente', border: OutlineInputBorder()),
            validator: (v) => (v == null || v.trim().isEmpty) ? 'Escribe el nombre del cliente' : null,
          ),
          const SizedBox(height: 12),
          lista('Tipo de prenda', tipoPrenda, tiposPrenda, (v) => setState(() => tipoPrenda = v)),
          lista('Tela', tela, telas, (v) => setState(() => tela = v)),
          lista('Color', color, colores, (v) => setState(() => color = v)),
          lista('Tipo de mancha', mancha, manchas, (v) => setState(() => mancha = v)),
          DropdownButtonFormField<int>(
            initialValue: suciedad,
            decoration: const InputDecoration(labelText: 'Nivel de suciedad (1 a 5)', border: OutlineInputBorder()),
            items: [for (var n = 1; n <= 5; n++) DropdownMenuItem(value: n, child: Text('$n'))],
            onChanged: (v) => setState(() => suciedad = v!),
          ),
          const SizedBox(height: 12),
          TextFormField(
            controller: _antiguedad,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Antigüedad (años)', border: OutlineInputBorder()),
            validator: validarEntero,
          ),
          const SizedBox(height: 12),
          TextFormField(
            controller: _valor,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Valor de la prenda (MXN)', border: OutlineInputBorder()),
            validator: validarEntero,
          ),
          SwitchListTile(
            title: const Text('Tiene pedrería, lentejuela o encaje'),
            value: adornos,
            onChanged: (v) => setState(() => adornos = v),
          ),
          SwitchListTile(
            title: const Text('Tiene forro'),
            value: forro,
            onChanged: (v) => setState(() => forro = v),
          ),
          const SizedBox(height: 12),
          FilledButton.icon(
            onPressed: enviando ? null : pedirRecomendacion,
            icon: enviando
                ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
                : const Icon(Icons.auto_awesome),
            label: Text(enviando ? 'Consultando…' : 'Obtener recomendación'),
          ),
          if (error != null)
            Padding(
              padding: const EdgeInsets.only(top: 12),
              child: Text(error!, style: const TextStyle(color: Colors.red)),
            ),
        ],
      ),
    );
  }
}

class PantallaResultado extends StatefulWidget {
  final String cliente;
  final Map<String, dynamic> prenda;
  final Map<String, dynamic> resultado;

  const PantallaResultado({super.key, required this.cliente, required this.prenda, required this.resultado});

  @override
  State<PantallaResultado> createState() => _PantallaResultadoState();
}

class _PantallaResultadoState extends State<PantallaResultado> {
  bool registrando = false;
  String? error;

  Future<void> confirmar() async {
    setState(() {
      registrando = true;
      error = null;
    });
    try {
      final pedido = await api.registrarPedido(widget.cliente, widget.prenda);
      if (!mounted) return;
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(builder: (_) => PantallaConfirmacion(pedido: pedido)),
      );
    } catch (e) {
      setState(() => error = e.toString());
    } finally {
      if (mounted) setState(() => registrando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Recomendación')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          DetalleRecomendacion(datos: widget.resultado),
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: registrando ? null : confirmar,
            icon: registrando
                ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
                : const Icon(Icons.check),
            label: Text(registrando ? 'Registrando…' : 'Confirmar y registrar pedido'),
          ),
          if (error != null)
            Padding(
              padding: const EdgeInsets.only(top: 12),
              child: Text(error!, style: const TextStyle(color: Colors.red)),
            ),
        ],
      ),
    );
  }
}

class DetalleRecomendacion extends StatelessWidget {
  final Map<String, dynamic> datos;
  const DetalleRecomendacion({super.key, required this.datos});

  @override
  Widget build(BuildContext context) {
    final ranking = datos['ranking'] as List<dynamic>;
    final plan = datos['plan'] as Map<String, dynamic>;
    final corregido = datos['corregido'] == true;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Card(
          child: ListTile(
            leading: const Icon(Icons.local_laundry_service, size: 36),
            title: Text(etiqueta(datos['programa']), style: Theme.of(context).textTheme.titleLarge),
            subtitle: Text('Programa recomendado · confianza del modelo ${porcentaje(datos['confianza'])}'),
          ),
        ),
        Card(
          color: corregido ? Colors.orange.shade50 : Colors.green.shade50,
          child: ListTile(
            leading: Icon(corregido ? Icons.rule : Icons.verified,
                color: corregido ? Colors.orange.shade800 : Colors.green.shade700),
            title: Text(corregido ? 'Las reglas corrigieron al modelo' : 'Sin corrección por reglas'),
            subtitle: Text(corregido
                ? 'El modelo prefería ${etiqueta(datos['programa_modelo'])}. '
                    'Regla aplicada: ${ranking.first['regla']}'
                : 'La primera opción del modelo cumple todas las reglas.'),
          ),
        ),
        Card(
          child: ListTile(
            leading: const Icon(Icons.event_note),
            title: Text('Plan: ${plan['dias_estimados']} día(s)'),
            subtitle: Text(plan['indicacion']),
          ),
        ),
        const SizedBox(height: 8),
        Text('Ranking de alternativas', style: Theme.of(context).textTheme.titleMedium),
        for (final opcion in ranking)
          ListTile(
            dense: true,
            title: Text('${etiqueta(opcion['programa'])} · ${porcentaje(opcion['probabilidad'])}'),
            subtitle: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                LinearProgressIndicator(value: (opcion['probabilidad'] as num).toDouble()),
                if (opcion['permitido'] != true)
                  Text('Descartado: ${opcion['regla']}', style: const TextStyle(color: Colors.red)),
              ],
            ),
          ),
      ],
    );
  }
}
