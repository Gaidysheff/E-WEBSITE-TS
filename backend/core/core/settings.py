from pathlib import Path
from dotenv import load_dotenv
import os
from corsheaders.defaults import default_headers

load_dotenv()


# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv("SECRET_KEY") or os.getenv("MY_SECRET_KEY")

DEBUG = True

ALLOWED_HOSTS = [
        "localhost",
        "127.0.0.1",
        "192.168.20.2",
    ]


CSRF_TRUSTED_ORIGINS = [
    "https://eshop.gaidysheff.ru",
    "https://e-website-ts.vercel.app",
]
# CSRF_TRUSTED_ORIGINS = ["https://mwu0o2-83-217-13-197.ru.tuna.am"]


# Application definition

INSTALLED_APPS = [
    "modeltranslation",  # Обязательно сверху!
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "api.apps.ApiConfig",
    "app_news.apps.AppNewsConfig",
    "users.apps.UsersConfig",
    "mailing.apps.MailingConfig",
    "rest_framework",
    "django_rest_passwordreset",
    "corsheaders",
    "knox",
    "crispy_forms",
    "crispy_bootstrap4",
    "drf_spectacular",
    "colorfield",
    "social_django",  # Пакет для интеграции социальных сетей
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    # "corsheaders.middleware.CorsMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    #! <-- СТРОГО ОБЯЗАТЕЛЬНО ДЛЯ ПЕРЕВОДОВ API!
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

AUTH_USER_MODEL = "users.CustomUser"

AUTHENTICATION_BACKENDS = [
    # 'users.auth_backend.EmailBackend',
    # "social_core.backends.vk.VKOAuth2",  # Для VK
    "social_core.backends.yandex.YandexOAuth2",  # Добавляем Яндекс
    "django.contrib.auth.backends.ModelBackend",  # this line fixed the problem
]

ROOT_URLCONF = "core.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ("knox.auth.TokenAuthentication",),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",  #! Всё закрыто по умолчанию
    ],
}

SPECTACULAR_SETTINGS = {
    "TITLE": "My Ecommerce Project",
    "DESCRIPTION": "Your project description",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

WSGI_APPLICATION = "core.wsgi.application"


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = []

# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

# LANGUAGE_CODE = "en-us"

LANGUAGE_CODE = "ru"
LANGUAGES = [
    ("ru", "Русский"),
    ("en", "English"),
]

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True

#* ============================= Base URLs =============================

BASE_URL_FRONTEND = "http://localhost:5173"
FRONTEND_URL = BASE_URL_FRONTEND  # дублируем для совместимости
BASE_URL_BACKEND = "http://127.0.0.1:8000"

#* ======================================================================

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "static/"
MEDIA_URL = "/media/"

STATIC_ROOT = os.path.join(BASE_DIR, "static")
MEDIA_ROOT = os.path.join(BASE_DIR, "media")
STATICFILES_DIRS = [os.path.join(BASE_DIR, "mailing/static")]


# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap4"
CRISPY_TEMPLATE_PACK = "bootstrap4"

#* ============================== CORS settings ==============================

CORS_ALLOW_HEADERS = list(default_headers) + [
    "accept-language",  # Разрешаем читать этот заголовок при CORS-запросах
]

# 1. ОТКЛЮЧАЕМ разрешение для всех (это ломает запросы с credentials)
CORS_ALLOW_ALL_ORIGINS = False

# 2. Обязательно разрешаем передачу учетных данных (куки/токены)
CORS_ALLOW_CREDENTIALS = True  # Обязательно разрешаем передачу кук/авторизации

CORS_ALLOW_HEADERS = list(default_headers) + [
    "accept-language",
    "authorization",
    "content-type",
    "accept",
    "origin",
    "x-csrftoken",
]

CORS_ALLOW_METHODS = [
    "DELETE",
    "GET",
    "OPTIONS",
    "PATCH",
    "POST",
    "PUT",
]

#! СТРОГО БЕЗ слэша на конце!
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://172.27.32.1:5173",
    "http://192.168.20.2:5173",
]
#* ======================= STRIPE ==========================

STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
STRIPE_PUBLIC_KEY = os.getenv("STRIPE_PUBLIC_KEY")

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

#* =================== Cloud Payments =======================

CLOUD_PAYMENTS_API_SECRET_KEY = os.getenv("CLOUD_PAYMENTS_API_SECRET_KEY")
CLOUD_PAYMENTS_PUBLIC_ID = os.getenv("CLOUD_PAYMENTS_PUBLIC_ID")

#* ===================== for Social Auth =====================

# Позволяет всплывающему окну общаться с вашим приложением
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin-allow-popups"
# Необязательно, но полезно для работы с внешними ресурсами (Google, карты)
SECURE_REFERRER_POLICY = "no-referrer-when-downgrade"

# Ключи из личного кабинета VK
SOCIAL_AUTH_VKID_OAUTH2_KEY = os.getenv("SOCIAL_AUTH_VKID_OAUTH2_KEY")
SOCIAL_AUTH_VKID_OAUTH2_SECRET = os.getenv("SOCIAL_AUTH_VKID_OAUTH2_SECRET")

# Ключи из личного кабинета Яндекса
SOCIAL_AUTH_YANDEX_OAUTH2_KEY = os.getenv("SOCIAL_AUTH_YANDEX_OAUTH2_KEY")
SOCIAL_AUTH_YANDEX_OAUTH2_SECRET = os.getenv("SOCIAL_AUTH_YANDEX_OAUTH2_SECRET")

# Запрашиваем у Яндекса расширенные данные (заголовки)
SOCIAL_AUTH_YANDEX_OAUTH2_SCOPE = [
    "login:email",
    "login:info",
    "login:birthday",
    "login:avatar",
    "login:default_phone",
]

# Настройка создания пользователя: Django автоматически создаст юзера
# в вашей модели, если его еще нет в базе, или свяжет по email.
SOCIAL_AUTH_PIPELINE = (
    "social_core.pipeline.social_auth.social_details",
    "social_core.pipeline.social_auth.social_uid",
    "social_core.pipeline.social_auth.auth_allowed",
    "social_core.pipeline.social_auth.social_user",
    "social_core.pipeline.user.get_username",
    "social_core.pipeline.social_auth.associate_by_email",
    # Ели юзер уже есть с таким email — связываем, а не создаем дубликат!
    "social_core.pipeline.user.create_user",
    # Если юзера нет — создаем в БД
    "social_core.pipeline.social_auth.associate_user",
    "social_core.pipeline.social_auth.load_extra_data",
    "social_core.pipeline.user.user_details",
    # Заполняет first_name, last_name, email
    "api.users.pipelines.save_custom_user_details",
    # Наш кастомный шаг для даты рождения и телефона!
)

# Фиксируем адрес возврата для бэкенда. Он должен СТРОГО совпадать с фронтендом!
SOCIAL_AUTH_YANDEX_OAUTH2_REDIRECT_URL = (
    "http://localhost:5173/ru/social-auth-callback"
)
SOCIAL_AUTH_VKID_OAUTH2_REDIRECT_URL = "http://localhost:5173/ru/vk-auth-callback"



#* ===================== for Mailing =====================

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"

#  ======================= Gmail ==========================
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
DEFAULT_FROM_EMAIL = "KALIKA Shop <gaidysheff@gmail.com>"
EMAIL_HOST_USER = os.getenv("GMAIL_EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("GMAIL_EMAIL_HOST_PASSWORD")

#   ======================= Yandex ==========================
# EMAIL_HOST = "smtp.yandex.ru"
# EMAIL_PORT = 465
# EMAIL_HOST_USER = os.getenv("YANDEX_EMAIL_HOST_USER")
# EMAIL_HOST_PASSWORD = os.getenv("YANDEX_EMAIL_HOST_PASSWORD")
# EMAIL_USE_SSL = True

# ACCOUNT_EMAIL_REQUIRED = True
# ACCOUNT_UNIQUE_EMAIL = True
# ACCOUNT_USERNAME_REQUIRED = False
# ACCOUNT_AUTHENTICATION_METHOD = "email"
# ACCOUNT_EMAIL_VERIFICATION = "mandatory"
