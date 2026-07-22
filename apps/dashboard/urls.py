# apps/dashboard/urls.py
from django.urls import path
from .views import dashboard_view, export_dashboard_pdf

app_name = 'dashboard'

urlpatterns = [
    path('', dashboard_view, name='index'),
    path('export-pdf/', export_dashboard_pdf, name='export_pdf'),
]