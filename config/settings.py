from pathlib import Path
from environs import Env


# Определение корневой директории проекта
BASE_DIR = Path(__file__).resolve().parent.parent

# Инициализация объекта Env и загрузка переменных из .env файла
env = Env()
env.read_env(BASE_DIR / '.env')


# -------------------------
# Основные настройки Django
# -------------------------

# Секретный ключ для криптографических операций Django
# Должен быть уникальным и секретным в продакшн-среде
SECRET_KEY = env('SECRET_KEY')

# Режим отладки
# Включает подробные сообщения об ошибках. Должен быть False в продакшене
DEBUG = env.bool('DEBUG')

# Список хостов/доменов, которые может обслуживать данный Django-сайт
# Формат: ALLOWED_HOSTS=host1,host2,host3
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS')

# -------------------------
# Безопасность и CSRF
# -------------------------

# CSRF настройки
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'http://0.0.0.0:8000',
    'http://89.169.184.56:8000',
    'https://localhost:8000',
    'https://127.0.0.1:8000',
    'https://89.169.184.56:8000',
]

# CORS настройки (если нужно)
CORS_ALLOWED_ORIGINS = [
    'http://localhost:8000',
    'http://127.0.0.1:8000',
]
# -------------------------
# Приложения и функциональность
# -------------------------

# Список установленных приложений
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'booking',  # Приложение для бронирования столиков
    'users',    # Приложение для управления пользователями
    'crispy_forms',        # Упрощение рендеринга форм
    'crispy_bootstrap5',   # Тема Bootstrap 5 для crispy-forms
    'django_extensions',   # Дополнительные команды Django
    'django_celery_beat',  # Для планировщика задач

]

# Настройка пакета шаблонов для crispy-forms
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# Промежуточное ПО (middleware) — обработчики запросов/ответов
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Корневой URL-конфигурационный файл проекта
ROOT_URLCONF = 'config.urls'

# Настройки шаблонов Django
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'config.context_processors.maps_api_key'
            ],
        },
    },
]

# WSGI-приложение для запуска сервера
WSGI_APPLICATION = 'config.wsgi.application'


# -------------------------
# База данных
# -------------------------

# Конфигурация подключения к PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env('POSTGRES_DB_NAME'),
        'USER': env('POSTGRES_DB_USER'),
        'PASSWORD': env('POSTGRES_DB_PASSWORD'),
        'HOST': env('POSTGRES_DB_HOST'),
        'PORT': env.int('POSTGRES_DB_PORT'),
    }
}


# -------------------------
# Валидация паролей
# -------------------------

# Набор валидаторов, проверяющих сложность пароля пользователя
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# -------------------------
# Локализация и время
# -------------------------

# Код языка по умолчанию (русский)
LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_TZ = True


# -------------------------
# Статические и медиафайлы
# -------------------------

# URL, по которому будут доступны статические файлы
STATIC_URL = '/static/'

# Дополнительные директории со статическими файлами (для разработки)
STATICFILES_DIRS = [BASE_DIR / 'static']  # Папка static в корне проекта

# Директория, в которую собираются статические файлы (для продакшена)
STATIC_ROOT = BASE_DIR / 'staticfiles'


# URL для доступа к загруженным пользователями медиафайлам
MEDIA_URL = '/media/'

# Физическая директория для хранения медиафайлов
MEDIA_ROOT = BASE_DIR / 'media'


# -------------------------
# Прочие настройки Django
# -------------------------

# Автоматическое поле по умолчанию для моделей
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# URL-адреса перенаправления после аутентификации
LOGIN_REDIRECT_URL = '/profile/'  # После успешного входа
LOGOUT_REDIRECT_URL = '/'        # После выхода из системы
LOGIN_URL = '/accounts/login/'   # Страница входа (если доступ запрещён)


# Бэкенд для отправки email (например, django.core.mail.backends.smtp.EmailBackend)
EMAIL_BACKEND = env('EMAIL_BACKEND')
# Хост SMTP-сервера
EMAIL_HOST = env('EMAIL_HOST')
# Порт SMTP-сервера
EMAIL_PORT = env('EMAIL_PORT')
# Использовать TLS-шифрование
EMAIL_USE_TLS = env.bool('EMAIL_USE_TLS')
# Использовать SSL-шифрование
EMAIL_USE_SSL = env.bool('EMAIL_USE_SSL')

# Имя пользователя для аутентификации на SMTP
EMAIL_HOST_USER = env('EMAIL_HOST_USER', default=None)
if not EMAIL_HOST_USER:
    raise ValueError("EMAIL_HOST_USER must be set")

# Пароль для аутентификации на SMTP
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD', default=None)
if not EMAIL_HOST_PASSWORD:
    raise ValueError("EMAIL_HOST_PASSWORD must be set")

# Адрес отправителя по умолчанию
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER


# -------------------------
# Внешние сервисы
# -------------------------

# Ключ API для Яндекс.Карт (используется в шаблонах)
YANDEX_MAPS_API_KEY = env('YANDEX_MAPS_API_KEY')

# Базовый URL сайта (например, https://example.com)
# Используется для генерации абсолютных ссылок в письмах
BASE_URL = env('BASE_URL')


# -------------------------
# Настройки Celery (асинхронные задачи)
# -------------------------

# URL брокера сообщений (обычно Redis или RabbitMQ)
CELERY_BROKER_URL = env('CELERY_BROKER_URL')

# URL хранилища результатов задач
CELERY_RESULT_BACKEND = env('CELERY_RESULT_BACKEND')

# Флаг отслеживания выполнения задач
CELERY_TASK_TRACK_STARTED = True

# Максимальное время на выполнение задачи
CELERY_TASK_TIME_LIMIT = 30 * 60

# Поддерживаемые форматы сериализации
CELERY_ACCEPT_CONTENT = ['json']

# Сериализатор для задач
CELERY_TASK_SERIALIZER = 'json'

# Сериализатор для результатов задач
CELERY_RESULT_SERIALIZER = 'json'

# Часовой пояс для Celery
CELERY_TIMEZONE = 'Europe/Moscow'

# Пул воркеров (только для Windows, где fork не поддерживается)
# В Unix-системах следует использовать значение по умолчанию (prefork)
CELERY_WORKER_POOL = 'solo'


# Кеширование
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379',
    }
}

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True