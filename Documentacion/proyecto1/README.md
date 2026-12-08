# Proyecto 1 — Tintorería fina: datos y recomendador

**Alumno:** Axel Yael Zambrano Flores · **No. de control:** 22121311
**Asignación** (tabla «Asignación de problemas», fila 29): *Tintorería fina*. El recomendador decide el **programa de cuidado de la prenda**.

Código: [`proyectos/proyecto1-tintoreria/`](../../proyectos/proyecto1-tintoreria/) · Análisis de patrones: [`ANALISIS_PATRONES.md`](ANALISIS_PATRONES.md) · Capturas: [`capturas/`](capturas/)

El sistema recibe los datos de una prenda (tipo, tela, color, mancha, suciedad, antigüedad, valor, adornos y forro). Un **árbol de decisión** propone un programa de cuidado y unas **reglas del negocio** descartan lo que dañaría la prenda. El resultado se registra como un **pedido con folio**. Django + SQLite es el backend (monolito) y Flutter el cliente, que solo consume JSON.

Programas que puede recomendar: `lavado_agua`, `lavado_delicado`, `lavado_en_seco` y `cuidado_artesanal`.

## Estructura del código

```text
proyectos/proyecto1-tintoreria/
├── requirements.txt              dependencias de Python (pip freeze)
├── .gitignore                    excluye .venv/, db.sqlite3 y __pycache__/
├── entrenamiento/                se ejecuta a mano, fuera de Django
│   ├── generar_dataset.py        genera prendas_cuidado.csv (6 000 prendas)
│   ├── prendas_cuidado.csv       datos de entrenamiento
│   └── entrenar_arbol.py         entrena y escribe backend/tintoreria/modelo/modelo_cuidado.joblib
├── backend/                      proyecto Django
│   ├── manage.py
│   ├── plataforma/               settings.py, urls.py
│   └── tintoreria/               la aplicación
│       ├── models.py             Servicio (catálogo) y Pedido
│       ├── views.py              endpoints JSON
│       ├── urls.py               rutas /tintoreria/...
│       ├── recomendador.py       Adapter: modelo .joblib → Recomendacion
│       ├── reglas.py             reglas del negocio
│       ├── programas.py          Strategy: plan de cada programa
│       ├── cors.py               middleware CORS para Flutter web
│       ├── admin.py              panel /admin/
│       ├── tests.py              pruebas del backend
│       ├── migrations/           creación de tablas
│       ├── fixtures/servicios.json  datos de prueba del catálogo
│       └── modelo/modelo_cuidado.joblib  el modelo que carga Django
└── app_flutter/                  cliente Flutter (web y Android)
    ├── pubspec.yaml
    ├── lib/                      main.dart, api.dart, catalogo.dart, recomendar.dart, pedido.dart, etiquetas.dart
    └── test/widget_test.dart
```

## Instalación y ejecución

Requisitos: Python 3.12 o más reciente, Flutter (canal stable) y Google Chrome. Los comandos son para Linux; en Windows cambia la activación del entorno virtual (`.venv\Scripts\Activate.ps1`).

### 1. Backend (desde `proyectos/proyecto1-tintoreria/`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd backend
python manage.py migrate              # crea db.sqlite3 con las tablas
python manage.py loaddata servicios   # carga el catálogo de prueba (13 servicios)
python manage.py runserver            # http://127.0.0.1:8000/  (se detiene con Ctrl+C)
```

Comprobación: `http://127.0.0.1:8000/tintoreria/servicios/` debe devolver el catálogo en JSON.

Opcional: `python manage.py createsuperuser` y luego entrar a `http://127.0.0.1:8000/admin/` para editar el catálogo o cambiar el estado de un pedido.

### 2. App Flutter (desde `proyectos/proyecto1-tintoreria/app_flutter/`, con Django encendido)

```bash
flutter pub get
flutter run -d chrome
```

La URL base es configurable sin tocar el código:

| Dónde corre la app | Comando |
|---|---|
| Chrome en la misma PC | `flutter run -d chrome` (usa `http://127.0.0.1:8000/tintoreria`) |
| Emulador Android | `flutter run --dart-define=API_BASE=http://10.0.2.2:8000/tintoreria` |
| Celular en la misma WiFi | `flutter run --dart-define=API_BASE=http://192.168.x.x:8000/tintoreria` (y `runserver 0.0.0.0:8000`, agregando la IP a `ALLOWED_HOSTS`) |

Otra forma, que es la que se usó para las capturas: `flutter build web`, servir la carpeta `build/web` (por ejemplo, `python3 -m http.server 5000 --directory build/web`) y abrir `http://localhost:5000`.

## Pruebas

| Qué | Comando | Desde | Resultado esperado |
|---|---|---|---|
| Pruebas del backend | `python manage.py test tintoreria` | `backend/` (entorno activo) | `Found 6 test(s)` … `OK` |
| Analizador de Flutter | `flutter analyze` | `app_flutter/` | `No issues found!` |
| Prueba de widgets | `flutter test` | `app_flutter/` | `All tests passed!` |
| Prueba manual | Pestaña *Recomendar* → abrigo de cachemira (ver más abajo) → *Confirmar* → pestaña *Folio* | app en Chrome | Pedido corregido por reglas, registrado y consultado por su folio |

## Regenerar los datos y el modelo (desde `proyectos/proyecto1-tintoreria/`, con el entorno activo)

```bash
python entrenamiento/generar_dataset.py   # escribe entrenamiento/prendas_cuidado.csv (semilla 42 → siempre el mismo)
python entrenamiento/entrenar_arbol.py    # imprime métricas y escribe backend/tintoreria/modelo/modelo_cuidado.joblib
```

Los scripts calculan sus rutas a partir de su propia ubicación, así que funcionan desde cualquier carpeta. El modelo se escribe directamente donde lo carga Django, de modo que no hace falta copiarlo. Con la misma semilla, el `.joblib` que se obtiene es idéntico byte por byte al incluido. Se entrena con scikit-learn 1.9.1, la misma versión que fija `requirements.txt`.

**Métrica:** exactitud de **86.6 %** con 1 200 prendas apartadas para la prueba. La salida completa del entrenamiento (reporte por clase, matriz de confusión y primeros niveles del árbol) está en [`salida_entrenamiento.txt`](salida_entrenamiento.txt).

## API (prefijo `/tintoreria/`)

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `servicios/` | Listado del catálogo |
| GET | `servicios/<id>/` | Detalle de un servicio (404 si no existe) |
| POST | `recomendar/` | Recibe la prenda, ejecuta modelo + reglas y devuelve la recomendación |
| POST | `pedidos/` | Igual que recomendar, más `cliente`; el servidor recalcula, guarda y devuelve el folio (201) |
| GET | `pedidos/<folio>/` | Consulta de un pedido por folio (404 si no existe) |

Ejemplo real (`POST /tintoreria/recomendar/`):

```json
{"tipo_prenda": "abrigo", "tela": "cachemira", "color": "claro", "tipo_mancha": "vino",
 "nivel_suciedad": 2, "antiguedad_anios": 11, "valor_prenda_mxn": 4373,
 "tiene_adornos": 0, "tiene_forro": 0}
```

Respuesta:

```json
{"programa": "lavado_delicado", "confianza": 0.062, "corregido": true,
 "programa_modelo": "lavado_agua",
 "motivo": "árbol de decisión, confianza 6%; se descartó lavado_agua: La cachemira se encoge o se deforma en lavado con agua.",
 "ranking": [
   {"programa": "lavado_agua", "probabilidad": 0.896, "permitido": false, "regla": "La cachemira se encoge o se deforma en lavado con agua."},
   {"programa": "lavado_delicado", "probabilidad": 0.062, "permitido": true, "regla": null},
   {"programa": "cuidado_artesanal", "probabilidad": 0.021, "permitido": true, "regla": null},
   {"programa": "lavado_en_seco", "probabilidad": 0.02, "permitido": true, "regla": null}],
 "plan": {"programa": "lavado_delicado", "dias_estimados": 3, "indicacion": "Lavado a mano en agua fría con jabón neutro y secado en plano."}}
```

## Caso en el que las reglas corrigen al modelo (reproducible)

- **Entrada:** abrigo de **cachemira**, color claro, mancha de vino, suciedad 2, 11 años, $4,373, sin adornos y sin forro (es el JSON de arriba).
- **Predicción original del modelo:** `lavado_agua` con 89.6 % de probabilidad. El recorrido del árbol pregunta si tiene forro, si es seda, piel o lana, si tiene adornos, la antigüedad, si la mancha es grasa y si es traje. **Nunca pregunta por la cachemira**: en el dataset solo hay 19 abrigos de cachemira sin forro. Por eso la prenda cae en una hoja dominada por prendas comunes que van a agua.
- **Regla aplicada** (`backend/tintoreria/reglas.py`): *«La cachemira se encoge o se deforma en lavado con agua»*. Las telas `lana`, `cachemira` y `seda` no pueden ir a `lavado_agua`.
- **Resultado final:** `lavado_delicado`, la siguiente opción permitida del ranking (6.2 %), con `corregido: true`. El pedido se registró con el folio F89AAE51 (capturas `p1_05`, `p1_07` y `p1_08`).
- **Cómo reproducirlo:** enviar ese JSON a `POST /tintoreria/recomendar/` o llenarlo en la pestaña *Recomendar*. Está cubierto por la prueba `test_las_reglas_corrigen_al_modelo`.

En las 6 000 prendas del dataset, el modelo propone un programa prohibido por las reglas en 51 casos (0.9 %), casi siempre `lavado_agua` para prendas caras o de telas delicadas. Es el mismo fenómeno que el dron de madrugada del ejemplo de clase (1.2 %).

## Qué recomienda este sistema frente al ejemplo de clase

En el ejemplo de clase, el modelo decide **cómo se mueve un paquete** (bicicleta, moto, camioneta o dron) a partir de distancia, peso, volumen, clima, hora y zona. Las reglas reflejan límites físicos del vehículo: peso máximo, distancia y que el dron no vuele de noche. En este proyecto, el modelo decide **cómo se cuida una prenda**: lavado en agua, lavado delicado, lavado en seco o cuidado artesanal. Las entradas son propias de la tintorería (tipo de prenda, tela, color, tipo de mancha, nivel de suciedad, antigüedad, valor, adornos y forro). Las reglas protegen la prenda en lugar del vehículo: la piel y los vestidos de novia solo admiten cuidado artesanal; la lana, la cachemira y la seda no van al agua; la pedrería y las prendas vintage no soportan máquina ni solventes; y las prendas de $10,000 o más no se lavan en agua. La tubería es la misma (dataset → árbol → `.joblib` → adaptador + reglas → API), y la Strategy de cada programa planea días e indicaciones, igual que cada medio planeaba su ruta. Lo que cambia es el significado de la predicción y de las reglas.

## Capturas ([`capturas/`](capturas/), app Flutter web contra Django real)

| Archivo | Muestra |
|---|---|
| [`p1_01_catalogo.png`](capturas/p1_01_catalogo.png) | Listado del catálogo traído de `GET /servicios/` |
| [`p1_02_busqueda_seda.png`](capturas/p1_02_busqueda_seda.png) | Búsqueda básica («seda») |
| [`p1_03_detalle_servicio.png`](capturas/p1_03_detalle_servicio.png) | Detalle de un servicio |
| [`p1_04_formulario_cachemira.png`](capturas/p1_04_formulario_cachemira.png) | **Entradas** del modelo (caso cachemira) |
| [`p1_05_recomendacion_corregida.png`](capturas/p1_05_recomendacion_corregida.png) | **Recomendación**: programa, confianza, aviso de **corrección por reglas** y ranking con la alternativa **descartada por la regla** |
| [`p1_07_pedido_registrado_folio.png`](capturas/p1_07_pedido_registrado_folio.png) | **Registro** y **folio** |
| [`p1_08_consulta_por_folio.png`](capturas/p1_08_consulta_por_folio.png) | Consulta del mismo pedido por folio |
| [`p1_09_folio_inexistente.png`](capturas/p1_09_folio_inexistente.png) | Folio que no existe (404) |
| [`p1_10`](capturas/p1_10_formulario_traje.png), [`p1_11`](capturas/p1_11_recomendacion_sin_correccion.png), [`p1_12`](capturas/p1_12_pedido_traje_folio.png) | Caso sin corrección (traje de lana) |
| [`p1_13_error_de_red.png`](capturas/p1_13_error_de_red.png) | Mensaje de error de red con el servidor apagado |

## Entregables del enunciado

1. Código backend y Flutter → [`proyectos/proyecto1-tintoreria/`](../../proyectos/proyecto1-tintoreria/) (`backend/`, `app_flutter/`).
2. Instrucciones de instalación y ejecución → este documento.
3. Datos de prueba y cómo regenerar el `.joblib` → `backend/tintoreria/fixtures/servicios.json`, `entrenamiento/` y la sección «Regenerar los datos y el modelo».
4. Capturas *entradas → recomendación → reglas → registro → folio* → `capturas/p1_04`, `p1_05`, `p1_07` y `p1_08`.
5. Caso en que las reglas corrigen al modelo → sección «Caso en el que las reglas corrigen al modelo».
6. Párrafo de comparación con el ejemplo de clase → sección anterior.
7. Análisis de patrones web y móvil → [`ANALISIS_PATRONES.md`](ANALISIS_PATRONES.md).

> `db.sqlite3` no se sube al repositorio (está en `.gitignore`, como indican los apuntes). Se recrea con `migrate` y `loaddata`. Los folios de las capturas existen solo en la base local con la que se tomaron.
