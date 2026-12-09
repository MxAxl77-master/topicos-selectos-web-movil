# Proyecto 2 — Tintorería fina: asistente inteligente para el cliente

**Alumno:** Axel Yael Zambrano Flores · **No. de control:** 22121311
**Asignación** (fila 29): *Tintorería fina*. El recomendador decide el **programa de cuidado de la prenda**.

Código: [`proyectos/proyecto2-tintoreria/`](../../proyectos/proyecto2-tintoreria/) · Análisis de patrones: [`ANALISIS_PATRONES.md`](ANALISIS_PATRONES.md) · Capturas: [`capturas/`](capturas/)

Este proyecto parte del Proyecto 1 y **conserva todo lo que ya hacía**: catálogo, recomendador (modelo + reglas), registro con folio y consulta por folio. Le agrega un **asistente** entrenado: un clasificador de intenciones (TF-IDF + regresión logística). Detecta qué quiere el cliente y responde con datos reales del catálogo y de los pedidos, o lo manda al recomendador. Es un proyecto independiente: tiene su propio entorno, su propia base de datos y su propia copia de todo lo del Proyecto 1.

## Estructura del código (lo nuevo respecto al Proyecto 1 está marcado con ★)

```text
proyectos/proyecto2-tintoreria/
├── requirements.txt, .gitignore
├── entrenamiento/
│   ├── generar_dataset.py, prendas_cuidado.csv, entrenar_arbol.py   (recomendador, igual que en el Proyecto 1)
│   ├── preguntas_cliente.csv ★          dataset del asistente (330 frases, 6 intenciones)
│   └── entrenar_asistente.py ★          entrena y escribe backend/tintoreria/modelo/modelo_asistente.joblib
├── backend/
│   ├── manage.py, plataforma/
│   └── tintoreria/
│       ├── asistente.py ★               carga el modelo, detecta la intención y arma la respuesta
│       ├── views.py ★                   (+ vista asistente)
│       ├── urls.py ★                    (+ ruta asistente/)
│       ├── tests.py ★                   (+ 8 pruebas del asistente)
│       ├── modelo/modelo_asistente.joblib ★ y modelo_cuidado.joblib
│       └── models.py, recomendador.py, reglas.py, programas.py, cors.py, admin.py, migrations/, fixtures/
└── app_flutter/
    ├── lib/chat.dart ★                  pantalla de chat
    ├── lib/main.dart ★                  4.ª pestaña «Asistente»
    ├── lib/api.dart ★                   (+ enviarMensaje)
    ├── lib/catalogo.dart, recomendar.dart, pedido.dart, etiquetas.dart
    └── test/widget_test.dart ★
```

## Instalación y ejecución

Requisitos: Python 3.12 o más reciente, Flutter (canal stable) y Google Chrome.

### 1. Backend (desde `proyectos/proyecto2-tintoreria/`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd backend
python manage.py migrate              # crea db.sqlite3 con las tablas
python manage.py loaddata servicios   # carga el catálogo de prueba (13 servicios)
python manage.py runserver            # http://127.0.0.1:8000/  (se detiene con Ctrl+C)
```

### 2. App Flutter (desde `proyectos/proyecto2-tintoreria/app_flutter/`, con Django encendido)

```bash
flutter pub get
flutter run -d chrome
# Emulador Android: flutter run --dart-define=API_BASE=http://10.0.2.2:8000/tintoreria
```

Los proyectos 1 y 2 usan el puerto 8000. Para tenerlos encendidos al mismo tiempo, inicia uno con `python manage.py runserver 8001` y su app con `--dart-define=API_BASE=http://127.0.0.1:8001/tintoreria`.

## Pruebas

| Qué | Comando | Desde | Resultado esperado |
|---|---|---|---|
| Pruebas del backend | `python manage.py test tintoreria` | `backend/` (entorno activo) | `Found 14 test(s)` (6 del Proyecto 1 + 8 del asistente) … `OK` |
| Analizador de Flutter | `flutter analyze` | `app_flutter/` | `No issues found!` |
| Prueba de widgets | `flutter test` | `app_flutter/` | `All tests passed!` |
| Pedido y chat | Pestaña *Recomendar* → registrar una prenda → copiar el folio → pestaña *Asistente* → «dónde está mi pedido FOLIO» y «por qué a mi pedido FOLIO le tocó …» | app en Chrome | El chat responde con el estado y la explicación del pedido recién creado |

## Regenerar los modelos (desde `proyectos/proyecto2-tintoreria/`, con el entorno activo)

```bash
python entrenamiento/entrenar_asistente.py   # asistente → backend/tintoreria/modelo/modelo_asistente.joblib + métrica
python entrenamiento/generar_dataset.py      # recomendador: dataset (igual que en el Proyecto 1)
python entrenamiento/entrenar_arbol.py       # recomendador → backend/tintoreria/modelo/modelo_cuidado.joblib
```

El entrenamiento se hace a mano, **fuera** de las peticiones HTTP. Los scripts escriben los `.joblib` directamente donde Django los carga. Con `random_state=42`, el modelo del asistente sale idéntico byte por byte al incluido.

### Métrica del asistente

Se entrenó con 330 frases (55 por intención). Se apartó el 25 % estratificado (83 frases) para la prueba, con `random_state=42`. Resultado real ([`salida_entrenamiento_asistente.txt`](salida_entrenamiento_asistente.txt)):

| Intención | precision | recall | f1 |
|---|---|---|---|
| buscar_servicio | 0.85 | 0.85 | 0.85 |
| explicar_recomendacion | 0.78 | 1.00 | 0.88 |
| no_se | 0.82 | 0.64 | 0.72 |
| pedir_recomendacion | 0.76 | 0.93 | 0.84 |
| rastreo_folio | 0.91 | 0.71 | 0.80 |
| saludo | 1.00 | 0.93 | 0.96 |
| **Exactitud total** | | | **0.843 (84.3 %)** |

La primera versión del dataset tenía 180 frases (30 por intención) y daba 64.4 %. Como indican los apuntes («vuelvan al CSV»), se agregaron 25 frases por intención con otras palabras, sin cambiar el modelo. Los errores que quedan se concentran en `no_se` (las preguntas fuera de tema son muy variadas) y en algunas confusiones `rastreo_folio` ↔ `explicar_recomendacion`, porque las dos llevan folio. El recomendador conserva su exactitud de 86.6 % (ver la documentación del Proyecto 1).

## API del asistente

`POST /tintoreria/asistente/` con `{"mensaje": "..."}`. Siempre responde con `intencion`, `respuesta` y `folio`. Según el caso agrega `pedido`, `servicios` o `accion`. Los demás endpoints (`servicios/`, `recomendar/`, `pedidos/`, `pedidos/<folio>/`) son los del Proyecto 1.

| Intención | Qué hace el servidor |
|---|---|
| `saludo` | Responde con una plantilla que dice qué puede hacer el asistente |
| `buscar_servicio` | Consulta `Servicio` y filtra por las palabras del mensaje (por ejemplo «traje») |
| `rastreo_folio` | Extrae el folio, busca el `Pedido` y responde con su estado, programa y días. Si no hay folio, lo pide; si no existe, lo dice |
| `explicar_recomendacion` | Busca el pedido y explica con lo **registrado**: la opción del modelo, la regla aplicada y el resultado final |
| `pedir_recomendacion` | No decide: responde `accion: "ir_a_recomendar"` y la app muestra un botón a la pestaña *Recomendar* |
| `no_se` | Dice que la pregunta está fuera de su dominio y no inventa datos |

Ejemplo real (`{"mensaje": "por qué a mi pedido 61D263DE le tocó lavado delicado"}`):

```json
{"intencion": "explicar_recomendacion", "folio": "61D263DE",
 "respuesta": "Para tu abrigo de cachemira (folio 61D263DE), el modelo propuso lavado en agua con 90% de probabilidad, pero la regla «La cachemira se encoge o se deforma en lavado con agua» lo impide. Por eso quedó lavado delicado, la siguiente opción permitida del ranking.",
 "pedido": {"folio": "61D263DE", "cliente": "Laura Méndez", "programa": "lavado_delicado", "corregido": true, "...": "..."}}
```

## Nota: enfoque del asistente y por qué no inventa la decisión del recomendador

Se eligió el **camino 1 de los apuntes: un clasificador de intenciones**. Es el más estable y el que se puede entrenar y medir en la computadora del laboratorio. El modelo solo responde *qué quiere el cliente*. La respuesta la arma `asistente.py` con **datos vivos** de SQLite: servicios, estado del pedido y programa registrado.

El asistente tiene prohibido decidir un programa de cuidado. Cuando el cliente pregunta «¿por qué me tocó X?», la explicación sale de los campos que el recomendador guardó en el pedido al registrarlo (`programa_modelo`, `ranking[0].regla`, `confianza`, `programa`). No se recalcula ni se adivina. Cuando el cliente pide un programa para una prenda nueva, el asistente lo manda al formulario del recomendador (`accion: "ir_a_recomendar"`), porque sin las nueve características de la prenda cualquier respuesta sería inventada. Si un folio no existe, lo dice y no devuelve ningún dato del pedido.

## Capturas ([`capturas/`](capturas/), app Flutter web contra Django real)

| Archivo | Muestra |
|---|---|
| [`p2_chat_00_vacio.png`](capturas/p2_chat_00_vacio.png) | Pestaña *Asistente* integrada en la misma app (4 pestañas) |
| [`p2_chat_01_saludo.png`](capturas/p2_chat_01_saludo.png) | **Saludo** |
| [`p2_chat_02_pregunta_catalogo.png`](capturas/p2_chat_02_pregunta_catalogo.png) | **Pregunta del dominio**: precio de lavar un traje, con datos del catálogo |
| [`p2_chat_03_consulta_con_folio.png`](capturas/p2_chat_03_consulta_con_folio.png) | **Consulta con folio**: estado real del pedido 61D263DE |
| [`p2_chat_04_explicar_recomendacion.png`](capturas/p2_chat_04_explicar_recomendacion.png) | «¿Por qué me tocó…?», explicado con lo registrado |
| [`p2_chat_05_folio_inexistente.png`](capturas/p2_chat_05_folio_inexistente.png) | Folio que no existe: no inventa |
| [`p2_chat_06_fuera_de_dominio.png`](capturas/p2_chat_06_fuera_de_dominio.png) | **Pregunta fuera de dominio** |
| [`p2_chat_07`](capturas/p2_chat_07_derivacion_al_recomendador.png), [`p2_chat_07b`](capturas/p2_chat_07b_boton_lleva_a_recomendar.png) | Derivación al recomendador y el botón que cambia de pestaña |
| [`p2_chat_08_error_de_red.png`](capturas/p2_chat_08_error_de_red.png) | Error de red en el chat (servidor apagado) |
| `p2_regresion_01` … `p2_regresion_12` (sin el 06) | **El flujo del Proyecto 1 repetido** en esta app con el chat integrado: catálogo, búsqueda, detalle, formulario, recomendación corregida, folio, consulta por folio, folio inexistente y caso sin corrección |

## Entregables del enunciado

1. Código actualizado (backend + Flutter) → [`proyectos/proyecto2-tintoreria/`](../../proyectos/proyecto2-tintoreria/) (`backend/`, `app_flutter/`).
2. Dataset y script de entrenamiento → `entrenamiento/preguntas_cliente.csv`, `entrenamiento/entrenar_asistente.py`.
3. Artefacto del modelo e instrucciones para generarlo → `backend/tintoreria/modelo/modelo_asistente.joblib` y la sección «Regenerar los modelos».
4. Capturas del chat (saludo, consulta con folio, pregunta del dominio, fuera de dominio) → `capturas/p2_chat_01`, `03`, `02` y `06`.
5. Nota breve del enfoque → sección «Nota» de este documento.
6. Análisis de patrones actualizado → [`ANALISIS_PATRONES.md`](ANALISIS_PATRONES.md).

> `db.sqlite3` no se sube (está en `.gitignore`). Los folios de las capturas existen solo en la base local con la que se tomaron. Para repetir las pruebas, registra un pedido desde la app y usa su folio en el chat.
