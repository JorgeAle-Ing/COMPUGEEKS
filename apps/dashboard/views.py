# apps/dashboard/views.py
import io
from datetime import datetime

from django.shortcuts import render
from django.http import HttpResponse
from django.db.models import Sum, F

from apps.users.decorators import module_access_required

# Módulos de ReportLab para la generación de PDF
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# Modelos del sistema
from apps.catalog.models import Product
from apps.rma.models import RmaTicket


@module_access_required('dashboard')
def dashboard_view(request):
    # Métricas de Catálogo e Inventario
    total_products = Product.objects.filter(is_active=True).count()
    low_stock_products = Product.objects.filter(stock_general__lte=5, is_active=True)
    
    # Valorización total del inventario (Precio * Stock)
    inventory_value = Product.objects.filter(is_active=True).aggregate(
        total=Sum(F('price') * F('stock_general'))
    )['total'] or 0.00

    # Métricas de Soporte / RMA
    pending_rma = RmaTicket.objects.exclude(status='DELIVERED').count()
    recent_rma = RmaTicket.objects.all().order_by('-created_at')[:5]

    context = {
        'total_products': total_products,
        'low_stock_count': low_stock_products.count(),
        'low_stock_products': low_stock_products[:6],
        'pending_rma_count': pending_rma,
        'recent_rma': recent_rma,
        'inventory_value': inventory_value,
    }
    return render(request, 'dashboard/index.html', context)


@module_access_required('dashboard')
def export_dashboard_pdf(request):
    # 1. Obtener las métricas actualizadas de la BD
    total_products = Product.objects.filter(is_active=True).count()
    low_stock_products = Product.objects.filter(stock_general__lte=5, is_active=True)
    
    inventory_value = Product.objects.filter(is_active=True).aggregate(
        total=Sum(F('price') * F('stock_general'))
    )['total'] or 0.00

    pending_rma_count = RmaTicket.objects.exclude(status='DELIVERED').count()
    recent_rma = RmaTicket.objects.all().order_by('-created_at')[:8]

    # 2. Inicializar documento PDF en memoria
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

    # Colores corporativos COMPUGEEKS
    PRIMARY_COLOR = colors.HexColor("#10B981")  # Verde Neón
    DARK_HEADER = colors.HexColor("#0F172A")    # Fondo Oscuro Slate
    TEXT_MAIN = colors.HexColor("#1E293B")
    TEXT_MUTED = colors.HexColor("#64748B")
    BORDER_COLOR = colors.HexColor("#E2E8F0")

    # Estilos de tipografía
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=PRIMARY_COLOR,
        fontName="Helvetica-Bold"
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontSize=9,
        textColor=TEXT_MUTED
    )
    section_heading = ParagraphStyle(
        'SecHead',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        textColor=PRIMARY_COLOR,
        fontName="Helvetica-Bold"
    )
    
    cell_style = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=8, leading=10, textColor=TEXT_MAIN)
    cell_bold = ParagraphStyle('CellB', parent=cell_style, fontName="Helvetica-Bold")
    cell_header = ParagraphStyle('CellH', parent=cell_style, fontName="Helvetica-Bold", textColor=colors.white)

    # 3. Encabezado del PDF
    story.append(Paragraph("COMPUGEEKS — Reporte Ejecutivo ERP", title_style))
    story.append(Spacer(1, 4))
    fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
    story.append(Paragraph(f"Visión general del estado comercial, inventario y soporte | Generado: {fecha_actual}", subtitle_style))
    story.append(Spacer(1, 15))

    # 4. Tabla de Métricas Principales (KPIs)
    kpi_data = [
        [
            Paragraph("<b>VALOR DEL INVENTARIO</b>", cell_style),
            Paragraph("<b>CATÁLOGO ACTIVO</b>", cell_style),
            Paragraph("<b>STOCK CRÍTICO (&le; 5 U)</b>", cell_style),
            Paragraph("<b>TICKETS RMA EN TALLER</b>", cell_style),
        ],
        [
            Paragraph(f"S/ {inventory_value:,.2f}", cell_bold),
            Paragraph(str(total_products), cell_bold),
            Paragraph(str(low_stock_products.count()), cell_bold),
            Paragraph(str(pending_rma_count), cell_bold),
        ]
    ]
    
    kpi_table = Table(kpi_data, colWidths=[135, 135, 135, 135])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 20))

    # 5. Sección: Alertas de Reabastecimiento
    story.append(Paragraph("• Alertas de Reabastecimiento", section_heading))
    story.append(Spacer(1, 8))

    table_data = [[
        Paragraph("PRODUCTO", cell_header),
        Paragraph("MARCA", cell_header),
        Paragraph("STOCK", cell_header),
        Paragraph("PRECIO", cell_header)
    ]]

    for prod in low_stock_products:
        brand_name = getattr(prod.brand, 'name', str(prod.brand)) if hasattr(prod, 'brand') and prod.brand else '-'
        table_data.append([
            Paragraph(str(prod.name), cell_style),
            Paragraph(str(brand_name), cell_style),
            Paragraph(f"{prod.stock_general} u.", cell_bold),
            Paragraph(f"S/ {prod.price:,.2f}" if prod.price else "S/ 0.00", cell_style),
        ])

    if len(table_data) == 1:
        table_data.append([Paragraph("No hay productos con stock crítico actualmente.", cell_style), "", "", ""])

    alert_table = Table(table_data, colWidths=[240, 100, 80, 120])
    alert_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), DARK_HEADER),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(alert_table)
    story.append(Spacer(1, 20))

    # 6. Sección: Últimos Tickets de Soporte
    story.append(Paragraph("• Últimos Tickets de Soporte", section_heading))
    story.append(Spacer(1, 8))

    ticket_data = [[
        Paragraph("CÓDIGO", cell_header),
        Paragraph("CLIENTE", cell_header),
        Paragraph("EQUIPO", cell_header),
        Paragraph("ESTADO", cell_header)
    ]]

    for t in recent_rma:
        code = getattr(t, 'code', getattr(t, 'ticket_number', f"RMA-{t.id}"))
        client = getattr(t, 'client_name', getattr(t, 'client', '-'))
        device = getattr(t, 'device_model', getattr(t, 'equipment', getattr(t, 'device', '-')))
        status_display = t.get_status_display() if hasattr(t, 'get_status_display') else str(t.status)

        ticket_data.append([
            Paragraph(str(code), cell_bold),
            Paragraph(str(client), cell_style),
            Paragraph(str(device), cell_style),
            Paragraph(str(status_display), cell_style),
        ])

    if len(ticket_data) == 1:
        ticket_data.append([Paragraph("No hay tickets registrados recientemente.", cell_style), "", "", ""])

    ticket_table = Table(ticket_data, colWidths=[100, 140, 180, 120])
    ticket_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), DARK_HEADER),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(ticket_table)

    # 7. Renderizar y devolver la respuesta HTTP en PDF
    doc.build(story)
    buffer.seek(0)

    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="Reporte_General_COMPUGEEKS_{datetime.now().strftime("%Y%m%d")}.pdf"'
    return response