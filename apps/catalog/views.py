# apps/catalog/views.py
from django.shortcuts import render
from .models import Product, Category, Brand, TargetProfile

def product_list(request):
    category_id = request.GET.get('category')
    profile_id = request.GET.get('profile')
    search_query = request.GET.get('q')
    
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()
    brands = Brand.objects.all()
    profiles = TargetProfile.objects.all()
    
    # Filtrar por categoría
    if category_id:
        products = products.filter(category_id=category_id)
        
    # Filtrar por perfil de usuario (Gamers, Ingeniería, etc.)
    if profile_id:
        products = products.filter(target_profiles__id=profile_id)
        
    # Filtrar por texto de búsqueda
    if search_query:
        products = products.filter(name__icontains=search_query)
        
    return render(request, 'catalog/product_list.html', {
        'products': products,
        'categories': categories,
        'brands': brands,
        'profiles': profiles,
        'selected_category': category_id,
        'selected_profile': int(profile_id) if profile_id else None,
        'search_query': search_query,
    })