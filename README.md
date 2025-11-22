# 🍽️ Restaurant Booking System

**Система бронирования столиков для ресторана**, построенная на современных технологиях: **Django** в качестве бэкенда и **Bootstrap** для адаптивного и красивого пользовательского интерфейса.

---
## 📑 Оглавление

- [🌟 Описание](#-описание)
- [✅ Функциональность](#-функциональность)
- [🛠️ Технологии](#️-технологии)
- [🚀 Установка и запуск](#-установка-и-запуск)
- [📝 Описание файлов](#-описание-файлов)
- [🏗️ Архитектура](#️-архитектура)
- [🐛 Устранение неисправностей](#-утсранение-неисправностей)
- [📞 Поддержка](#-поддержка)
- [📚 Документация](#-документация)
- [📄 Лицензия](#-лицензия)
## 🌟 Описание

Restaurant Booking System — это удобный и интуитивно понятный веб-сервис, позволяющий посетителям бронировать столики в ресторане онлайн. Проект разработан с акцентом на простоту использования, масштабируемость и удобство администрирования.

---

## ✅ Функциональность

- **Главная страница** — приветствие, фото ресторана, призыв к бронированию
- **О ресторане** — история,  часы работы, контактная информация
- **Бронирование столиков** — выбор даты, времени, количества гостей и столика
- **Личный кабинет** — просмотр и отмена своих бронирований
- **Админ-панель Django** — управление столиками, бронированиями, пользователями и контентом
- **Уведомления** — подтверждение брони по электронной почте (опционально)
- **Мобильная адаптация** — работает отлично на телефонах и планшетах

---
<a id="️-технологии"></a>
## 🛠️ Технологии
<details>
<summary><b>🔧 Технологический стек</b></summary>

| Категория | Технологии |
|-----------|-------------|
| **Backend** | Python 3.11, Django 4.2.7, Celery, Redis |
| **Frontend** | HTML5, CSS3, Bootstrap 5, JavaScript |
| **Database** | PostgreSQL 17.1, Redis 8 |
| **Infrastructure** | Docker, Docker Compose, Nginx, Gunicorn |
| **Security** | HTTPS/SSL, CSRF Protection, Secure Cookies |

</details>

---

## 🚀 Установка и запуск

### Предварительные требования

- [Docker](https://www.docker.com/get-started) 
- [Docker Compose](https://docs.docker.com/compose/install/)



1. Клонируйте репозиторий:
```bash
   git clone git@github.com:SidorovDmitry/diplom_booking.git
   cd diplom_booking
```

2. Запустите контейнеры:
```bash
  docker-compose up -d
```

3. Примените миграции:
```bash
  docker-compose exec web python manage.py migrate 
```

4. Создайте администратора:
```bash
     docker-compose exec web python manage.py createsuperuser
```

5. Сбор статики:
```bash
  docker-compose exec web python manage.py collectstatic --noinput
```

---

## 📝 Описание файлов
<details>
<summary><b>🔧 Файловая структура проекта</b></summary>

```
diplom_booking/                    # Корневая директория проекта
├── .venv/                         # Виртуальное окружение Python
├── booking/                       # Основное приложение бронирования
│   ├── migrations/               # Миграции базы данных
│   │   └── __init__.py           # Инициализация миграций
│   ├── __init__.py               # Инициализация Python-пакета
│   ├── admin.py                  # Настройки административной панели Django
│   ├── apps.py                   # Конфигурация приложения
│   ├── forms.py                  # Формы для обработки данных
│   ├── models.py                 # Модели данных (Booking, Room, etc.)
│   ├── tasks.py                  # Фоновые задачи и Celery tasks
│   ├── tests.py                  # Тесты приложения
│   ├── urls.py                   # Маршруты приложения
│   └── views.py                  # Представления (логика обработки запросов)
├── config/                       # Конфигурация проекта Django
│   ├── __init__.py               # Инициализация пакета конфигурации
│   ├── settings.py               # Основные настройки проекта
│   ├── urls.py                   # Главные маршруты проекта
│   └── wsgi.py                   # WSGI конфигурация для развертывания
├── media/                        # Медиафайлы (загружаемые пользователями)
├── static/                       # Статические файлы (CSS, JS, изображения)
├── staticfiles/                  # Собранные статические файлы (для production)
├── templates/                    # HTML шаблоны
│   ├── registration/             # Шаблоны аутентификации
│   ├── about.html                # Страница "О проекте"
│   ├── base.html                 # Базовый шаблон
│   ├── booking.html              # Страница бронирования
│   ├── booking_detail.html       # Детали бронирования
│   ├── edit_booking.html         # Редактирование бронирования
│   ├── index.html                # Главная страница
│   ├── profile.html              # Профиль пользователя
│   └── profile_edit.html         # Редактирование профиля
├── users/                        # Приложение пользователей
│   ├── migrations/               # Миграции базы данных для пользователей
│   │   └── __init__.py           # Инициализация миграций
│   ├── __init__.py               # Инициализация пакета
│   ├── admin.py                  # Настройки административной панели
│   ├── apps.py                   # Конфигурация приложения
│   ├── forms.py                  # Формы пользователей
│   ├── models.py                 # Модель пользователя
│   ├── signals.py                # Сигналы Django (обработчики событий)
│   ├── tasks.py                  # Фоновые задачи для пользователей
│   ├── tests.py                  # Тесты пользователей
│   ├── urls.py                   # Маршруты пользователей
│   ├── validators.py             # Валидаторы для форм и моделей
│   └── views.py                  # Представления пользователей
├── .dockerignore                 # Исключения для Docker
├── .env                          # Переменные окружения
├── .env.sample                   # Пример файла .env
├── .gitignore                    # Исключения для Git
├── docker-compose.yml            # Конфигурация Docker Compose
├── Dockerfile                    # Инструкции для сборки Docker-образа
├── manage.py                     # Утилита управления Django
├── nginx.conf                    # Конфигурация Nginx
├── project.tar.gz                # Архивированная версия проекта
├── README.md                     # Документация проекта
└── requirements.txt              # Зависимости Python
```

</details>



### Доступ к приложению
- **Главная страница**: https://89.169.184.56/
- **Личный кабинет**: https://89.169.184.56/profile/
- **Админ-панель**: https://89.169.184.56/admin/

Примечание: Используется самоподписанный SSL сертификат

---
## 🏗️ Архитектура
```commandline
Пользователь → HTTPS (443) → Nginx → HTTP (8000) → Django
                             ↓
                      Статические файлы
                             ↓
                    Фоновые задачи → Celery → Redis → PostgreSQL
```


### Сервисы

- **Nginx**: Обеспечивает HTTPS и проксирование запросов
- **Django**: Основной фреймворк для приложения
- **PostgreSQL**: Система управления базами данных
- **Celery**: Очередь задач для фоновых процессов
- **Redis**: База данных ключей и значений
- **Docker**: Обеспечивает контейнеризацию и развертывание
- **Docker Compose**: Управляет многоконтейнерными приложениями
- **Git**: Управление версиями кода
- **GitHub**: Хранилище кода
- **GitHub Actions**: Автоматическое тестирование и деплой

---

## 🐛 Устранение неисправностей

### Проверка статуса сервисов
```bash
  docker-compose ps
```

### Просмотр логов
```bash
  docker-compose logs web
  docker-compose logs celery-worker
  docker-compose logs celery-beat
```

### Пересбор и перезапуск контейнеров
```bash
  docker-compose down
  docker-compose up -d --build
```

### Очистка кэша Docker
```bash
  docker system prune -a
```

### Проблемы с статикой
```bash
  docker-compose exec web python manage.py collectstatic --noinput
  sudo chmod -R 755 staticfiles/
  ```

### Проблемы с миграциями
```bash
  docker-compose exec web python manage.py migrate
  docker-compose exec web python manage.py makemigrations
```

---
## 📞 Поддержка
Нашли баг или есть предложение по улучшению? Мы будем рады вашей помощи!

### Как сообщить об ошибке:

1. **Проверьте** нет ли уже [открытых issue](https://github.com/SidorovDmitry/diplom_booking/issues) с похожей проблемой
2. **Создайте новое issue** с четким описанием:
   - Шаги для воспроизведения
   - Ожидаемое поведение
   - Фактическое поведение
   - Скриншоты (если применимо)
   - Версия системы и окружение

### Ссылки:

- 📋 [Открыть новый issue](https://github.com/SidorovDmitry/diplom_booking/issues/new)
- 🔍 [Просмотреть существующие issues](https://github.com/SidorovDmitry/diplom_booking/issues)

## 💡 Предложения по улучшению

Есть идея для нового функционала? Создайте issue с пометкой "enhancement" и опишите:
- Какую проблему решает ваше предложение
- Предлагаемое решение
- Альтернативные варианты (если есть)

---

**Мы ценим ваш вклад в развитие проекта!** ❤️

---

### 📚 Документация
- [Django](https://docs.djangoproject.com/en/4.2/)
- [Bootstrap](https://getbootstrap.com/docs/5.2/getting-started/introduction/)




---
### 📄 Лицензия
Этот проект лицензирован под лицензией MIT. См. файл [LICENSE](LICENSE) для получения дополнительной информации.

<p align="center">
  <img src="https://readme-typing-svg.herokuapp.com?font=Roboto+Mono&weight=600&size=26&duration=3000&pause=1000&color=36BCF7&background=FFFFFF00&center=true&width=600&lines=Dmitriy+Sidorov;Python+Developer+%7C+Django;Django+REST+%7C+Docker+%7C+Git;Welcome+to+my+profile!+%F0%9F%91%8B">
</p>