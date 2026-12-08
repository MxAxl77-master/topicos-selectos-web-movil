import 'package:material_ui/material_ui.dart';

import 'api.dart' as api;
import 'etiquetas.dart';
import 'recomendar.dart';

class PantallaConfirmacion extends StatelessWidget {
  final Map<String, dynamic> pedido;
  const PantallaConfirmacion({super.key, required this.pedido});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Pedido registrado')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Icon(Icons.check_circle, color: Colors.green, size: 64),
          const SizedBox(height: 8),
          const Text('Guarda tu folio para dar seguimiento:', textAlign: TextAlign.center),
          SelectableText(
            pedido['folio'],
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.displaySmall,
          ),
          const SizedBox(height: 16),
          TarjetaPedido(pedido: pedido),
          const SizedBox(height: 16),
          OutlinedButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Volver'),
          ),
        ],
      ),
    );
  }
}

class PantallaFolio extends StatefulWidget {
  const PantallaFolio({super.key});

  @override
  State<PantallaFolio> createState() => _PantallaFolioState();
}

class _PantallaFolioState extends State<PantallaFolio> {
  final _folio = TextEditingController();
  Map<String, dynamic>? pedido;
  bool buscando = false;
  String? error;

  @override
  void dispose() {
    _folio.dispose();
    super.dispose();
  }

  Future<void> buscar() async {
    if (_folio.text.trim().isEmpty || buscando) return;
    setState(() {
      buscando = true;
      error = null;
      pedido = null;
    });
    try {
      final encontrado = await api.buscarPedido(_folio.text);
      setState(() => pedido = encontrado);
    } catch (e) {
      setState(() => error = e.toString());
    } finally {
      setState(() => buscando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Row(
          children: [
            Expanded(
              child: TextField(
                controller: _folio,
                textCapitalization: TextCapitalization.characters,
                decoration: const InputDecoration(labelText: 'Folio', border: OutlineInputBorder()),
                onSubmitted: (_) => buscar(),
              ),
            ),
            const SizedBox(width: 8),
            FilledButton(onPressed: buscando ? null : buscar, child: const Text('Buscar')),
          ],
        ),
        const SizedBox(height: 16),
        if (buscando) const Center(child: CircularProgressIndicator()),
        if (error != null) Text(error!, style: const TextStyle(color: Colors.red)),
        if (pedido != null) TarjetaPedido(pedido: pedido!),
      ],
    );
  }
}

class TarjetaPedido extends StatelessWidget {
  final Map<String, dynamic> pedido;
  const TarjetaPedido({super.key, required this.pedido});

  @override
  Widget build(BuildContext context) {
    final prenda = pedido['prenda'] as Map<String, dynamic>;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Card(
          child: ListTile(
            leading: const Icon(Icons.receipt_long),
            title: Text('Folio ${pedido['folio']} · ${etiqueta(pedido['estado'])}'),
            subtitle: Text('Cliente: ${pedido['cliente']}\nRecibido: ${pedido['creado']}\n'
                'Prenda: ${etiqueta(prenda['tipo_prenda'])} de ${etiqueta(prenda['tela']).toLowerCase()}, '
                '${prenda['color']}, mancha: ${prenda['tipo_mancha']}'),
          ),
        ),
        DetalleRecomendacion(datos: pedido),
      ],
    );
  }
}
