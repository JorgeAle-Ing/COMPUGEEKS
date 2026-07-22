# apps/rma/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import RmaTicket

@login_required
def rma_list_view(request):
    tickets = RmaTicket.objects.all()
    return render(request, 'rma/tickets.html', {'tickets': tickets})

@login_required
def create_ticket_view(request):
    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        customer_phone = request.POST.get('customer_phone')
        device_model = request.POST.get('device_model')
        serial_number = request.POST.get('serial_number')
        reported_issue = request.POST.get('reported_issue')
        priority = request.POST.get('priority', 'MEDIUM')
        cost = request.POST.get('cost') or 0.00

        RmaTicket.objects.create(
            customer_name=customer_name,
            customer_phone=customer_phone,
            device_model=device_model,
            serial_number=serial_number,
            reported_issue=reported_issue,
            priority=priority,
            cost=cost
        )
        return redirect('rma:rma_list')

    return render(request, 'rma/create_ticket.html')