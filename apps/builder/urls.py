# apps/builder/urls.py
from django.urls import path
from .views import pc_builder_view, generate_builder_quotation_pdf, download_builder_pdf

app_name = 'builder'

urlpatterns = [
    path('', pc_builder_view, name='pc_builder'),
    path('generate-pdf/', generate_builder_quotation_pdf, name='generate_pdf'),
    path('download-pdf/', download_builder_pdf, name='download_pdf'),
]