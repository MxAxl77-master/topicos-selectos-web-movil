import 'package:flutter_test/flutter_test.dart';

import 'package:tintoreria_app/main.dart';

void main() {
  testWidgets('La app muestra las tres pestañas y cambia entre ellas', (tester) async {
    await tester.pumpWidget(const TintoreriaApp());

    expect(find.text('Catálogo'), findsWidgets);
    expect(find.text('Recomendar'), findsOneWidget);
    expect(find.text('Folio'), findsOneWidget);

    await tester.tap(find.text('Recomendar'));
    await tester.pumpAndSettle();
    expect(find.text('Datos de la prenda'), findsOneWidget);

    await tester.tap(find.text('Folio'));
    await tester.pumpAndSettle();
    expect(find.text('Buscar'), findsOneWidget);
  });
}
