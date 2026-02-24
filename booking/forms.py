from django import forms
from .models import Booking, Table
from django.core.exceptions import ValidationError
from datetime import date, time, datetime, timedelta


class BookingForm(forms.ModelForm):
    """ Форма для бронирования столика в ресторане. """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Фильтруем только доступные столики
        self.fields['table'].queryset = Table.objects.filter(is_available=True)
        # Устанавливаем минимальную дату - сегодня
        self.fields['date'].widget.attrs.update({'min': date.today().isoformat()})

        # Добавляем CSS классы для стилизации
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            if field_name in ['date', 'time']:
                field.widget.attrs['class'] += ' form-control'

    class Meta:
        """ Мета-класс формы.
            Определяет модель, поля, виджеты и метки для отображения в интерфейсе.
        """
        model = Booking
        fields = ['table', 'date', 'time', 'duration', 'guests', 'special_requests']
        widgets = {
            'date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'format': 'd.m.Y'
            }),
            'time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control'
            }),
            'duration': forms.NumberInput(attrs={
                'min': 1,
                'max': 6,
                'class': 'form-control',
                'id': 'duration-input'
            }),
            'guests': forms.NumberInput(attrs={
                'min': 1,
                'max': 10,
                'class': 'form-control'
            }),
            'special_requests': forms.Textarea(
                attrs={
                    'rows': 4,
                    'class': 'form-control',
                    'placeholder': 'Особые пожелания, аллергии и т.д.'
                }),
            'table': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'table': 'Выберите столик',
            'date': 'Дата бронирования',
            'time': 'Время бронирования',
            'duration': 'Продолжительность (часы)',
            'guests': 'Количество гостей',
            'special_requests': 'Особые пожелания',
        }

    def clean_duration(self):
        """Валидация продолжительности бронирования"""
        duration = self.cleaned_data.get('duration')

        if duration is None:
            raise ValidationError("Пожалуйста, укажите продолжительность бронирования")

        if duration < 1:
            raise ValidationError("Продолжительность не может быть меньше 1 часа")

        if duration > 6:
            raise ValidationError("Максимальная продолжительность бронирования - 6 часов")

        return duration

    def clean_date(self):
        date_val = self.cleaned_data.get('date')
        if date_val and date_val < date.today():
            raise ValidationError("Нельзя забронировать столик на прошедшую дату")
        return date_val

    def clean_time(self):
        time_val = self.cleaned_data.get('time')
        if time_val and (time_val < time(12, 0) or time_val > time(22, 0)):
            raise ValidationError("Ресторан работает с 12:00 до 23:00")
        return time_val

    def clean_guests(self):
        guests = self.cleaned_data.get('guests')
        table = self.cleaned_data.get('table')

        if guests and table:
            if guests > table.capacity:
                raise ValidationError(f"Выбранный столик вмещает максимум {table.capacity} гостей")
        return guests

    def clean(self):
        cleaned_data = super().clean()
        booking_date = cleaned_data.get('date')
        booking_time = cleaned_data.get('time')
        table = cleaned_data.get('table')
        duration = cleaned_data.get('duration', 2)

        # Проверяем, что все необходимые поля есть перед дальнейшей валидацией
        if not all([booking_date, booking_time, table, duration]):
            return cleaned_data

        # Основная проверка: бронирование не должно заканчиваться после закрытия ресторана
        booking_datetime = datetime.combine(booking_date, booking_time)
        end_datetime = booking_datetime + timedelta(hours=duration)
        closing_time = datetime.combine(booking_date, time(23, 0))  # Ресторан закрывается в 23:00

        if end_datetime > closing_time:
            # Рассчитываем максимально возможную продолжительность
            max_possible_duration = (closing_time - booking_datetime).total_seconds() / 3600
            max_hours = int(max_possible_duration)
            max_minutes = int((max_possible_duration - max_hours) * 60)

            if max_hours <= 0:
                raise ValidationError(
                    "Слишком позднее время для бронирования. Ресторан закрывается в 23:00"
                )
            else:
                # Правильное склонение часов и минут
                hours_text = "час" if max_hours == 1 else "часа" if 2 <= max_hours <= 4 else "часов"
                minutes_text = "минута" if max_minutes == 1 else "минуты" if 2 <= max_minutes <= 4 else "минут"

                minutes_info = f" {max_minutes} {minutes_text}" if max_minutes > 0 else ""

                raise ValidationError(
                    f"Бронирование завершается в {end_datetime.time().strftime('%H:%M')}, "
                    f"но ресторан закрывается в 23:00. "
                    f"Максимальная продолжительность для выбранного времени: {max_hours} {hours_text}{minutes_info}."
                )

        # Проверка доступности столика
        conflicting_bookings = Booking.objects.filter(
            table=table,
            date=booking_date,
            status__in=['pending', 'confirmed']
        ).exclude(id=self.instance.id if self.instance else None)

        for existing_booking in conflicting_bookings:
            existing_start = datetime.combine(existing_booking.date, existing_booking.time)
            existing_end = existing_start + timedelta(hours=existing_booking.duration)

            # Проверка пересечения временных интервалов
            if (booking_datetime < existing_end and end_datetime > existing_start):
                raise ValidationError(
                    f"Этот столик уже забронирован с {existing_booking.time.strftime('%H:%M')} "
                    f"на {existing_booking.duration} часов"
                )

        return cleaned_data