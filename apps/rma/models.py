# apps/rma/models.py
from django.db import models
import uuid

class RmaTicket(models.Model):
    STATUS_CHOICES = (
        ('RECEIVED', 'Recibido en Taller'),
        ('IN_DIAGNOSIS', 'En Diagnóstico'),
        ('WAITING_PARTS', 'Esperando Repuestos'),
        ('REPAIRED', 'Reparado / Listo'),
        ('DELIVERED', 'Entregado al Cliente'),
        ('REJECTED', 'Sin Solución / Rechazado'),
    )
    
    PRIORITY_CHOICES = (
        ('LOW', 'Baja'),
        ('MEDIUM', 'Normal'),
        ('HIGH', 'Urgente'),
    )

    ticket_code = models.CharField(max_length=20, unique=True, editable=False, verbose_name="Código Ticket")
    customer_name = models.CharField(max_length=150, verbose_name="Nombre del Cliente")
    customer_phone = models.CharField(max_length=30, verbose_name="Teléfono / WhatsApp")
    device_model = models.CharField(max_length=200, verbose_name="Equipo / Modelo")
    serial_number = models.CharField(max_length=100, blank=True, null=True, verbose_name="Nº de Serie / IMEI")
    reported_issue = models.TextField(verbose_name="Falla Reportada por el Cliente")
    diagnosis = models.TextField(blank=True, null=True, verbose_name="Diagnóstico del Técnico")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='RECEIVED', verbose_name="Estado")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM', verbose_name="Prioridad")
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Costo de Reparación (S/)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Ticket de Soporte/RMA"
        verbose_name_plural = "Tickets de Soporte/RMA"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.ticket_code:
            self.ticket_code = f"RMA-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_code} - {self.device_model} ({self.customer_name})"