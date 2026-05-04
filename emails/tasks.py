"""
Celery tasks for async email sending via SMTP.
"""
import logging
from celery import shared_task
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_simple_email_task(self, subject: str, message: str, recipient_list: list):
    """
    Send a plain-text email asynchronously.

    Args:
        subject:        Email subject line.
        message:        Plain-text body.
        recipient_list: List of recipient email addresses.
    """
    try:
        logger.info("Sending simple email to %s | Subject: %s", recipient_list, subject)

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False,
        )

        logger.info("✅ Email successfully sent to %s", recipient_list)
        return {"status": "sent", "recipients": recipient_list}

    except Exception as exc:
        logger.error("❌ Failed to send email: %s", exc)
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_html_email_task(self, subject: str, template_name: str, context: dict, recipient_list: list):
    """
    Render an HTML template and send it as a multipart email.

    Args:
        subject:        Email subject line.
        template_name:  Path to the HTML template (relative to templates/).
        context:        Template context dictionary.
        recipient_list: List of recipient email addresses.
    """
    try:
        logger.info("Sending HTML email '%s' to %s", template_name, recipient_list)

        html_content = render_to_string(template_name, context)
        text_content = context.get('message', 'Please view this email in an HTML-capable client.')

        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=recipient_list,
        )
        email.attach_alternative(html_content, "text/html")
        email.send(fail_silently=False)

        logger.info("✅ HTML email successfully sent to %s", recipient_list)
        return {"status": "sent", "template": template_name, "recipients": recipient_list}

    except Exception as exc:
        logger.error("❌ Failed to send HTML email: %s", exc)
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_welcome_email_task(self, user_name: str, user_email: str):
    """
    Send a welcome email to a newly registered user.

    Args:
        user_name:  Display name of the new user.
        user_email: Email address of the new user.
    """
    try:
        logger.info("Sending welcome email to %s <%s>", user_name, user_email)

        context = {
            'user_name': user_name,
            'user_email': user_email,
        }

        html_content = render_to_string('emails/welcome_email.html', context)
        text_content = (
            f"Hello {user_name},\n\n"
            "Welcome! We're glad you joined us.\n\n"
            "Best regards,\nThe Team"
        )

        email = EmailMultiAlternatives(
            subject='Welcome to our platform! 🎉',
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user_email],
        )
        email.attach_alternative(html_content, "text/html")
        email.send(fail_silently=False)

        logger.info("✅ Welcome email sent to %s", user_email)
        return {"status": "sent", "user": user_email}

    except Exception as exc:
        logger.error("❌ Failed to send welcome email: %s", exc)
        raise self.retry(exc=exc)
