# apps/pos/views.py
import io
import json
from datetime import datetime

from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_POST
from django.db import transaction

from apps.users.decorators import module_access_required

# Módulos de ReportLab para la generación del comprobante en PDF
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# Modelos del sistema
from apps.catalog.models import Product
from .models import Sale, SaleDetail  # <--- Modelos actualizados


@module_access_required('pos')
def pos_terminal_view(request):
    products = Product.objects.filter(is_active=True).select_related('brand', 'category')
    return render(request, 'pos/terminal.html', {
        'products': products
    })


@module_access_required('pos')
@require_POST
@transaction.atomic
def process_pos_sale(request):
    try:
        data = json.loads(request.body)
        items = data.get('items', [])  # Lista de ítems: [{'id': 1, 'cantidad': 2}, ...]
        client_name = data.get('client_name', 'Cliente General').strip() or 'Cliente General'
        client_doc = data.get('client_doc', '-').strip() or '-'
        comprobante_tipo_input = data.get('comprobante', 'Boleta Electrónica')
        metodo_pago_input = data.get('metodo_pago', 'Efectivo')

        if not items:
            return JsonResponse({'success': False, 'error': 'El detalle del pedido está vacío.'}, status=400)

        # Mapeo de valores frontend hacia las opciones de los modelos Sale
        DOC_TYPE_MAP = {
            'Boleta Electrónica': 'BOLETA',
            'Factura Electrónica': 'FACTURA',
            'Proforma / Cotización': 'PROFORMA',
            'BOLETA': 'BOLETA',
            'FACTURA': 'FACTURA',
            'PROFORMA': 'PROFORMA',
        }
        PAYMENT_METHOD_MAP = {
            'Efectivo': 'CASH',
            'Tarjeta': 'CARD',
            'Yape / Plin': 'YAPE_PLIN',
            'Pago Mixto': 'MIXED',
            'CASH': 'CASH',
            'CARD': 'CARD',
            'YAPE_PLIN': 'YAPE_PLIN',
            'MIXED': 'MIXED',
        }

        doc_type = DOC_TYPE_MAP.get(comprobante_tipo_input, 'BOLETA')
        payment_method = PAYMENT_METHOD_MAP.get(metodo_pago_input, 'CASH')

        # 1. Crear la Venta en la Base de Datos
        sale = Sale.objects.create(
            user=request.user,
            customer_name=client_name,
            customer_doc=client_doc,
            doc_type=doc_type,
            payment_method=payment_method,
            total=0.0
        )

        total_venta = 0.0
        ticket_items_data = []

        # 2. Validar stock, descontar de la BD y registrar el detalle de la venta
        for item in items:
            product_id = item.get('id')
            cantidad = int(item.get('cantidad', 1))

            product = get_object_or_404(Product, id=product_id)

            if product.stock_general < cantidad:
                return JsonResponse({
                    'success': False,
                    'error': f'Stock insuficiente para "{product.name}". Stock disponible: {product.stock_general} u.'
                }, status=400)

            # Reducción de stock general
            product.stock_general -= cantidad
            product.save()

            subtotal = float(product.price) * cantidad
            total_venta += subtotal

            # Guardar en SaleDetail
            SaleDetail.objects.create(
                sale=sale,
                product=product,
                quantity=cantidad,
                unit_price=product.price,
                subtotal=subtotal
            )

            ticket_items_data.append({
                'name': product.name,
                'cantidad': cantidad,
                'price': float(product.price),
                'subtotal': subtotal
            })

        # Actualizar el total final de la Venta
        sale.total = total_venta
        sale.save()

        # 3. Generar el comprobante en PDF (ReportLab)
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        story = []

        # Paleta de colores corporativa COMPUGEEKS
        PRIMARY_COLOR = colors.HexColor("#10B981")  # Verde Neón
        DARK_HEADER = colors.HexColor("#0F172A")    # Slate Oscuro
        TEXT_MAIN = colors.HexColor("#1E293B")
        TEXT_MUTED = colors.HexColor("#64748B")
        BORDER_COLOR = colors.HexColor("#E2E8F0")

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'Title', parent=styles['Heading1'], fontSize=16, leading=20, textColor=PRIMARY_COLOR, fontName="Helvetica-Bold"
        )
        sub_style = ParagraphStyle(
            'Sub', parent=styles['Normal'], fontSize=9, textColor=TEXT_MUTED
        )
        cell_style = ParagraphStyle(
            'Cell', parent=styles['Normal'], fontSize=8.5, leading=11, textColor=TEXT_MAIN
        )
        cell_bold = ParagraphStyle('CellB', parent=cell_style, fontName="Helvetica-Bold")
        cell_header = ParagraphStyle('CellH', parent=cell_style, fontName="Helvetica-Bold", textColor=colors.white)

        # Encabezado del Comprobante
        nro_comprobante = f"COMP-{sale.id:06d}"
        story.append(Paragraph("COMPUGEEKS — COMPROBANTE DE VENTA", title_style))
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<b>Tipo:</b> {sale.get_doc_type_display()} | <b>N° Comprobante:</b> {nro_comprobante}", sub_style))
        story.append(Paragraph(f"<b>Fecha:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')} | <b>Cajero:</b> {request.user.username}", sub_style))
        story.append(Spacer(1, 12))

        # Información del Cliente y Venta
        client_info = [
            [Paragraph(f"<b>Cliente:</b> {client_name}", cell_style), Paragraph(f"<b>DNI / RUC:</b> {client_doc}", cell_style)],
            [Paragraph(f"<b>Método de Pago:</b> {sale.get_payment_method_display()}", cell_style), Paragraph("<b>Punto de Venta:</b> Caja 01 - Tienda Puno", cell_style)]
        ]
        client_table = Table(client_info, colWidths=[270, 270])
        client_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ('BOX', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(client_table)
        story.append(Spacer(1, 15))

        # Detalle de Productos
        table_data = [[
            Paragraph("PRODUCTO", cell_header),
            Paragraph("CANT.", cell_header),
            Paragraph("P. UNITARIO", cell_header),
            Paragraph("SUBTOTAL", cell_header)
        ]]

        for itm in ticket_items_data:
            table_data.append([
                Paragraph(itm['name'], cell_style),
                Paragraph(f"{itm['cantidad']} u.", cell_bold),
                Paragraph(f"S/ {itm['price']:,.2f}", cell_style),
                Paragraph(f"S/ {itm['subtotal']:,.2f}", cell_bold),
            ])

        # Fila Total
        table_data.append([
            Paragraph("<b>TOTAL A PAGAR</b>", cell_bold),
            "", "",
            Paragraph(f"<b>S/ {total_venta:,.2f}</b>", cell_bold)
        ])

        item_table = Table(table_data, colWidths=[260, 60, 110, 110])
        item_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), DARK_HEADER),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('SPAN', (0, -1), (2, -1)),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#F1F5F9")),
        ]))
        story.append(item_table)

        # Construir archivo PDF
        doc.build(story)
        buffer.seek(0)

        # Guardar en la sesión para permitir su descarga en la siguiente solicitud
        request.session['last_pdf_receipt'] = buffer.getvalue().hex()

        return JsonResponse({
            'success': True,
            'message': 'Transacción procesada correctamente. Venta registrada en la BD.',
            'redirect_url': '/pos/download-receipt/'
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@module_access_required('pos')
def download_last_receipt(request):
    hex_data = request.session.get('last_pdf_receipt')
    if not hex_data:
        return HttpResponse("No hay un comprobante reciente para descargar.", status=404)

    pdf_bytes = bytes.fromhex(hex_data)
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Comprobante_COMPUGEEKS.pdf"'
    return response