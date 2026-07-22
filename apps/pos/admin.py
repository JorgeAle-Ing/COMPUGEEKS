# apps/pos/admin.py
from django.contrib import admin
from .models import Sale, SaleDetail

class SaleDetailInline(admin.TabularInline):
    model = SaleDetail
    extra = 0

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'customer_name', 'doc_type', 'payment_method', 'total', 'created_at']
    list_filter = ['doc_type', 'payment_method', 'created_at']
    inlines = [SaleDetailInline]