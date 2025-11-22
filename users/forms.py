from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from users.models import Profile
from django.core.exceptions import ValidationError
import re


def clean_phone_number(phone):
    """Валидация и нормализация номера телефона"""
    if not phone:
        return phone
    # Очищаем от всех нецифровых символов
    cleaned = re.sub(r'\D', '', phone)
    # Проверяем, что номер состоит из 11 цифр и начинается с 7 или 8
    if not re.match(r'^[78]\d{10}$', cleaned):
        raise ValidationError('Введите корректный номер телефона (например, +79991234567).')
    # Заменяем ведущую 8 на 7
    if cleaned.startswith('8'):
        cleaned = '7' + cleaned[1:]
    return f'+{cleaned}'


class UserRegisterForm(UserCreationForm):
    """
    Форма регистрации нового пользователя.

    Собирает и валидирует данные для создания нового аккаунта.
    Автоматически деактивирует пользователя до подтверждения email.
    """

    # Поля формы с настройками визуального отображения
    email = forms.EmailField(
        required=True,
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    first_name = forms.CharField(
        max_length=30,
        required=True,
        label='Имя',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        label='Фамилия',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        label='Телефон',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+79991234567'}),
        help_text='Формат: +79991234567'
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'password1': forms.PasswordInput(attrs={'class': 'form-control'}),
            'password2': forms.PasswordInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'username': 'Имя пользователя',
            'password1': 'Пароль',
            'password2': 'Подтверждение пароля',
        }

    def clean_username(self):
        """Проверка уникальности username"""
        username = self.cleaned_data.get('username')
        if username and User.objects.filter(username=username).exists():
            raise ValidationError("Пользователь с таким именем уже существует.")
        return username

    def clean_email(self):
        """Проверка уникальности email"""
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            raise ValidationError("Пользователь с таким email уже существует.")
        return email

    def clean_phone(self):
        """ Валидирует и нормализует номер телефона. """
        phone = self.cleaned_data.get('phone')
        return clean_phone_number(phone)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.is_active = False

        if commit:
            user.save()
            # Профиль будет создан через сигнал
        return user


class UserUpdateForm(forms.ModelForm):
    """Форма для обновления данных пользователя"""

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Email адрес',
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            users_with_email = User.objects.filter(email=email).exclude(id=self.instance.id)
            if users_with_email.exists():
                raise ValidationError("Этот email уже используется другим пользователем")
        return email


class ProfileUpdateForm(forms.ModelForm):
    """Форма для обновления профиля пользователя"""

    class Meta:
        model = Profile
        fields = ['phone', 'birth_date', 'preferences']
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+79991234567'
            }),
            'birth_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'preferences': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ваши предпочтения в еде, аллергии и т.д.'
            }),
        }
        labels = {
            'phone': 'Телефон',
            'birth_date': 'Дата рождения',
            'preferences': 'Предпочтения',
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        return clean_phone_number(phone)