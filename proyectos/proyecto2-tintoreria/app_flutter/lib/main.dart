import 'package:material_ui/material_ui.dart';

import 'api.dart' show apiBase;
import 'catalogo.dart';
import 'chat.dart';
import 'pedido.dart';
import 'recomendar.dart';

void main() {
  runApp(const TintoreriaApp());
}

class TintoreriaApp extends StatelessWidget {
  const TintoreriaApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Tintorería fina',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF1F4E79)),
        useMaterial3: true,
      ),
      home: const Inicio(),
    );
  }
}

class Inicio extends StatefulWidget {
  const Inicio({super.key});

  @override
  State<Inicio> createState() => _InicioState();
}

class _InicioState extends State<Inicio> {
  int pestana = 0;

  static const titulos = ['Catálogo', 'Recomendar cuidado', 'Buscar por folio', 'Asistente'];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(titulos[pestana]),
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(18),
          child: Text('API: $apiBase', style: const TextStyle(fontSize: 11)),
        ),
      ),
      body: IndexedStack(
        index: pestana,
        children: [
          const PantallaCatalogo(),
          const PantallaRecomendar(),
          const PantallaFolio(),
          PantallaChat(alIrARecomendar: () => setState(() => pestana = 1)),
        ],
      ),
      bottomNavigationBar: BottomNavigationBar(
        type: BottomNavigationBarType.fixed,
        currentIndex: pestana,
        onTap: (i) => setState(() => pestana = i),
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.list_alt), label: 'Catálogo'),
          BottomNavigationBarItem(icon: Icon(Icons.auto_awesome), label: 'Recomendar'),
          BottomNavigationBarItem(icon: Icon(Icons.search), label: 'Folio'),
          BottomNavigationBarItem(icon: Icon(Icons.chat), label: 'Asistente'),
        ],
      ),
    );
  }
}
