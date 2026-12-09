# Análisis de patrones — Proyecto 2 (Tintorería fina + asistente)

**Alumno:** Axel Yael Zambrano Flores · **No. de control:** 22121311
**Dominio:** Tintorería fina. Recomendador del programa de cuidado y asistente del cliente.

Las rutas de archivos son relativas a la carpeta del código: [`proyectos/proyecto2-tintoreria/`](../../proyectos/proyecto2-tintoreria/).

Este análisis actualiza el del Proyecto 1. Todo lo del Proyecto 1 sigue vigente porque este proyecto parte del mismo código. Las filas marcadas **(nuevo)** corresponden al asistente.

## Lado web (Django + API JSON)

| Patrón | Archivo / módulo | Cómo aparece | Inconveniente que evita |
|---|---|---|---|
| **Front Controller** | `backend/plataforma/urls.py`, `backend/tintoreria/urls.py` (lo instancia Django) | Una sola tabla de rutas. `asistente/` es una ruta más junto a `recomendar/` y `pedidos/`. | Un punto de entrada distinto para el chat, con su propia configuración. |
| **Middleware** | `backend/tintoreria/cors.py` | El chat de Flutter web pasa por el mismo filtro CORS que las demás pantallas. | Repetir cabeceras en la vista nueva. |
| **Page Controller / vista delgada** | `views.asistente` **(nuevo)** | Lee el JSON, define cómo buscar un pedido y cómo listar servicios, y llama a `responder`. No conoce TF-IDF ni el `.joblib`. | Meter el modelo, las plantillas de respuesta y el SQL en la vista. |
| **Adapter (recomendador)** | `backend/tintoreria/recomendador.py` | Igual que en el Proyecto 1: `predict_proba` → `Recomendacion`. | Probabilidades y scikit-learn fuera de las vistas. |
| **Traducción de la salida del asistente** **(nuevo)** | `backend/tintoreria/asistente.py` (`responder`) | El modelo solo devuelve una etiqueta (`"rastreo_folio"`). `responder` la traduce al contrato que entiende la app: `{"intencion", "respuesta", "folio", "pedido"/"servicios"/"accion"}`. Cumple el papel de Adapter que pide el enunciado («si la salida del modelo viene en otro formato, traduzcan en el servidor»). No se escribió una interfaz abstracta aparte porque solo hay un modelo de intenciones. | Que Flutter tenga que entender etiquetas internas del modelo o armar respuestas. Si mañana el clasificador se cambia por un modelo de lenguaje pequeño, el JSON hacia la app no cambia. |
| **Inyección de las consultas** **(nuevo)** | `views.asistente` → `buscar_pedido`, `listar_servicios` | La vista le pasa al asistente dos funciones que consultan la base (como en los apuntes). `buscar_pedido` reutiliza `pedido_a_dict` del Proyecto 1. | Que `asistente.py` dependa del ORM. Así se puede probar con datos falsos y los datos vivos siempre vienen de SQLite. |
| **Reglas + Strategy + fábrica simple** | `reglas.py`, `programas.py` | Sin cambios. El asistente no los usa para decidir, solo lee lo que quedó registrado. | Duplicar la lógica de decisión dentro del chat. |
| **Repository (lo da el ORM)** | `Servicio.objects`, `Pedido.objects` | El asistente consulta pedidos y servicios por medio de las funciones inyectadas. | SQL repetido. |
| **Carga única de cada modelo** | `obtener_recomendador()` (`lru_cache`) y `obtener_modelo()` (variable `_modelo`) **(nuevo)** | Cada `.joblib` se lee del disco una vez por proceso. El asistente sigue la forma de los apuntes (`global _modelo`). | Leer el archivo del modelo en cada mensaje del chat. |

## Separación cliente / servidor

- Los dos modelos (`modelo_cuidado.joblib` y `modelo_asistente.joblib`) viven **solo** en `backend/tintoreria/modelo/`. La app Flutter no los contiene ni los carga: únicamente hace `POST /tintoreria/asistente/` y `POST /tintoreria/recomendar/` desde `lib/api.dart`.
- Si se reentrena el asistente, se reemplaza el archivo en el servidor y **no** hay que volver a compilar la app.
- Las validaciones y los datos vivos (folio, estado, programa registrado) se resuelven en el servidor. El chat solo muestra la respuesta.

## Qué cambia en el cliente frente al backend

| Cliente Flutter (`app_flutter/lib/`) | Backend Django (`backend/tintoreria/`) |
|---|---|
| `chat.dart`: lista de burbujas, campo de texto y botón «Enviar». | `views.asistente`: endpoint `POST /asistente/`. |
| Estados de red: `enviando` (barra `LinearProgressIndicator` y botón desactivado) y burbuja roja con `ApiError` si no hay conexión. | Respuestas 400 si el cuerpo no es JSON y 405 si no es POST. |
| `api.enviarMensaje()` en la misma puerta única (`api.dart`). | `asistente.obtener_modelo()` carga el `.joblib` una vez. |
| Si llega `accion: "ir_a_recomendar"`, muestra un botón que cambia a la pestaña *Recomendar* (callback `alIrARecomendar` en `main.dart`). | `asistente.responder()` decide la respuesta según la intención y los datos. |
| Una sola app: las pestañas Catálogo, Recomendar y Folio del Proyecto 1 siguen intactas, y el `IndexedStack` conserva el chat al cambiar de pestaña. | Los endpoints del Proyecto 1 no cambiaron (14 pruebas pasan). |

**Patrones de cliente que siguen vigentes:** la puerta única a la API (`api.dart`), la composición de widgets (`DetalleRecomendacion`, `TarjetaPedido`, `MensajeError`, la burbuja del chat), la navegación (`BottomNavigationBar` fijo con 4 pestañas e `IndexedStack`) y el estado local con `setState`.

## Responsabilidad de cada modelo

| | Recomendador (Proyecto 1) | Asistente (Proyecto 2) |
|---|---|---|
| Pregunta que responde | ¿Qué **programa de cuidado** necesita esta prenda? | ¿Qué **quiere** el cliente con este mensaje? |
| Entrada | 9 características de la prenda | Texto libre |
| Algoritmo | Árbol de decisión + reglas del negocio | TF-IDF + regresión logística |
| Archivo | `modelo_cuidado.joblib` | `modelo_asistente.joblib` |
| Quién lo usa | `views.recomendar`, `views.registrar_pedido` | `views.asistente` |
| ¿Decide el programa? | **Sí** | **No.** Explica lo registrado o manda al recomendador |

El asistente **no inventa decisiones**. Para explicar una recomendación lee del pedido guardado `programa_modelo`, `ranking[0].regla`, `confianza` y `programa`, que son el resultado que calculó el recomendador cuando se registró. Para una prenda nueva responde con `accion: "ir_a_recomendar"`. Si el folio no existe, lo dice y no devuelve datos.

## Patrones sugeridos que no aplican (y por qué)

- **Observer:** el chat no dispara efectos después de guardar. Tampoco hay notificaciones de cambio de estado.
- **Gateway / BFF:** sigue siendo un monolito. El chat y las pantallas hablan con la misma API.
- **Factory Method:** solo hay un modelo de intenciones y una forma de crearlo.
- **RAG:** no se usó recuperación de documentos. El asistente responde con datos vivos de la API (pedidos y catálogo) y con plantillas, que es el camino 1 de los apuntes (clasificador de intenciones).
