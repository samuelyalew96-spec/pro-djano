import json
import logging

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from ai_engine.agent import propose, redact
from guardrails.validator import validate
from inventory.models import CommandLog, Device
from network.drivers.netmiko_driver import DeviceError, execute


logger = logging.getLogger(__name__)


def _require_operator(user):
    if not getattr(user, 'can_operate', False):
        raise PermissionDenied


def _run(log):
    try:
        result = execute(log.device, log.commands, log.risk)
        log.output = redact(result)
        log.status = 'success'
    except DeviceError as exc:
        log.output = str(exc)
        log.status = 'failed'
    log.save(update_fields=['output', 'status'])
    return JsonResponse({
        'id': log.id,
        'status': log.status,
        'output': log.output,
    })


@login_required
def console_dashboard(request):
    devices = Device.objects.filter(is_active=True)
    recent_logs = CommandLog.objects.all()[:15]
    return render(request, 'console/index.html', {
        'devices': devices,
        'recent_logs': recent_logs,
    })


@login_required
@require_POST
def ask(request, device_id):
    _require_operator(request.user)
    device = get_object_or_404(Device, pk=device_id, is_active=True)
    if request.content_type and 'application/json' in request.content_type:
        try:
            data = json.loads(request.body or '{}')
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Request body must be valid JSON.'}, status=400)
        if not isinstance(data, dict):
            return JsonResponse({'error': 'Request body must be a JSON object.'}, status=400)
        text = data.get('prompt', '')
    else:
        text = request.POST.get('prompt', '')
    text = text.strip()[:1000]
    if not text:
        return JsonResponse({'error': 'Empty request'}, status=400)
    try:
        commands, explanation = propose(text)
    except Exception:
        logger.exception('AI service error')
        return JsonResponse({'error': 'AI service unavailable'}, status=503)

    risk, reason = validate(commands, device.protected_interfaces)
    log = CommandLog.objects.create(
        user=request.user,
        device=device,
        prompt=redact(text),
        commands=commands,
        risk=risk,
        status={'read': 'running', 'config': 'pending', 'blocked': 'blocked'}[risk],
    )
    if risk == 'read':
        return _run(log)
    if risk == 'blocked':
        log.output = reason
        log.save(update_fields=['output'])
        return JsonResponse({
            'id': log.id,
            'status': 'blocked',
            'commands': commands,
            'reason': reason,
            'explanation': explanation,
        }, status=200)
    return JsonResponse({
        'id': log.id,
        'status': log.status,
        'commands': commands,
        'reason': reason,
        'explanation': explanation,
    })


@login_required
@require_POST
def approve(request, log_id):
    _require_operator(request.user)
    claimed = CommandLog.objects.filter(
        pk=log_id,
        status='pending',
        risk='config',
    ).update(status='running', approved_by=request.user)
    if not claimed:
        return JsonResponse({'error': 'Not pending'}, status=409)
    log = CommandLog.objects.select_related('device').get(pk=log_id)
    risk, reason = validate(log.commands, log.device.protected_interfaces)
    if risk != 'config' or not log.device.is_active:
        log.status = 'blocked'
        log.output = reason
        log.save(update_fields=['status', 'output'])
        return JsonResponse({'status': 'blocked'}, status=403)
    return _run(log)


@login_required
@require_POST
def reject(request, log_id):
    _require_operator(request.user)
    if request.content_type and 'application/json' in request.content_type:
        try:
            data = json.loads(request.body or '{}')
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Request body must be valid JSON.'}, status=400)
        if not isinstance(data, dict):
            return JsonResponse({'error': 'Request body must be a JSON object.'}, status=400)
        reason = data.get('reason', '')
    else:
        reason = request.POST.get('reason', '')
    reason = redact(str(reason).strip()[:500])
    claimed = CommandLog.objects.filter(
        pk=log_id,
        status='pending',
        risk='config',
    ).update(status='rejected')
    if not claimed:
        return JsonResponse({'error': 'Not pending'}, status=409)
    log = CommandLog.objects.select_related('device').get(pk=log_id)
    log.output = reason
    log.save(update_fields=['output'])
    return JsonResponse({'id': log_id, 'status': 'rejected'})


# Compatibility wrappers for the original prototype routes.
@login_required
@require_POST
def execute_ai_query(request):
    if request.content_type and 'application/json' in request.content_type:
        try:
            data = json.loads(request.body or '{}')
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Request body must be valid JSON.'}, status=400)
        if not isinstance(data, dict):
            return JsonResponse({'error': 'Request body must be a JSON object.'}, status=400)
        device_id = data.get('device_id')
    else:
        device_id = request.POST.get('device_id')
    if not device_id:
        return JsonResponse({'error': 'Device and prompt are required.'}, status=400)
    return ask(request, int(device_id))


approve_command = approve
reject_command = reject
