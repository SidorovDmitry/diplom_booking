from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .models import Booking, Table
from .forms import BookingForm
import logging
from django.conf import settings


logger = logging.getLogger(__name__)


def index(request):
    """Главная страница"""
    return render(request, 'index.html')


def about(request):
    """Страница о ресторане"""
    return render(request, 'about.html')


def about_view(request):
    """ Отображает страницу "О ресторане" с интерактивной картой.
        Добавляет в контекст шаблона ключ API Яндекс.Карт для отображения карты. """
    context = {
        'YANDEX_MAPS_API_KEY': settings.YANDEX_MAPS_API_KEY,
    }
    return render(request, 'about.html', context)


@login_required
def booking_view(request):
    """
    Создание нового бронирования
    """
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    booking = form.save(commit=False)
                    booking.user = request.user
                    booking.save()

                messages.success(request, 'Бронирование успешно создано! Ожидайте подтверждения.')
                logger.info(f"Создано бронирование #{booking.id} для пользователя {request.user.username}")
                return redirect('profile')

            except Exception as e:
                messages.error(request, f'Произошла ошибка при создании бронирования: {str(e)}')
                logger.error(f"Ошибка при создании бронирования: {e}")
        # else: Ошибки формы будут отображены на странице
    else:
        form = BookingForm()

    # Подготовка данных для отображения доступных столиков
    available_tables = Table.objects.filter(is_available=True).select_related()

    # Группировка столиков по расположению для удобного отображения в шаблоне
    tables_by_location = {}
    for table in available_tables:
        location = table.get_location_display()
        if location not in tables_by_location:
            tables_by_location[location] = []
        tables_by_location[location].append(table)

    return render(request, 'booking.html', {
        'form': form,
        'tables_by_location': tables_by_location,
        'available_tables': available_tables
    })


@login_required
def edit_booking(request, booking_id):
    """
    Редактирование существующего бронирования
    """
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    # Проверка возможности редактирования согласно бизнес-правилам
    if not booking.can_be_edited():
        messages.error(request, 'Это бронирование нельзя редактировать')
        return redirect('profile')

    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            try:
                with transaction.atomic():
                    updated_booking = form.save()

                messages.success(request, 'Бронирование успешно обновлено!')
                logger.info(f"Бронирование #{booking.id} обновлено пользователем {request.user.username}")
                return redirect('profile')

            except Exception as e:
                messages.error(request, 'Произошла ошибка при обновлении бронирования. Попробуйте еще раз.')
                logger.error(f"Ошибка при обновлении бронирования #{booking.id}: {e}")
    else:
        form = BookingForm(instance=booking)

    return render(request, 'edit_booking.html', {
        'form': form,
        'booking': booking
    })


@login_required
def profile(request):
    """
    Личный кабинет пользователя с историей бронирований
    """
    user_bookings = Booking.objects.filter(user=request.user).select_related('table').order_by('-date', '-time')

    # Разделяем бронирования по статусам
    active_bookings = user_bookings.filter(status__in=['pending', 'confirmed'])
    past_bookings = user_bookings.filter(status__in=['cancelled', 'completed'])

    return render(request, 'profile.html', {
        'active_bookings': active_bookings,
        'past_bookings': past_bookings
    })


@login_required
def cancel_booking(request, booking_id):
    """
    Отмена бронирования пользователем
    """
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if booking.status in ['pending', 'confirmed']:
        try:
            booking.status = 'cancelled'
            booking.save()
            messages.success(request, 'Бронирование успешно отменено')
            logger.info(f"Бронирование #{booking_id} отменено пользователем {request.user.username}")
        except Exception as e:
            messages.error(request, 'Произошла ошибка при отмене бронирования')
            logger.error(f"Ошибка при отмене бронирования #{booking_id}: {e}")
    else:
        messages.warning(request, 'Невозможно отменить это бронирование')

    return redirect('profile')


@login_required
def booking_detail(request, booking_id):
    """
    Детальная информация о бронировании
    """
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'booking_detail.html', {'booking': booking})