# apps/rma/urls.py
from django.urls import path
from .views import rma_list_view, create_ticket_view

app_name = 'rma'

urlpatterns = [
    path('', rma_list_view, name='rma_list'),
    path('nuevo/', create_ticket_view, name='create_ticket'),
]