from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.base_user import BaseUserManager
from django.utils import translation

from django_rest_passwordreset.signals import reset_password_token_created
from django.dispatch import receiver
from django.urls import reverse
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import EmailMultiAlternatives
import os
from api.mixins import MyMemoryAutoTranslateMixin
from transliterate import translit
from django.conf import settings
import uuid

# Импортируем наш миксин из Приложения api


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is a required field")

        email = self.normalize_email(email)

        # 🔥 ЖЕСТКАЯ ПРОВЕРКА:
        # Если username не пришел, равен пустоте,
        # ИЛИ равен самому email (проделки DRF)
        current_username = extra_fields.get("username")
        if not current_username or current_username == email:
            extra_fields["username"] = email.split("@")[0]

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


class CustomUser(MyMemoryAutoTranslateMixin, AbstractUser):
    email = models.EmailField(max_length=200, unique=True)
    username = models.CharField(max_length=200, null=True, blank=True)
    birthday = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=13, blank=True, null=True)

    image = models.ImageField(
        upload_to="images_users/%Y/%m/%d/",
        default="images_users/default-user.jpg",
        blank=True,
        null=True,
        verbose_name="Фото",
    )

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def save(self, *args, **kwargs):
        # 1. Проверяем, что email заполнен, а username пустой (или равен None)
        if self.email and not self.username:
            # 2. Извлекаем часть до собаки и записываем в username
            self.username = self.email.split("@")[0]

        # 3. Если заполнено только русское имя, транслитерируем на английский
        if self.first_name_ru and not self.first_name_en:
            self.first_name_en = translit(self.first_name_ru, "ru", reversed=True)
        # 4. Если заполнено только английское, выполняем обратную транслитерацию
        elif self.first_name_en and not self.first_name_ru:
            self.first_name_ru = translit(self.first_name_en, "ru")

        # 3. Если заполнено только русская фамилия, транслитерируем на английский
        if self.last_name_ru and not self.last_name_en:
            self.last_name_en = translit(self.last_name_ru, "ru", reversed=True)
        # 4. Если заполнено только английская, выполняем обратную транслитерацию
        elif self.last_name_en and not self.last_name_ru:
            self.last_name_ru = translit(self.last_name_en, "ru")

        # 5. Обязательно вызываем стандартный метод сохранения родительского класса
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email


class EmailChangeRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="email_change_requests",
    )
    new_email = models.EmailField()
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Change to {self.new_email} for {self.user.email}"

    class Meta:
        verbose_name = "Запрос на замену email"
        verbose_name_plural = "Запросы на замену email"


@receiver(reset_password_token_created)
def password_reset_token_created(reset_password_token, *args, **kwargs):
    sitelink = os.getenv("BASE_URL_FRONTEND")
    # sitelink = "http://localhost:5173"

    # token = "{}".format(reset_password_token.key)

    token = reset_password_token.key

    # 1. Получаем текущий язык запроса (например, 'ru' или 'en')
    # Если Django его не определил, ставим дефолтный 'en'
    lang = translation.get_language() or "en"

    # Сокращаем локали типа 'ru-ru' до чистых двух букв 'ru'
    lang = lang.split("-")[0]

    # 2. Собираем идеальную мультиязычную ссылку для TanStack Router
    full_link = f"{sitelink}/{lang}/password-reset/{token}"

    # full_link = str(sitelink) + str("/password-reset/") + str(token)

    # print(token)
    # print(full_link)

    context = {"full_link": full_link, "email_address": reset_password_token.user.email}

    # Выбираем нужный шаблон
    template_name = (
        "users/password_reset_en.html"
        if lang == "en"
        else "users/password_reset_ru.html"
    )

    html_message = render_to_string(template_name, context=context)
    # html_message = render_to_string("core/password_reset.html", context=context)

    plain_message = strip_tags(html_message)

    msg = EmailMultiAlternatives(
        # subject="Request for resetting password for {title}".format(
        #     title=reset_password_token.user.email
        # ),
        subject=(
            "Request for resetting password for {title}".format(
                title=reset_password_token.user.email
            )
            if lang == "en"
            else "Запрос на смену пароля для {title}".format(
                title=reset_password_token.user.email
            )
        ),
        body=plain_message,
        # from_email="sender@example.com",
        from_email=settings.DEFAULT_FROM_EMAIL,
        # Рекомендуется использовать этот параметр DEFAULT_FROM_EMAIL
        # - это Company Name
        to=[reset_password_token.user.email],
    )

    msg.attach_alternative(html_message, "text/html")
    msg.send()
