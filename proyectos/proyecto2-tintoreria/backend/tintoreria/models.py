from django.db import models


class Servicio(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    programa = models.CharField(max_length=30)
    precio = models.PositiveIntegerField()
    dias_entrega = models.PositiveIntegerField()

    def __str__(self):
        return self.nombre


class Pedido(models.Model):
    folio = models.CharField(max_length=12, unique=True)
    cliente = models.CharField(max_length=100)
    prenda = models.JSONField()
    programa = models.CharField(max_length=30)
    programa_modelo = models.CharField(max_length=30)
    confianza = models.FloatField()
    corregido = models.BooleanField()
    motivo = models.CharField(max_length=300)
    ranking = models.JSONField()
    plan = models.JSONField()
    estado = models.CharField(max_length=20, default="recibido")
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.folio} → {self.programa}"
