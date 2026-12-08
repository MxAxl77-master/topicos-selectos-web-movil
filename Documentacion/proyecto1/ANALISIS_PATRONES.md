# Análisis de patrones — Proyecto 1 (Tintorería fina)

**Alumno:** Axel Yael Zambrano Flores · **No. de control:** 22121311
**Dominio:** Tintorería fina · **El recomendador decide:** el programa de cuidado de la prenda

Los patrones se identifican en el código de este proyecto. Para cada uno se indica dónde está, cómo se ve y qué inconveniente evita.

Las rutas de archivos son relativas a la carpeta del código: [`proyectos/proyecto1-tintoreria/`](../../proyectos/proyecto1-tintoreria/).

## Lado web (Django + API JSON)

| Patrón | Archivo / módulo | Cómo aparece | Inconveniente que evita |
|---|---|---|---|
| **Front Controller** | `backend/plataforma/urls.py`, `backend/tintoreria/urls.py` (lo instancia Django) | Todas las peticiones entran por el mismo programa (`manage.py runserver` / WSGI). Django consulta una sola tabla de rutas: `/tintoreria/` se delega con `include` a las rutas de la app. | Que cada dirección tenga su propio punto de entrada y repita la configuración y la seguridad. No escribimos otro controlador frontal: el marco ya lo trae. |
| **Middleware (fila de filtros)** | `backend/tintoreria/cors.py`, lista `MIDDLEWARE` en `settings.py` | `CorsDesarrollo` se ejecuta antes y después de cada vista y agrega las cabeceras CORS. | Copiar las cabeceras CORS dentro de cada vista. La política transversal vive en un solo lugar. |
| **Page Controller / vista delgada** | `backend/tintoreria/views.py` | Cada vista solo lee el JSON, valida (`leer_prenda`) y delega (`calcular`, ORM). Ninguna vista sabe de árboles ni de probabilidades. | Mezclar HTTP, reglas, modelo y SQL en una sola función larga. |
| **Adapter** | `backend/tintoreria/recomendador.py` (`RecomendadorIA`, `RecomendadorArbol`) | El modelo responde con `classes_` y `predict_proba`. El adaptador lo traduce a una `Recomendacion` (programa, confianza, corregido, ranking). | Que pandas, scikit-learn y las probabilidades se filtren a las vistas. Si el árbol se cambia por otro modelo, solo cambia `obtener_recomendador`. |
| **Reglas aparte del modelo** | `backend/tintoreria/reglas.py` | `regla_que_lo_impide` revisa cada alternativa del ranking. El modelo propone y las reglas descartan. | Que una recomendación imposible (cachemira en agua, piel en máquina) llegue al pedido. |
| **Strategy + fábrica simple** | `backend/tintoreria/programas.py` | `ProgramaCuidado.planear(prenda)` tiene una clase por programa (`LavadoAgua`, `LavadoDelicado`, `LavadoEnSeco`, `CuidadoArtesanal`). `crear_programa("lavado_delicado")` convierte el nombre en el objeto. | Un `if/elif` por programa dentro de la vista. Un programa nuevo es una clase más y una línea en el diccionario `PROGRAMAS`. |
| **Repository (lo da el ORM)** | `backend/tintoreria/models.py` + `Servicio.objects` / `Pedido.objects` en `views.py` | Las vistas piden datos como a una colección (`filter`, `values`, `create`) sin escribir SQL. | SQL repetido en las vistas y atado a SQLite. No escribimos una clase `Repository` extra porque el `Manager` de Django ya cumple ese papel. Envolverlo otra vez sería duplicar. |
| **Una instancia compartida por proceso** | `obtener_recomendador()` con `@lru_cache(maxsize=1)` | El `.joblib` se carga una sola vez y se reutiliza. | Leer el archivo del modelo en cada petición, que sería lento. No es un Singleton «global»: no guarda datos de clientes, solo el modelo, que es igual para todos. |

**MVC (a grandes rasgos).** Django lo llama MTV. El **modelo** son `models.py` (datos) y `recomendador.py`/`reglas.py` (negocio). La **vista** es el JSON que arma `views.py` y, del lado del cliente, las pantallas Flutter. El **controlador** son las vistas de Django, que reciben la petición y deciden qué responder. No hay plantillas HTML (Template View) porque el único cliente es la app, que consume JSON.

## Lado móvil / cliente (Flutter)

| Idea de diseño | Archivo | Cómo aparece | Inconveniente que evita |
|---|---|---|---|
| **Una puerta única a la API** (parecido a una Facade del cliente) | `app_flutter/lib/api.dart` | Las pantallas llaman a `obtenerServicios()`, `recomendar()`, `registrarPedido()` y `buscarPedido()`. Solo aquí se arman URLs, se decodifica JSON y se traducen errores de red a `ApiError`. | URLs y `jsonDecode` repetidos en cada pantalla. Cambiar el servidor (`API_BASE`) se hace en un solo lugar. |
| **Composición de widgets** | `recomendar.dart` (`DetalleRecomendacion`), `pedido.dart` (`TarjetaPedido`), `catalogo.dart` (`MensajeError`) | `DetalleRecomendacion` se reutiliza en el resultado y en el detalle de un pedido, y `MensajeError` en las pantallas que cargan datos. | Copiar el mismo bloque de UI en varias pantallas. |
| **Navegación** | `main.dart` (`BottomNavigationBar` + `IndexedStack`), `Navigator.push/pushReplacement` | Tres pestañas que conservan su estado. Flujo apilado: formulario → resultado → confirmación (con `pushReplacement`, para que «atrás» no vuelva a registrar). | Perder lo escrito en el formulario al cambiar de pestaña, o registrar dos veces el mismo pedido. |
| **Estado local con `StatefulWidget` + `setState`** | `catalogo.dart`, `recomendar.dart`, `pedido.dart` | Cada pantalla guarda `cargando`, `error` y los datos. `FutureBuilder` en el detalle del servicio. | Pantallas «congeladas» sin aviso de carga o de error de red. No hacía falta un gestor de estado externo para tres pantallas. |
| **MVC en el cliente** | pantallas (`*.dart`) frente a `api.dart` | La pantalla solo muestra y recoge datos. La decisión (modelo y reglas) la toma el servidor. | Reescribir en Dart las reglas de la tintorería y obtener respuestas distintas en web y móvil. |

## Patrones sugeridos que no aplican (y por qué)

- **Observer:** después de guardar un pedido no hay efectos secundarios (correo, notificación). Inventarlo sería sobreingeniería.
- **Factory Method:** no hay familias de trámite que redefinan cómo crear el programa. La fábrica simple `crear_programa` basta, como recomiendan los apuntes («Quién hace el `new`»).
- **Gateway / BFF:** es un monolito con un solo tipo de cliente. El gateway corresponde al Proyecto 3.
- **Unit of Work:** el registro es un solo `INSERT` (`Pedido.objects.create`), que Django ya hace atómico.
