# config/urls.py
# config/urls.py
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static

from .views import global_search_view

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Rutas de autenticación (Login, Logout, etc.)
    path('accounts/', include('django.contrib.auth.urls')),
    
    path('catalog/', include('apps.catalog.urls', namespace='catalog')),

    path('pos/', include('apps.pos.urls', namespace='pos')),

    path('builder/', include('apps.builder.urls', namespace='builder')),
    
    path('rma/', include('apps.rma.urls', namespace='rma')),
    
    path('dashboard/', include('apps.dashboard.urls', namespace='dashboard')),
    path('inventory/', include('apps.inventory.urls', namespace='inventory')),
    path('users/', include('apps.users.urls')),
    path('buscar/', global_search_view, name='global_search'),
    # Home
    path('', TemplateView.as_view(template_name='home.html'), name='home'),

    
]

# Configuración para servir archivos Media (imágenes de productos) en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)