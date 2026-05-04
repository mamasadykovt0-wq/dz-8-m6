
Бул проект **Django**, **Celery** жана **Redis** колдонуп, электрондук каттарды **асинхрондуу** жөнөтүүнү көрсөтөт.

---


```
celery_smtp_project/
├── config/
│   ├── __init__.py       ← Celery app'ти Django'го туташтырат
│   ├── celery.py         ← Celery конфигурациясы
│   ├── settings.py       ← Django настройкалары (Email + Celery)
│   ├── urls.py
│   └── wsgi.py
├── emails/
│   ├── tasks.py          ← Celery tasks (негизги логика)
│   ├── views.py          ← API endpoint'тер
│   ├── urls.py
│   └── apps.py
├── templates/
│   └── emails/
│       └── welcome_email.html
├── manage.py
├── requirements.txt
├── .env.example
└── .gitignore
```

---



```bash
git clone https://github.com/<your-username>/celery-smtp-project.git
cd celery-smtp-project
```


```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```


```bash
pip install -r requirements.txt
```


```bash
cp .env.example .env
```

`.env`

```env
SECRET_KEY=django-insecure-ваш-ключ
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Gmail SMTP
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=yourmail@gmail.com
EMAIL_HOST_PASSWORD=xxxx-xxxx-xxxx-xxxx   # Gmail App Password

# Redis
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

> **Gmail App Password :**  
> Google Account → Security → 2-Step Verification ON → App Passwords → Generate


```bash

sudo apt install redis-server
sudo systemctl start redis


brew install redis
brew services start redis


docker run -d -p 6379:6379 redis:alpine
```


```bash
python manage.py migrate
```

---





```bash

python manage.py runserver

celery -A config worker --loglevel=info


celery -A config flower
```

---




```bash
curl -X POST http://127.0.0.1:8000/emails/send-simple/ \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Тест",
    "message": "Celery отправлено через!",
    "recipients": ["recipient@example.com"]
  }'
```


```json
{
  "status": "queued",
  "task_id": "abc123-...",
  "message": "Email queued for ['recipient@example.com']"
}
```

### Welcome email

```bash
curl -X POST http://127.0.0.1:8000/emails/send-welcome/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Азиз",
    "email": "aziz@example.com"
  }'
```



```bash
curl http://127.0.0.1:8000/emails/task-status/<task_id>/
```

---


```
Пользователь → Django View → task.delay() → Redis (Queue)
                                                    ↓
                                           Celery Worker
                                                    ↓
                                          SMTP сервери
                                                    ↓
                                           Email✅
```

1. View `send_*_task.delay(...)`
2. Task Redis queue'
3. Celery Worker
4. Django DB'(`django-celery-results`)

---



| Task | действи |
|------|--------|
| `send_simple_email_task` | простой текст email |
| `send_html_email_task` | HTML шаблон с   email |
| `send_welcome_email_task` | Приветствуем нового пользователя email |

все  tasks `max_retries=3` с конфигурацияланган — эсли ошибка эсть  автоматтическии еще действи.

---

## 🛠 Tech Stack

- **Django 4.2** — Web framework
- **Celery 5.3** — Async task queue
- **Redis** — Message broker
- **django-celery-results** — Task results in DB
- **python-decouple** — Environment variables
