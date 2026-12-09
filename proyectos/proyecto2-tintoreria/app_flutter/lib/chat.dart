import 'package:material_ui/material_ui.dart';

import 'api.dart' as api;

class PantallaChat extends StatefulWidget {
  final VoidCallback alIrARecomendar;
  const PantallaChat({super.key, required this.alIrARecomendar});

  @override
  State<PantallaChat> createState() => _PantallaChatState();
}

class _PantallaChatState extends State<PantallaChat> {
  final control = TextEditingController();
  final mensajes = <Map<String, dynamic>>[];
  bool enviando = false;

  @override
  void dispose() {
    control.dispose();
    super.dispose();
  }

  Future<void> enviar() async {
    final texto = control.text.trim();
    if (texto.isEmpty || enviando) return;

    setState(() {
      mensajes.add({'rol': 'cliente', 'texto': texto});
      control.clear();
      enviando = true;
    });

    try {
      final datos = await api.enviarMensaje(texto);
      setState(() => mensajes.add({
            'rol': 'bot',
            'texto': datos['respuesta'] ?? '',
            'intencion': datos['intencion'],
            'accion': datos['accion'],
          }));
    } catch (e) {
      setState(() => mensajes.add({'rol': 'bot', 'texto': e.toString(), 'error': true}));
    } finally {
      setState(() => enviando = false);
    }
  }

  Widget burbuja(Map<String, dynamic> m) {
    final mio = m['rol'] == 'cliente';
    final error = m['error'] == true;
    return Align(
      alignment: mio ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        constraints: const BoxConstraints(maxWidth: 320),
        margin: const EdgeInsets.symmetric(vertical: 4),
        padding: const EdgeInsets.all(10),
        decoration: BoxDecoration(
          color: mio ? Colors.teal.shade50 : (error ? Colors.red.shade50 : Colors.grey.shade200),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (m['intencion'] != null)
              Text('intención: ${m['intencion']}',
                  style: TextStyle(fontSize: 11, color: Colors.grey.shade700)),
            Text(m['texto']),
            if (m['accion'] == 'ir_a_recomendar')
              TextButton.icon(
                onPressed: widget.alIrARecomendar,
                icon: const Icon(Icons.auto_awesome),
                label: const Text('Ir a Recomendar'),
              ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Expanded(
          child: mensajes.isEmpty
              ? const Center(
                  child: Padding(
                    padding: EdgeInsets.all(24),
                    child: Text('Pregúntame por servicios, por tu pedido (con folio) '
                        'o por qué a tu prenda le tocó un programa.', textAlign: TextAlign.center),
                  ),
                )
              : ListView.builder(
                  reverse: true,
                  padding: const EdgeInsets.all(12),
                  itemCount: mensajes.length,
                  itemBuilder: (_, i) => burbuja(mensajes[mensajes.length - 1 - i]),
                ),
        ),
        if (enviando) const LinearProgressIndicator(),
        Padding(
          padding: const EdgeInsets.all(8),
          child: Row(
            children: [
              Expanded(
                child: TextField(
                  controller: control,
                  decoration: const InputDecoration(
                    hintText: 'Escribe tu pregunta…',
                    border: OutlineInputBorder(),
                  ),
                  onSubmitted: (_) => enviar(),
                ),
              ),
              IconButton(
                onPressed: enviando ? null : enviar,
                icon: const Icon(Icons.send),
                tooltip: 'Enviar',
              ),
            ],
          ),
        ),
      ],
    );
  }
}
