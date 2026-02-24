from django.db import models
from django.contrib.auth.models import User
from .validators import validate_phone_number


class Profile(models.Model):
    """ Модель дополнительного профиля пользователя.

    Хранит персональные данные, которые не входят в стандартную модель User Django.
    Связана с моделью User через OneToOneField, что обеспечивает уникальность профиля
    для каждого пользователя. """

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='Пользователь'
    )
    phone = models.CharField(
        validators=[validate_phone_number],
        max_length=17,
        blank=True,
        verbose_name='Телефон'
    )
    birth_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата рождения'
    )
    preferences = models.TextField(
        blank=True,
        verbose_name='Предпочтения'
    )

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'

    def __str__(self):
        return f'Профиль {self.user.username}'