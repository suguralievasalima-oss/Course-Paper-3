# simple_library_project/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls), # Встроенная админ-панель Django
    path('accounts/', include('django.contrib.auth.urls')), # Встроенные URL-ы для аутентификации (login, logout, password_reset и т.д.)
    path('', include('library.urls')), # Подключаем URL-ы нашего приложения 'library'
]

# Обслуживание медиа-файлов и статических файлов во время разработки
if settings.DEBUG:
    # URL для медиа-файлов (например, обложек книг)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # URL для статических файлов (CSS, JS, наших изображений)
    # В продакшене эти файлы должен обслуживать веб-сервер (Nginx/Apache), а не Django.
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
