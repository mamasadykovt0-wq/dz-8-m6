"""
Views that trigger async email tasks via Celery.
"""
import json
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .tasks import send_simple_email_task, send_html_email_task, send_welcome_email_task


@method_decorator(csrf_exempt, name='dispatch')
class SendSimpleEmailView(View):
    """
    POST /emails/send-simple/
    Body (JSON): { "subject": "...", "message": "...", "recipients": ["a@b.com"] }
    """

    def post(self, request):
        try:
            data = json.loads(request.body)
            subject = data.get('subject', '(no subject)')
            message = data.get('message', '')
            recipients = data.get('recipients', [])

            if not recipients:
                return JsonResponse({'error': 'recipients list is required'}, status=400)

            task = send_simple_email_task.delay(subject, message, recipients)

            return JsonResponse({
                'status': 'queued',
                'task_id': task.id,
                'message': f'Email queued for {recipients}',
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class SendWelcomeEmailView(View):
    """
    POST /emails/send-welcome/
    Body (JSON): { "name": "Alice", "email": "alice@example.com" }
    """

    def post(self, request):
        try:
            data = json.loads(request.body)
            name = data.get('name', 'User')
            email = data.get('email', '')

            if not email:
                return JsonResponse({'error': 'email is required'}, status=400)

            task = send_welcome_email_task.delay(name, email)

            return JsonResponse({
                'status': 'queued',
                'task_id': task.id,
                'message': f'Welcome email queued for {email}',
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class SendHtmlEmailView(View):
    """
    POST /emails/send-html/
    Body (JSON): {
        "subject": "...",
        "template": "emails/welcome_email.html",
        "context": {...},
        "recipients": ["a@b.com"]
    }
    """

    def post(self, request):
        try:
            data = json.loads(request.body)
            subject = data.get('subject', '(no subject)')
            template = data.get('template', 'emails/welcome_email.html')
            context = data.get('context', {})
            recipients = data.get('recipients', [])

            if not recipients:
                return JsonResponse({'error': 'recipients list is required'}, status=400)

            task = send_html_email_task.delay(subject, template, context, recipients)

            return JsonResponse({
                'status': 'queued',
                'task_id': task.id,
                'message': f'HTML email queued for {recipients}',
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


class TaskStatusView(View):
    """
    GET /emails/task-status/<task_id>/
    Check the status of a Celery task.
    """

    def get(self, request, task_id):
        from celery.result import AsyncResult
        result = AsyncResult(task_id)
        return JsonResponse({
            'task_id': task_id,
            'status': result.status,
            'result': result.result if result.ready() else None,
        })
