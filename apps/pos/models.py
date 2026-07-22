# apps/pos/models.py
from django.db import models
from django.conf import settings
from apps.catalog.models import Product
from apps.inventory.models import ProductItem

class Sale(models.Model):
    DOC_TYPES = (
        ('BOLETA', 'Boleta Electrónica'),
        ('FACTURA', 'Factura Electrónica'),
        ('PROFORMA', 'Proforma / Cotización'),
    )
    PAYMENT_METHODS = (
        ('CASH', 'Efectivo'),
        ('CARD', 'Tarjeta'),
        ('YAPE_PLIN', 'Yape / Plin'),
        ('MIXED', 'Pago Mixto'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, verbose_name="Vendedor/Cajero")
    customer_name = models.CharField(max_length=200, default="Cliente Varios", verbose_name="Cliente")
    customer_doc = models.CharField(max_length=20, blank=True, null=True, verbose_name="DNI / RUC")
    doc_type = models.CharField(max_length=20, choices=DOC_TYPES, default='BOLETA', verbose_name="Comprobante")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='CASH', verbose_name="Método de Pago")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Total S/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Venta / Transacción"
        verbose_name_plural = "Ventas / Transacciones"

    def __str__(self):
        return f"Venta #{self.id} - {self.get_doc_type_display()} - S/ {self.total}"

class SaleDetail(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='details')
    product = models.ForeignKey(Product, on_delete=models.RESTRICT)
    serial_item = models.ForeignKey(ProductItem, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Serie/IMEI")
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"