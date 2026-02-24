from django.urls import path
from . import views


urlpatterns = [
    # Главная страница сайта
    path('', views.index, name='index'),

    # Страница "О ресторане"
    path('about/', views.about, name='about'),

    # Страница бронирования столика
    path('booking/', views.booking_view, name='booking'),

    # Личный профиль пользователя со списком бронирований
    path('profile/', views.profile, name='profile'),

    # Детали конкретного бронирования
    path('booking/<int:booking_id>/', views.booking_detail, name='booking_detail'),

    # Редактирование бронирования
    path('booking/<int:booking_id>/edit/', views.edit_booking, name='edit_booking'),

    # Отмена бронирования
    path('booking/<int:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
]