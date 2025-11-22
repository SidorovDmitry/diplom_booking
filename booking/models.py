from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import datetime, timedelta


class BookingManager(models.Manager):
    def active_bookings(self):
        """Активные бронирования (ожидание и подтвержденные)"""
        return self.filter(status__in=['pending', 'confirmed'])

    def expired_bookings(self):
        """Просроченные бронирования для автоматической отмены"""
        now = timezone.now()
        expired = []

        for booking in self.active_bookings():
            booking_datetime = datetime.combine(booking.date, booking.time)
            # Считаем бронирование просроченным, если время начала прошло
            if booking_datetime < now:
                expired.append(booking)

        return expired

    def auto_cancel_expired(self):
        """Автоматическая отмена просроченных бронирований"""
        expired_bookings = self.expired_bookings()
        cancelled_count = 0

        for booking in expired_bookings:
            booking.status = 'cancelled'
            booking.save()
            cancelled_count += 1

        return cancelled_count


class Table(models.Model):
    """ Модель, представляющая столик в ресторане. """

    TABLE_TYPES = [
        ('standard', 'Стандарт'),
        ('vip', 'VIP'),
        ('outdoor', 'Эконом'),
    ]
    """Список допустимых типов столиков."""

    number = models.IntegerField(unique=True, verbose_name='Номер столика')
    """Уникальный номер столика."""

    capacity = models.IntegerField(verbose_name='Вместимость')
    """Максимальное количество гостей, которое может вместить столик."""

    table_type = models.CharField(
        max_length=20,
        choices=TABLE_TYPES,
        verbose_name='Тип столика'
    )
    """Тип столика: стандарт, VIP или эконом."""

    is_available = models.BooleanField(default=True, verbose_name='Доступен')
    description = models.TextField(blank=True, verbose_name='Описание')
    location = models.CharField(
        max_length=50,
        choices=[
            ('hall1', 'Зал'),
            ('hall2', 'Веранда'),
            ('terrace', 'Балкон'),
            ('vip_area', 'VIP-зона'),
        ],
        verbose_name='Расположение'
    )

    class Meta:
        verbose_name = 'Столик'
        verbose_name_plural = 'Столики'

    def __str__(self):
        return f"Столик {self.number}, Расположение: {self.get_location_display()}, ({self.capacity} персон)"


class Booking(models.Model):
    """ Модель, представляющая бронирование столика."""

    STATUS_CHOICES = [
        ('pending', 'Ожидание'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    table = models.ForeignKey(Table, on_delete=models.CASCADE, verbose_name='Столик')
    date = models.DateField(verbose_name='Дата бронирования')
    time = models.TimeField(verbose_name='Время бронирования')
    duration = models.IntegerField(
        default=2,
        validators=[MinValueValidator(1), MaxValueValidator(6)],
        verbose_name='Продолжительность (часы)'
    )
    guests = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        verbose_name='Количество гостей'
    )
    special_requests = models.TextField(blank=True, verbose_name='Особые пожелания')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = BookingManager()

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-date', '-time']

    def __str__(self):
        return f"Бронирование #{self.id} - {self.user.username} - {self.date}"

    def is_expired(self):
        """Проверяет, истекло ли время бронирования. """

        booking_datetime = datetime.combine(self.date, self.time)
        return booking_datetime < timezone.now().replace(tzinfo=None)

    def can_be_edited(self):
        """ Проверяет, можно ли редактировать бронирование"""

        # Нельзя редактировать отмененные, завершенные или просроченные бронирования
        if self.status in ['cancelled', 'completed'] or self.is_expired():
            return False

        # Проверяем, что бронирование не начинается в ближайшие 2 часа
        booking_datetime = datetime.combine(self.date, self.time)
        time_until_booking = booking_datetime - timezone.now().replace(tzinfo=None)

        # Можно редактировать если до бронирования больше 2 часов
        return time_until_booking.total_seconds() > 7200  # 2 часа в секундах

    def can_be_cancelled(self):
        """ Проверяет, можно ли отменить бронирование """

        if self.status in ['cancelled', 'completed'] or self.is_expired():
            return False

        booking_datetime = datetime.combine(self.date, self.time)
        time_until_booking = booking_datetime - timezone.now().replace(tzinfo=None)

        # Можно отменить если до бронирования больше 1 часа
        return time_until_booking.total_seconds() > 3600  # 1 час в секундах

    def get_booking_datetime(self):
        """Возвращает datetime объекта бронирования"""

        return datetime.combine(self.date, self.time)

    def get_end_datetime(self):
        """Возвращает datetime окончания бронирования"""

        return self.get_booking_datetime() + timedelta(hours=self.duration)

    def time_until_booking(self):
        """Возвращает время до начала бронирования"""

        if self.is_expired():
            return "Время истекло"

        booking_datetime = self.get_booking_datetime()
        now = timezone.now().replace(tzinfo=None)
        delta = booking_datetime - now

        if delta.days > 0:
            return f"Через {delta.days} дней"
        elif delta.seconds > 3600:
            hours = delta.seconds // 3600
            return f"Через {hours} часов"
        elif delta.seconds > 60:
            minutes = delta.seconds // 60
            return f"Через {minutes} минут"
        else:
            return "Скоро"