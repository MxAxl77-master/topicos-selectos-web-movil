import 'package:flutter_test/flutter_test.dart';

import 'package:tintoreria_app/main.dart';

void main() {
  testWidgets('La app muestra las cuatro pestañas y cambia entre ellas', (tester) async {
    await tester.pumpWidget(const TintoreriaApp());

    expect(find.text('Catálogo'), findsWidgets);
    expect(find.text('Recomendar'), findsOneWidget);
    expect(find.text('Folio'), findsOneWidget);
    expect(find.text('Asistente'), findsOneWidget);

    await tester.tap(find.text('Recomendar'));
    await tester.pumpAndSettle();
    expect(find.text('Datos de la prenda'), findsOneWidget);

    await tester.tap(find.text('Folio'));
    await tester.pumpAndSettle();
    expect(find.text('Buscar'), findsOneWidget);

    await tester.tap(find.text('Asistente'));
    await tester.pumpAndSettle();
    expect(find.text('Escribe tu pregunta…'), findsOneWidget);
  });
}
