from celery import Celery
import os
import django
from celery.schedules import crontab


# Установка переменной окружения для Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Создание экземпляра Celery
app = Celery('config')

# Настройка Celery из Django settings с namespace CELERY
app.config_from_object('django.conf:settings', namespace='CELERY')

# Важно: инициализировать Django
django.setup()

# Автообнаружение задач во всех установленных приложениях
from django.conf import settings
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)

# Расписание периодических задач
app.conf.beat_schedule = {
    'auto-cancel-expired-bookings': {
        'task': 'booking.tasks.auto_cancel_expired_bookings',
        'schedule': crontab(minute='*/15'),  # Каждые 15 минут
    },
    'send-booking-reminders': {
        'task': 'booking.tasks.send_booking_reminder',
        'schedule': crontab(minute=0, hour='*'),  # Каждый час
    },
}

# Настройки сериализации
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Europe/Moscow',
    enable_utc=True,
)