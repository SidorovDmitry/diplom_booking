from django.conf import settings

def maps_api_key(request):
    """
    Процессор контекста для передачи API-ключа Яндекс.Карт в шаблоны.

    Добавляет переменную 'YANDEX_MAPS_API_KEY' в контекст шаблона,
    которую можно использовать для инициализации карт на веб-страницах."""
    return {
        'YANDEX_MAPS_API_KEY': getattr(settings, 'YANDEX_MAPS_API_KEY', None)
    }