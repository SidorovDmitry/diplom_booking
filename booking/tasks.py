from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Booking
import logging

logger = logging.getLogger(__name__)


@shared_task
def auto_cancel_expired_bookings():
    """
    Автоматическая отмена просроченных бронирований
    Запускается периодически через Celery Beat
    """
    try:
        cancelled_count = Booking.objects.auto_cancel_expired()

        if cancelled_count > 0:
            logger.info(f"Автоматически отменено {cancelled_count} просроченных бронирований")

            # Можно отправить уведомление администратору
            send_mail(
                subject='Автоматическая отмена бронирований',
                message=f'Было автоматически отменено {cancelled_count} просроченных бронирований.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.ADMIN_EMAIL] if hasattr(settings, 'ADMIN_EMAIL') else [
                    settings.DEFAULT_FROM_EMAIL],
                fail_silently=True,
            )

        return cancelled_count

    except Exception as e:
        logger.error(f"Ошибка при автоматической отмене бронирований: {e}")
        return 0


@shared_task
def send_booking_reminder():
    """
    Отправка напоминаний о предстоящих бронированиях
    """
    try:
        from datetime import datetime, timedelta
        from django.utils import timezone

        # Бронирования, которые начнутся через 2 часа
        reminder_time = timezone.now() + timedelta(hours=2)
        upcoming_bookings = Booking.objects.filter(
            status__in=['pending', 'confirmed'],
            date=reminder_time.date(),
            time__hour=reminder_time.hour
        )

        for booking in upcoming_bookings:
            send_mail(
                subject='Напоминание о бронировании',
                message=f'''
Напоминаем о вашем бронировании в ресторане "Рататуй".

Детали бронирования:
- Дата: {booking.date}
- Время: {booking.time}
- Столик: {booking.table}
- Количество гостей: {booking.guests}

Ждем вас!
                ''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[booking.user.email],
                fail_silently=True,
            )

        logger.info(f"Отправлено напоминаний: {upcoming_bookings.count()}")

    except Exception as e:
        logger.error(f"Ошибка при отправке напоминаний: {e}")