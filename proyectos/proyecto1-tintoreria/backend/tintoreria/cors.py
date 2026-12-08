from django.http import HttpResponse

ORIGENES_PERMITIDOS = ("http://localhost:", "http://127.0.0.1:")


class CorsDesarrollo:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "OPTIONS":
            respuesta = HttpResponse()
        else:
            respuesta = self.get_response(request)

        origen = request.headers.get("Origin", "")
        if origen.startswith(ORIGENES_PERMITIDOS):
            respuesta["Access-Control-Allow-Origin"] = origen
            respuesta["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
            respuesta["Access-Control-Allow-Headers"] = "Content-Type"
        return respuesta
