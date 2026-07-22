# apps/pos/urls.py
from django.urls import path
from .views import pos_terminal_view, process_pos_sale, download_last_receipt

app_name = 'pos'

urlpatterns = [
    # Se cambia name='terminal' por name='pos_terminal'
    path('', pos_terminal_view, name='pos_terminal'),
    path('process/', process_pos_sale, name='process_sale'),
    path('download-receipt/', download_last_receipt, name='download_receipt'),
]