# apps/inventory/admin.py
from django.contrib import admin
from .models import ProductItem

@admin.register(ProductItem)
class ProductItemAdmin(admin.ModelAdmin):
    list_display = ['product', 'serial_number', 'status', 'created_at']
    search_fields = ['serial_number', 'product__name']
    list_filter = ['status']
