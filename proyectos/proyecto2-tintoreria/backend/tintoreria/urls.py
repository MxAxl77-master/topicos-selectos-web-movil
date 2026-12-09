from django.urls import path

from . import views

urlpatterns = [
    path("servicios/", views.servicios, name="servicios"),
    path("servicios/<int:servicio_id>/", views.servicio_detalle, name="servicio_detalle"),
    path("recomendar/", views.recomendar, name="recomendar"),
    path("pedidos/", views.registrar_pedido, name="registrar_pedido"),
    path("pedidos/<str:folio>/", views.pedido_por_folio, name="pedido_por_folio"),
    path("asistente/", views.asistente, name="asistente"),
]
