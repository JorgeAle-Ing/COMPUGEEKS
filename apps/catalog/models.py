# apps/catalog/models.py
from django.db import models
from django.utils.text import slugify # <--- Importante para autogenerar slugs

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nombre de Categoría")
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"

    def __str__(self):
        return self.name

class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Marca")
    
    class Meta:
        verbose_name = "Marca"
        verbose_name_plural = "Marcas"

    def __str__(self):
        return self.name

class TargetProfile(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Perfil Recomendado")
    description = models.CharField(max_length=255, blank=True, null=True, verbose_name="Descripción breve")

    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuario"

    def __str__(self):
        return self.name

class Product(models.Model):
    SOCKET_CHOICES = (
        ('AM4', 'AMD AM4'), ('AM5', 'AMD AM5'),
        ('LGA1700', 'Intel LGA 1700'), ('LGA1851', 'Intel LGA 1851'),
        ('NA', 'No Aplica'),
    )
    RAM_TYPES = (
        ('DDR4', 'DDR4'), ('DDR5', 'DDR5'), ('NA', 'No Aplica'),
    )

    name = models.CharField(max_length=255, verbose_name="Nombre del Producto")
    category = models.ForeignKey(Category, on_delete=models.RESTRICT, verbose_name="Categoría")
    brand = models.ForeignKey(Brand, on_delete=models.RESTRICT, verbose_name="Marca")
    description = models.TextField(blank=True, null=True, verbose_name="Descripción Técnica")
    target_profiles = models.ManyToManyField(TargetProfile, blank=True, verbose_name="Ideal para...")
    
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio de Venta")
    stock_general = models.PositiveIntegerField(default=0, verbose_name="Stock General")
    barcode = models.CharField(max_length=100, unique=True, blank=True, null=True, verbose_name="Código de Barras")
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="Imagen Principal")
    is_active = models.BooleanField(default=True, verbose_name="Activo")
    
    socket = models.CharField(max_length=20, choices=SOCKET_CHOICES, default='NA', verbose_name="Socket Soportado")
    ram_type = models.CharField(max_length=20, choices=RAM_TYPES, default='NA', verbose_name="Tipo de Memoria RAM")
    power_wattage = models.PositiveIntegerField(default=0, verbose_name="Potencia en Watts (TDP/PSU)")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"

    def __str__(self):
        return f"{self.name} - {self.brand.name}"