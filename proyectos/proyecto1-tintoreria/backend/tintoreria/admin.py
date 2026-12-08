from django.contrib import admin

from .models import Pedido, Servicio

admin.site.register(Servicio)
admin.site.register(Pedido)
