from urllib.parse import urlparse
from django.conf import settings
import logging
from django.core.validators import RegexValidator


logger = logging.getLogger(__name__)


def validate_site_domain(site_domain: str) -> tuple[bool, str | None]:
    """ Проверяет, что домен разрешён для использования.
    Используется для защиты от поддельных хостов в email-ссылках. """
    if not site_domain:
        return False, "site_domain не может быть пустым"

    if '//' in site_domain:
        return False, "site_domain содержит протокол — подозрительно"

    try:
        parsed = urlparse(f"http://{site_domain}")
        host = parsed.hostname

        if not host:
            return False, "Не удалось извлечь хост из домена"

        # Разрешаем localhost и 127.0.0.1 в режиме отладки
        if settings.DEBUG and host in ['localhost', '127.0.0.1']:
            return True, None

        # Проверяем основной список разрешённых хостов
        allowed_hosts = settings.ALLOWED_HOSTS
        if '*' in allowed_hosts:
            return True, None

        if host in allowed_hosts:
            return True, None

        return False, f"Хост не в списке ALLOWED_HOSTS: {host}"

    except Exception as e:
        return False, f"Ошибка при валидации домена: {e}"


def validate_phone_number(value):
    """ Валидатор для проверки формата телефонного номера."""
    if not value:  # Разрешаем пустые значения
        return

    # Регулярное выражение для валидации телефона
    phone_regex = r'^\+?1?\d{9,15}$'
    validator = RegexValidator(
        regex=phone_regex,
        message="Номер должен быть в формате: '+79991234567'. Допускается от 9 до 15 цифр."
    )
    validator(value)