import 'package:material_ui/material_ui.dart';

import 'api.dart' as api;
import 'etiquetas.dart';

class PantallaCatalogo extends StatefulWidget {
  const PantallaCatalogo({super.key});

  @override
  State<PantallaCatalogo> createState() => _PantallaCatalogoState();
}

class _PantallaCatalogoState extends State<PantallaCatalogo> {
  List<dynamic> servicios = [];
  String busqueda = '';
  bool cargando = true;
  String? error;

  @override
  void initState() {
    super.initState();
    cargar();
  }

  Future<void> cargar() async {
    setState(() {
      cargando = true;
      error = null;
    });
    try {
      final lista = await api.obtenerServicios();
      setState(() => servicios = lista);
    } catch (e) {
      setState(() => error = e.toString());
    } finally {
      setState(() => cargando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (cargando) return const Center(child: CircularProgressIndicator());
    if (error != null) return MensajeError(mensaje: error!, alReintentar: cargar);

    final texto = busqueda.toLowerCase();
    final filtrados = servicios.where((s) {
      return s['nombre'].toString().toLowerCase().contains(texto) ||
          etiqueta(s['programa']).toLowerCase().contains(texto);
    }).toList();

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(12),
          child: TextField(
            decoration: const InputDecoration(
              prefixIcon: Icon(Icons.search),
              hintText: 'Buscar servicio o programa…',
              border: OutlineInputBorder(),
            ),
            onChanged: (valor) => setState(() => busqueda = valor),
          ),
        ),
        Expanded(
          child: filtrados.isEmpty
              ? const Center(child: Text('No hay servicios que coincidan.'))
              : ListView.builder(
                  itemCount: filtrados.length,
                  itemBuilder: (context, i) {
                    final s = filtrados[i];
                    return Card(
                      margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                      child: ListTile(
                        leading: const Icon(Icons.dry_cleaning),
                        title: Text(s['nombre']),
                        subtitle: Text(etiqueta(s['programa'])),
                        trailing: Text('\$${s['precio']}'),
                        onTap: () => Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) => PantallaDetalleServicio(id: s['id']),
                          ),
                        ),
                      ),
                    );
                  },
                ),
        ),
      ],
    );
  }
}

class PantallaDetalleServicio extends StatelessWidget {
  final int id;
  const PantallaDetalleServicio({super.key, required this.id});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Detalle del servicio')),
      body: FutureBuilder<Map<String, dynamic>>(
        future: api.obtenerServicio(id),
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return MensajeError(mensaje: snapshot.error.toString());
          }
          final s = snapshot.data!;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(s['nombre'], style: Theme.of(context).textTheme.headlineSmall),
              const SizedBox(height: 12),
              Text(s['descripcion']),
              const Divider(height: 32),
              ListTile(
                leading: const Icon(Icons.local_laundry_service),
                title: const Text('Programa de cuidado'),
                subtitle: Text(etiqueta(s['programa'])),
              ),
              ListTile(
                leading: const Icon(Icons.payments),
                title: const Text('Precio'),
                subtitle: Text('\$${s['precio']} MXN'),
              ),
              ListTile(
                leading: const Icon(Icons.event),
                title: const Text('Entrega'),
                subtitle: Text('${s['dias_entrega']} día(s)'),
              ),
            ],
          );
        },
      ),
    );
  }
}

class MensajeError extends StatelessWidget {
  final String mensaje;
  final VoidCallback? alReintentar;
  const MensajeError({super.key, required this.mensaje, this.alReintentar});

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.cloud_off, size: 48, color: Colors.red),
            const SizedBox(height: 12),
            Text(mensaje, textAlign: TextAlign.center),
            if (alReintentar != null) ...[
              const SizedBox(height: 12),
              FilledButton(onPressed: alReintentar, child: const Text('Reintentar')),
            ],
          ],
        ),
      ),
    );
  }
}
