# simple_library_project/settings.py

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-your-secret-key-here-very-secret-and-long' # !!! ОБЯЗАТЕЛЬНО ИЗМЕНИТЕ ЭТО В ПРОДАКШЕНЕ!!!
DEBUG = True # В продакшене установите False
ALLOWED_HOSTS = [] # В продакшене укажите домены вашего сайта, например ['yourwebsite.com', 'www.yourwebsite.com']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Наши приложения
    'library.apps.LibraryConfig', # Наше единственное приложение
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'simple_library_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'], # Глобальная папка для шаблонов
        'APP_DIRS': True, # Django будет искать шаблоны в папках 'templates' внутри приложений
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'simple_library_project.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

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

LANGUAGE_CODE = 'en-us' # Можно изменить на 'ru-ru' для русского языка
TIME_ZONE = 'UTC' # Можно изменить на 'Europe/Moscow'

USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / "static", # Путь к нашей глобальной папке 'static'
]
# STATIC_ROOT = BASE_DIR / "staticfiles" # Для развертывания, куда будут собираться статические файлы

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media' # Папка для пользовательских загрузок (обложки книг)

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_REDIRECT_URL = 'home' # Куда перенаправлять после успешного входа
LOGOUT_REDIRECT_URL = 'home' # Куда перенаправлять после выхода
LOGIN_URL = 'login' # URL для страницы входа (имя URL-шаблона)
