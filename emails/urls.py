from django.urls import path
from .views import SendSimpleEmailView, SendWelcomeEmailView, SendHtmlEmailView, TaskStatusView

urlpatterns = [
    path('send-simple/', SendSimpleEmailView.as_view(), name='send-simple-email'),
    path('send-welcome/', SendWelcomeEmailView.as_view(), name='send-welcome-email'),
    path('send-html/', SendHtmlEmailView.as_view(), name='send-html-email'),
    path('task-status/<str:task_id>/', TaskStatusView.as_view(), name='task-status'),
]
