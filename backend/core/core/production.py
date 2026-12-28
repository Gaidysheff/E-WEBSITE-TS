import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
from .settings import *


SECRET_KEY = os.getenv("SECRET_KEY") or os.getenv("MY_SECRET_KEY")

DEBUG = False

HOSTNAME = os.getenv("WEBSITE_HOSTNAME")

ALLOWED_HOSTS = [HOSTNAME, f"www.{HOSTNAME}"]

#! Строго БЕЗ слэша на конце!
CSRF_TRUSTED_ORIGINS = [
    f"https://{HOSTNAME}",
    "https://e-website-ts.vercel.app",
]

#! СТРОГО БЕЗ слэша на конце!
CORS_ALLOWED_ORIGINS = [
    f"https://{HOSTNAME}",
    "https://e-website-ts.vercel.app",
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("DB_NAME"),
        "USER": os.getenv("DB_USER"),
        "PASSWORD": os.getenv("DB_PASSWORD"),
        "HOST": "localhost",
        "PORT": "3306",
        "OPTIONS": {
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

#! ДЛЯ ДЕПЛОЯ - Пути должны быть абсолютными
#! можно не указывать, так как потом всё равно делать метки
#! из папки public_html
# STATIC_ROOT = ""
# MEDIA_ROOT = ""


#! Обязательно добавляем https://
BASE_URL_BACKEND = f"https://{HOSTNAME}"
BASE_URL_FRONTEND = f"https://{HOSTNAME}"
FRONTEND_URL = BASE_URL_FRONTEND  # дублируем для совместимости


#* ===================== for Social Auth =====================
SOCIAL_AUTH_YANDEX_OAUTH2_REDIRECT_URL = f"https://{HOSTNAME}/ru/social-auth-callback"
SOCIAL_AUTH_VKID_OAUTH2_REDIRECT_URL = f"https://{HOSTNAME}/ru/vk-auth-callback"


#* ===================== for Mailing =====================
EMAIL_HOST = "smtp.beget.com"  # Используем хост Beget
EMAIL_PORT = 2525  # Используем успешный порт из telnet!
EMAIL_HOST_USER = os.getenv(
    "BEGET_EMAIL_HOST_USER"
)  # Корпоративный ящик (полностью с доменом)
EMAIL_HOST_PASSWORD = os.getenv("BEGET_EMAIL_HOST_PASSWORD")
EMAIL_USE_TLS = False  # Отключаем TLS, чтобы обойти ошибку сертификатов
EMAIL_TIMEOUT = 5
# Адрес отправителя по умолчанию (должен совпадать с EMAIL_HOST_USER)
DEFAULT_FROM_EMAIL = os.getenv("BEGET_EMAIL_HOST_USER")