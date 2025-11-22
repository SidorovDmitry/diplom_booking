from celery import shared_task
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from urllib.parse import urlparse
import logging
from smtplib import SMTPException
import socket

User = get_user_model()
logger = logging.getLogger(__name__)

_RETRYABLE_EXCEPTIONS = (
    ConnectionError,
    ConnectionRefusedError,
    ConnectionResetError,
    TimeoutError,
    socket.gaierror,
    socket.timeout,
    SMTPException,
)


def _validate_site_domain(site_domain: str) -> tuple[bool, str | None]:
    """Валидирует домен на соответствие ALLOWED_HOSTS."""
    if not site_domain:
        return False, "site_domain не может быть пустым"

    if '//' in site_domain:
        return False, "site_domain не должен содержать протокол"

    try:
        parsed = urlparse(f"http://{site_domain}")
        host = parsed.hostname
        if not host:
            return False, "Не удалось извлечь хост из домена"

        # Разрешаем localhost и 127.0.0.1 в DEBUG режиме
        if settings.DEBUG and host in ['localhost', '127.0.0.1']:
            return True, None

        # Проверяем ALLOWED_HOSTS
        if host not in settings.ALLOWED_HOSTS and '*' not in settings.ALLOWED_HOSTS:
            return False, f"Хост '{host}' не в списке ALLOWED_HOSTS"

        return True, None

    except Exception as e:
        return False, f"Ошибка при разборе домена: {e}"


def _build_activation_link_and_uid(user, site_domain: str) -> tuple[str, str]:
    """Формирует безопасную ссылку и возвращает UID для логирования."""
    uid = urlsafe_base64_encode(str(user.pk).encode())
    token = default_token_generator.make_token(user)
    scheme = 'https' if not settings.DEBUG else 'http'
    activation_link = f"{scheme}://{site_domain}/accounts/activate/{uid}/{token}/"
    return activation_link, uid


def _render_activation_email(user, activation_link: str) -> tuple[str, str]:
    """Генерирует HTML и текстовую версию письма."""
    context = {
        'user': user,
        'activation_link': activation_link,
        'site_name': getattr(settings, 'SITE_NAME', 'Сайт')
    }

    try:
        html_message = render_to_string('registration/activation_email.html', context)
        plain_message = render_to_string('registration/activation_email.txt', context)
        return plain_message, html_message
    except Exception as e:
        logger.error(f"Ошибка при рендеринге шаблона письма: {e}")
        # Fallback сообщение
        fallback_message = f"""
        Приветствуем, {user.username}!

        Для активации вашего аккаунта перейдите по ссылке:
        {activation_link}

        Спасибо за регистрацию!
        """
        return fallback_message, None


def _log_success(user_email: str, masked_link: str):
    """Логирует успешную отправку с маскировкой токена."""
    logger.info(f"Письмо активации успешно отправлено на {user_email}. Ссылка: {masked_link}")


def _log_error(user_email: str, error_message: str, exc_info=False):
    """Логирует ошибки отправки."""
    logger.error(f"Ошибка отправки письма на {user_email}: {error_message}",
                 exc_info=exc_info)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_activation_email_task(self, user_id: int, site_domain: str):
    """
    Асинхронно отправляет письмо с ссылкой для активации аккаунта.

    Args:
        user_id (int): Идентификатор пользователя.
        site_domain (str): Домен сайта (например, 'example.com' или 'localhost:8000').

    Returns:
        bool: True, если письмо отправлено успешно, иначе False.
    """
    # Валидация домена
    is_valid, error_msg = _validate_site_domain(site_domain)
    if not is_valid:
        logger.warning(f"Отправка отклонена: {error_msg} (домен: {site_domain})")
        return False

    # Получение пользователя
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        logger.error(f"Пользователь с ID {user_id} не существует.")
        return False

    if not user.email:
        logger.error(f"У пользователя {user.username} не указан email.")
        return False

    # Проверяем, не активирован ли уже пользователь
    if user.is_active:
        logger.warning(f"Пользователь {user.username} уже активирован. Пропускаем отправку.")
        return True

    # Формирование и отправка письма
    try:
        activation_link, uid = _build_activation_link_and_uid(user, site_domain)
        plain_message, html_message = _render_activation_email(user, activation_link)

        # Отправка email
        send_mail(
            subject=getattr(settings, 'ACTIVATION_EMAIL_SUBJECT', 'Подтвердите ваш email'),
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )

        # Логирование успеха с маскировкой токена
        scheme = 'https' if not settings.DEBUG else 'http'
        masked_link = f"{scheme}://{site_domain}/accounts/activate/{uid}/[токен_скрыт]"
        _log_success(user.email, masked_link)
        return True

    except _RETRYABLE_EXCEPTIONS as exc:
        logger.warning(f"Временная ошибка при отправке на {user.email}: {exc}")
        # Увеличиваем задержку при повторных попытках
        countdown = self.default_retry_delay * (2 ** (self.request.retries))
        raise self.retry(exc=exc, countdown=countdown)

    except Exception as exc:
        _log_error(
            user.email,
            f"{type(exc).__name__}: {exc}",
            exc_info=True
        )
        return False