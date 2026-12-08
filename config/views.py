from django.db.models import Q
from django.shortcuts import render

from apps.catalog.models import Product
from apps.inventory.models import ProductItem
from apps.pos.models import Sale, SaleDetail
from apps.rma.models import RmaTicket


def global_search_view(request):
    query = request.GET.get('q', '').strip()[:100]
    user = request.user
    can_inventory = user.is_authenticated and user.can_access_module('inventory')
    can_warranty_lookup = (
        user.is_authenticated and user.can_access_module('warranty_lookup')
    )
    can_rma = user.is_authenticated and user.can_access_module('rma')
    can_pos = user.is_authenticated and user.can_access_module('pos')

    products = Product.objects.none()
    serial_items = ProductItem.objects.none()
    sales_by_serial = SaleDetail.objects.none()
    sales_by_customer = Sale.objects.none()
    tickets = RmaTicket.objects.none()

    if query:
        products = Product.objects.filter(
            Q(name__icontains=query)
            | Q(brand__name__icontains=query)
            | Q(category__name__icontains=query)
            | Q(barcode__icontains=query),
            is_active=True,
        ).select_related('brand', 'category').order_by('name')[:10]

        if can_inventory or can_warranty_lookup:
            serial_query = Q(serial_number__icontains=query)
            if can_inventory:
                serial_query |= Q(product__name__icontains=query)
            serial_items = ProductItem.objects.filter(
                serial_query,
            ).select_related('product').order_by('-created_at')[:10]

        if can_warranty_lookup:
            sales_by_serial = SaleDetail.objects.filter(
                serial_item__serial_number__icontains=query,
            ).select_related(
                'sale',
                'product',
                'serial_item',
            ).order_by('-sale__created_at')[:10]

        if can_pos:
            sales_query = (
                Q(customer_name__icontains=query)
                | Q(customer_doc__icontains=query)
            )
            if query.isdigit():
                sales_query |= Q(pk=int(query))
            sales_by_customer = Sale.objects.filter(
                sales_query,
            ).order_by('-created_at')[:10]

        if can_rma:
            tickets = RmaTicket.objects.filter(
                Q(ticket_code__icontains=query)
                | Q(customer_name__icontains=query)
                | Q(device_model__icontains=query)
                | Q(serial_number__icontains=query)
            ).order_by('-created_at')[:10]

    return render(request, 'search/results.html', {
        'query': query,
        'products': products,
        'serial_items': serial_items,
        'sales_by_serial': sales_by_serial,
        'sales_by_customer': sales_by_customer,
        'tickets': tickets,
        'searched': bool(query),
    })
