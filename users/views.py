from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm
from .tasks import send_activation_email_task
import logging
from django.contrib.auth.views import PasswordChangeView, PasswordChangeDoneView
from django.urls import reverse_lazy

logger = logging.getLogger(__name__)

def register(request):
    """ Обработка регистрации нового пользователя."""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()  # Пользователь сохранён, is_active=False

            try:
                # Отправляем письмо асинхронно через Celery
                send_activation_email_task.delay(
                    user_id=user.id,
                    site_domain=request.get_host()
                )
                messages.success(request,
                    'Регистрация прошла успешно! Пожалуйста, проверьте вашу почту для подтверждения аккаунта.')
            except Exception as e:
                # Если Celery недоступен, логируем ошибку и информируем пользователя
                messages.error(request,
                    'Регистрация прошла успешно, но возникла проблема с отправкой письма. Пожалуйста, свяжитесь с поддержкой.')
                # Логируем ошибку
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Ошибка при отправке письма активации: {e}")

            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})


def activate_account(request, uidb64, token):
    """
    Активация аккаунта по одноразовой ссылке.
    """
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is None or not default_token_generator.check_token(user, token):
        messages.error(request, 'Ссылка активации недействительна или устарела.')
        return redirect('register')

    if user.is_active:
        messages.info(request, 'Ваш аккаунт уже активирован.')
    else:
        user.is_active = True
        user.save()
        messages.success(request, 'Ваш аккаунт успешно активирован! Теперь вы можете войти.')

    return redirect('login')


@login_required
def profile_edit(request):
    """
    Редактирование профиля пользователя
    """
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            instance=request.user.profile
        )

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Ваш профиль успешно обновлен!')
            logger.info(f"Профиль пользователя {request.user.username} обновлен")
            return redirect('profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }

    return render(request, 'profile_edit.html', context)


class CustomPasswordChangeView(PasswordChangeView):
    """
    Кастомное представление для смены пароля.

    Наследуется от стандартного PasswordChangeView.
    Использует собственный шаблон и URL-адрес для перехода после успешной смены.
    """
    template_name = 'registration/password_change.html'
    success_url = reverse_lazy('password_change_done')


class CustomPasswordChangeDoneView(PasswordChangeDoneView):
    """
    Кастомное представление, отображаемое после успешной смены пароля.

    Наследуется от стандартного PasswordChangeDoneView.
    Использует собственный шаблон.
    """
    template_name = 'registration/password_change_done.html'