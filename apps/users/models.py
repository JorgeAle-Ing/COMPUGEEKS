# apps/users/models.py

from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Administrador'),
        ('GERENTE', 'Gerente'),
        ('SUPERVISOR', 'Supervisor de Ventas'),
        ('VENDEDOR', 'Vendedor'),
        ('TECNICO', 'Técnico'),
        ('CAJERO', 'Cajero'),
        ('ALMACEN', 'Almacén'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='VENDEDOR')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    
    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"