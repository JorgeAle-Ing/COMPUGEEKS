# apps/inventory/models.py
from django.db import models
from apps.catalog.models import Product

class ProductItem(models.Model):
    STATUS_CHOICES = (
        ('AVAILABLE', 'Disponible'),
        ('SOLD', 'Vendido'),
        ('RMA', 'En Garantía / Servicio Técnico'),
        ('DEFECTIVE', 'Defectuoso'),
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='items', verbose_name="Producto")
    serial_number = models.CharField(max_length=100, unique=True, verbose_name="Número de Serie / IMEI")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE', verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Serie / IMEI de Producto"
        verbose_name_plural = "Series / IMEIs de Productos"

    def __str__(self):
        return f"{self.product.name} | SN: {self.serial_number} ({self.get_status_display()})"