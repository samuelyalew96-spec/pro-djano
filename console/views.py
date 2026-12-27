import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from inventory.models import Device, CommandAuditLog
from guardrails.validator import CommandGuardrails
from ai_engine.agent import NetMindAgent
from network.drivers.netmiko_driver import NetmikoExecutionDriver

def console_dashboard(request):
    devices = Device.objects.filter(is_active=True)
    recent_logs = CommandAuditLog.objects.all()[:15]
    return render(request, 'console/index.html', {'devices': devices, 'recent_logs': recent_logs})

@require_http_methods(['POST'])
def execute_ai_query(request):
    try:
        data = json.loads(request.body)
        device_id = data.get('device_id')
        user_prompt = data.get('prompt', '').strip()
        if not device_id or not user_prompt:
            return JsonResponse({'error': 'Device and prompt are required.'}, status=400)
        device = Device.objects.get(id=device_id, is_active=True)
        agent = NetMindAgent()
        translation = agent.translate_intent_to_cli(user_prompt, vendor=device.vendor)
        generated_cmd = translation.get('command', '').strip()
        is_valid, reason = CommandGuardrails.validate(generated_cmd)
        if not is_valid:
            log = CommandAuditLog.objects.create(user=None, device=device, natural_language_prompt=user_prompt, generated_command=generated_cmd, status='BLOCKED', ai_explanation=reason)
            return JsonResponse({'status': 'BLOCKED', 'command': generated_cmd, 'reason': reason, 'log_id': log.id}, status=403)
        exec_result = NetmikoExecutionDriver.execute_command(device, generated_cmd)
        if not exec_result['success']:
            log = CommandAuditLog.objects.create(user=None, device=device, natural_language_prompt=user_prompt, generated_command=generated_cmd, status='FAILED', raw_output=exec_result['error'], execution_time_ms=exec_result['execution_time_ms'])
            return JsonResponse({'status': 'FAILED', 'command': generated_cmd, 'error': exec_result['error'], 'log_id': log.id}, status=502)
        summary = agent.summarize_cli_output(user_prompt, generated_cmd, exec_result['output'])
        log = CommandAuditLog.objects.create(user=None, device=device, natural_language_prompt=user_prompt, generated_command=generated_cmd, status='SUCCESS', raw_output=exec_result['output'], ai_explanation=summary, execution_time_ms=exec_result['execution_time_ms'])
        return JsonResponse({'status': 'SUCCESS', 'command': generated_cmd, 'raw_output': exec_result['output'], 'summary': summary, 'execution_time_ms': exec_result['execution_time_ms'], 'log_id': log.id})
    except Device.DoesNotExist:
        return JsonResponse({'error': 'Selected device not found.'}, status=404)
    except Exception as exc:
        return JsonResponse({'error': str(exc)}, status=500)
