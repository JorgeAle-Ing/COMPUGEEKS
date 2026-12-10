from django.db.models import Q, Sum
from django.shortcuts import render

from apps.catalog.models import Product
from apps.users.decorators import module_access_required

from .models import ProductItem


@module_access_required('inventory')
def inventory_list_view(request):
    query = request.GET.get('q', '').strip()[:100]
    products = Product.objects.filter(is_active=True).select_related(
        'category',
        'brand',
    )
    serial_items = ProductItem.objects.select_related('product')

    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(barcode__icontains=query)
            | Q(category__name__icontains=query)
            | Q(brand__name__icontains=query)
        )
        serial_items = serial_items.filter(
            Q(serial_number__icontains=query)
            | Q(product__name__icontains=query)
        )

    active_products = Product.objects.filter(is_active=True)
    return render(request, 'inventory/inventory_list.html', {
        'query': query,
        'products': products.order_by('name')[:50],
        'serial_items': serial_items.order_by('-created_at')[:50],
        'total_products': active_products.count(),
        'total_units': active_products.aggregate(total=Sum('stock_general'))['total'] or 0,
        'low_stock_count': active_products.filter(stock_general__lte=5).count(),
    })
