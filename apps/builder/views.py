# apps/builder/views.py
import io
import json
from datetime import datetime

from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_POST
from django.db import transaction

from apps.users.decorators import module_access_required

# Módulos de ReportLab para la generación del PDF de Proforma / Cotización
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from apps.catalog.models import Product


@module_access_required('builder')
def pc_builder_view(request):
    # Usamos __icontains para que coincida sin importar si es singular o plural
    cpus = Product.objects.filter(category__name__icontains='Procesador', is_active=True)
    motherboards = Product.objects.filter(category__name__icontains='Placa', is_active=True)
    rams = Product.objects.filter(category__name__icontains='RAM', is_active=True)
    gpus = Product.objects.filter(category__name__icontains='Video', is_active=True)
    psus = Product.objects.filter(category__name__icontains='Fuente', is_active=True)
    cases = Product.objects.filter(category__name__icontains='Gabinete', is_active=True)
    storages = Product.objects.filter(category__name__icontains='Almacenamiento', is_active=True)

    context = {
        'cpus': cpus,
        'motherboards': motherboards,
        'rams': rams,
        'gpus': gpus,
        'psus': psus,
        'cases': cases,
        'storages': storages,
    }
    return render(request, 'builder/configurator.html', context)


@module_access_required('builder')
@require_POST
@transaction.atomic
def generate_builder_quotation_pdf(request):
    """
    RF-TE-01: Algoritmos automáticos de validación de compatibilidad técnica básica.
    RF-TE-02: Descarga automatizada e integral del inventario general al aprobar la orden.
    RF-TE-03: Registro de componentes por número de serie y generación de Proforma / Cotización.
    """
    try:
        data = json.loads(request.body)
        component_ids = data.get('components', [])  # Lista de IDs de componentes seleccionados
        client_name = data.get('client_name', 'Cliente General').strip() or 'Cliente General'
        client_doc = data.get('client_doc', '-').strip() or '-'
        
        # Datos energéticos enviados desde el frontend
        req_total_watts = data.get('total_watts', None)
        req_psu_watts = data.get('psu_watts', None)

        if not component_ids:
            return JsonResponse({'success': False, 'error': 'No se seleccionó ningún componente para la proforma.'}, status=400)

        # Buscar los productos seleccionados
        products = Product.objects.filter(id__in=component_ids).select_related('brand', 'category')
        
        # --- RF-TE-01: VALIDACIÓN DE COMPATIBILIDAD TÉCNICA ---
        cpu = products.filter(category__name__icontains='Procesador').first()
        mb = products.filter(category__name__icontains='Placa').first()
        ram = products.filter(category__name__icontains='RAM').first()
        psu = products.filter(category__name__icontains='Fuente').first()

        # 1. Validar Socket (Procesador vs Placa Madre)
        if cpu and mb:
            cpu_socket = getattr(cpu, 'socket', None)
            mb_socket = getattr(mb, 'socket', None)
            if cpu_socket and mb_socket and cpu_socket.upper() != mb_socket.upper():
                return JsonResponse({
                    'success': False, 
                    'error': f'Incompatibilidad de Socket: Procesador ({cpu_socket}) no coincide con Placa Madre ({mb_socket}).'
                }, status=400)

        # 2. Validar Tipo de Memoria RAM (RAM vs Placa Madre)
        if ram and mb:
            ram_type = getattr(ram, 'ram_type', None)
            mb_ram_type = getattr(mb, 'ram_type', None)
            if ram_type and mb_ram_type and ram_type.upper() != mb_ram_type.upper():
                return JsonResponse({
                    'success': False, 
                    'error': f'Incompatibilidad de RAM: Memoria ({ram_type}) no es soportada por la Placa Madre ({mb_ram_type}).'
                }, status=400)

        total_price = 0
        total_tdp = 0
        items_data = []

        # --- RF-TE-02: DESCUENTO INTEGRAL DEL INVENTARIO GENERAL ---
        for product in products:
            if product.stock_general < 1:
                return JsonResponse({
                    'success': False, 
                    'error': f'Stock insuficiente para el componente: {product.name}'
                }, status=400)

            # Descuento atómico de 1 unidad de stock por pieza del ensamble
            product.stock_general -= 1
            product.save()

            subtotal = float(product.price)
            total_price += subtotal

            # Acumular consumo energético (Watts / TDP)
            tdp = getattr(product, 'tdp_watts', 0) or getattr(product, 'power_wattage', 0) or 0
            total_tdp += tdp

            # --- RF-TE-03: FICHA TÉCNICA Y NÚMERO DE SERIE ---
            serial_code = f"SN-{product.id:04d}-{datetime.now().strftime('%m%d%H%M')}"

            items_data.append({
                'category': product.category.name if product.category else 'Componente',
                'name': product.name,
                'brand': product.brand.name if product.brand else '-',
                'serial': serial_code,
                'price': subtotal
            })

        # Capacidad de la fuente de poder elegida
        psu_capacity = getattr(psu, 'tdp_watts', 0) or getattr(psu, 'power_wattage', 0) or 0 if psu else 0

        # Definir valores finales de Watts para la ficha del PDF
        final_total_watts = req_total_watts if (req_total_watts is not None and req_total_watts > 0) else total_tdp
        final_psu_watts = req_psu_watts if (req_psu_watts is not None and req_psu_watts > 0) else psu_capacity

        # 3. Validar Consumo de Fuente de Poder vs TDP
        if psu and psu_capacity > 0 and final_total_watts > psu_capacity:
            return JsonResponse({
                'success': False,
                'error': f'Consumo Energético Excesivo: El sistema requiere ~{final_total_watts}W pero la Fuente seleccionada es de {psu_capacity}W.'
            }, status=400)

        # --- GENERACIÓN DEL PDF (PROFORMA / COTIZACIÓN) ---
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

        # Estilos visuales COMPUGEEKS
        PRIMARY_COLOR = colors.HexColor("#10B981") # Verde Neón
        DARK_HEADER = colors.HexColor("#0F172A")   # Slate Oscuro
        DARK_CARD = colors.HexColor("#1E293B")     # Fondo Tarjeta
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

        # Encabezado del PDF
        nro_proforma = f"PROF-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        story.append(Paragraph("COMPUGEEKS — PROFORMA & COTIZACIÓN 'ARMA TU PC'", title_style))
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<b>N° Cotización:</b> {nro_proforma} | <b>Fecha:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}", sub_style))
        story.append(Paragraph(f"<b>Cliente:</b> {client_name} | <b>DNI/RUC:</b> {client_doc} | <b>Atendido por:</b> {request.user.username}", sub_style))
        story.append(Spacer(1, 12))

        # Tabla de Componentes Seleccionados
        table_data = [[
            Paragraph("CATEGORÍA / COMPONENTE", cell_header),
            Paragraph("MARCA", cell_header),
            Paragraph("N° SERIE (FICHA)", cell_header),
            Paragraph("PRECIO", cell_header)
        ]]

        for itm in items_data:
            table_data.append([
                Paragraph(f"<b>[{itm['category']}]</b> {itm['name']}", cell_style),
                Paragraph(itm['brand'], cell_style),
                Paragraph(itm['serial'], cell_bold),
                Paragraph(f"S/ {itm['price']:,.2f}", cell_bold),
            ])

        # Fila del Total General
        table_data.append([
            Paragraph("<b>TOTAL PRESUPUESTO ESTIMADO</b>", cell_bold),
            "", "",
            Paragraph(f"<b>S/ {total_price:,.2f}</b>", cell_bold)
        ])

        item_table = Table(table_data, colWidths=[240, 80, 120, 100])
        item_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), DARK_HEADER),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('SPAN', (0, -1), (2, -1)),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#F1F5F9")),
        ]))
        story.append(item_table)
        story.append(Spacer(1, 14))

        # --- FICHA DE CONSUMO ENERGÉTICO (TDP & PSU) ---
        watts_header_style = ParagraphStyle('WattsH', parent=cell_style, fontName="Helvetica-Bold", fontSize=9, textColor=colors.white)
        watts_label_style = ParagraphStyle('WattsL', parent=cell_style, fontSize=9, textColor=colors.HexColor("#475569"))
        watts_val_style = ParagraphStyle('WattsV', parent=cell_style, fontName="Helvetica-Bold", fontSize=9, textColor=DARK_HEADER, alignment=2)

        energy_table_data = [
            [Paragraph("RESUMEN DE CONSUMO ENERGÉTICO", watts_header_style), ""],
            [Paragraph("Consumo Estimado (TDP):", watts_label_style), Paragraph(f"{final_total_watts} W", watts_val_style)],
            [Paragraph("Capacidad Fuente (PSU):", watts_label_style), Paragraph(f"{final_psu_watts} W", watts_val_style)],
        ]

        energy_table = Table(energy_table_data, colWidths=[240, 100])
        energy_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), DARK_CARD),
            ('SPAN', (0, 0), (1, 0)),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(energy_table)
        story.append(Spacer(1, 12))

        # Nota final
        story.append(Paragraph("<b>Nota:</b> Esta proforma certifica la compatibilidad técnica de los componentes y la reserva con descuento directo del inventario general.", sub_style))

        # Construir y guardar PDF en sesión
        doc.build(story)
        buffer.seek(0)

        request.session['last_builder_pdf'] = buffer.getvalue().hex()

        return JsonResponse({
            'success': True,
            'message': 'Orden de ensamblaje validada. Stock descontado y Proforma lista.',
            'redirect_url': '/builder/download-pdf/'
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@module_access_required('builder')
def download_builder_pdf(request):
    hex_data = request.session.get('last_builder_pdf')
    if not hex_data:
        return HttpResponse("No hay proforma reciente disponible para descargar.", status=404)

    pdf_bytes = bytes.fromhex(hex_data)
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Proforma_Cotizacion_COMPUGEEKS.pdf"'
    return response