# apps/users/models.py

from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db import models


MODULE_ACCESS = {
    'builder': {'ADMIN', 'GERENTE', 'VENDEDOR', 'CAJERO', 'TECNICO'},
    'pos': {'ADMIN', 'GERENTE', 'SUPERVISOR', 'VENDEDOR', 'CAJERO'},
    'rma': {'ADMIN', 'GERENTE', 'TECNICO', 'POSTVENTA'},
    'inventory': {'ADMIN', 'GERENTE', 'ALMACEN', 'TECNICO'},
    'warranty_lookup': {
        'ADMIN', 'GERENTE', 'SUPERVISOR', 'VENDEDOR', 'CAJERO',
        'TECNICO', 'POSTVENTA',
    },
    'dashboard': {'ADMIN', 'GERENTE'},
    'user_management': {'ADMIN'},
}


class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Administrador del Sistema'),
        ('GERENTE', 'Gerente General'),
        ('SUPERVISOR', 'Supervisor de Ventas'),
        ('VENDEDOR', 'Vendedor'),
        ('CAJERO', 'Cajero'),
        ('ALMACEN', 'Responsable / Auxiliar de Almacén'),
        ('TECNICO', 'Técnico de Soporte y Ensamblaje'),
        ('POSTVENTA', 'Postventa y Garantías'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='VENDEDOR')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")

    def can_access_module(self, module):
        return self.is_superuser or self.role in MODULE_ACCESS.get(module, set())
    
    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"


class PasswordResetRequest(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pendiente'),
        ('RESOLVED', 'Atendida'),
    )

    identifier = models.CharField(max_length=254, verbose_name='Usuario o correo')
    requested_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='password_reset_requests',
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING',
    )
    requested_at = models.DateTimeField(auto_now_add=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_password_reset_requests',
    )
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ('-requested_at',)
        verbose_name = 'Solicitud de cambio de contraseña'
        verbose_name_plural = 'Solicitudes de cambio de contraseña'

    def __str__(self):
        return f"{self.identifier} - {self.get_status_display()}"