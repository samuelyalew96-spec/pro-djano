import json

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_http_methods, require_POST

from inventory.models import Device

from .models import Ticket


def _can_view_ticket(user, ticket):
    return (
        getattr(user, 'role', '') in (user.Role.ADMIN, user.Role.ENGINEER, user.Role.VIEWER)
        or ticket.reporter_id == user.id
    )


@login_required
def ticket_list(request):
    if getattr(request.user, 'role', '') == request.user.Role.ENDUSER:
        tickets = Ticket.objects.filter(reporter=request.user)
    else:
        tickets = Ticket.objects.all()
    return render(request, 'helpdesk/tickets.html', {'tickets': tickets})


@login_required
@require_http_methods(['GET', 'POST'])
def ticket_create(request):
    if request.method == 'GET':
        return render(request, 'helpdesk/ticket_form.html', {'devices': Device.objects.filter(is_active=True)})
    if request.content_type and 'application/json' in request.content_type:
        try:
            data = json.loads(request.body or '{}')
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Request body must be valid JSON.'}, status=400)
    else:
        data = request.POST
    description = str(data.get('description', '')).strip()[:5000]
    if not description:
        return JsonResponse({'error': 'Description is required.'}, status=400)
    device = None
    device_id = data.get('device_id')
    if device_id:
        device = get_object_or_404(Device, pk=device_id, is_active=True)
    ticket = Ticket.objects.create(reporter=request.user, device=device, description=description)
    if request.content_type and 'application/json' in request.content_type:
        return JsonResponse({'id': ticket.id, 'status': ticket.status}, status=201)
    return render(request, 'helpdesk/ticket_detail.html', {'ticket': ticket})


@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, pk=ticket_id)
    if not _can_view_ticket(request.user, ticket):
        raise PermissionDenied
    if request.content_type and 'application/json' in request.content_type:
        return JsonResponse({
            'id': ticket.id,
            'status': ticket.status,
            'description': ticket.description,
            'diagnosis': ticket.diagnosis,
            'evidence': ticket.evidence,
        })
    return render(request, 'helpdesk/ticket_detail.html', {'ticket': ticket})


@login_required
@require_POST
def diagnose_ticket(request, ticket_id):
    if not getattr(request.user, 'can_operate', False):
        raise PermissionDenied
    ticket = get_object_or_404(Ticket, pk=ticket_id)
    evidence = []
    if ticket.device_id:
        evidence.append({
            'check': 'device mapping',
            'device': ticket.device.name,
            'status': 'mapped',
        })
    evidence.append({'check': 'description review', 'status': 'manual evidence required'})
    ticket.status = 'diagnosing'
    ticket.diagnosis = 'Read-only diagnostics collected; engineer review required.'
    ticket.evidence = evidence
    ticket.save(update_fields=['status', 'diagnosis', 'evidence'])
    return JsonResponse({'id': ticket.id, 'status': ticket.status, 'evidence': evidence})


@login_required
@require_POST
def escalate_ticket(request, ticket_id):
    if not getattr(request.user, 'can_operate', False):
        raise PermissionDenied
    ticket = get_object_or_404(Ticket, pk=ticket_id)
    ticket.status = 'escalated'
    ticket.save(update_fields=['status'])
    return JsonResponse({'id': ticket.id, 'status': ticket.status})


@login_required
@require_POST
def resolve_ticket(request, ticket_id):
    if not getattr(request.user, 'can_operate', False):
        raise PermissionDenied
    ticket = get_object_or_404(Ticket, pk=ticket_id)
    ticket.status = 'resolved'
    ticket.save(update_fields=['status'])
    return JsonResponse({'id': ticket.id, 'status': ticket.status})
