from django.conf import settings
from django.db import models
import random
import string

from transliterate import translit
from django.core.exceptions import ValidationError
from django.utils.text import slugify

from colorfield.fields import ColorField

from .mixins import MyMemoryAutoTranslateMixin  # Импортируем наш миксин

# from deep_translator import GoogleTranslator  # Бесплатный переводчик


# ------------------ Менеджеры для выбора "в наличии" ------------------
class ProductAvailabilityManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_available=Product.Status.AVAILABLE)


# ------------------------------------------------------------------------
class Category(MyMemoryAutoTranslateMixin, models.Model):

    name = models.CharField(max_length=255, unique=True, verbose_name="Название")
    slug = models.SlugField(
        max_length=255, unique=True, db_index=True, verbose_name="Slug"
    )
    image = models.FileField(upload_to="images_categories", blank=True, null=True, verbose_name="Файл изображения")

    def __str__(self):
        return self.name or f"Category #{self.id}"

    class Meta:
        verbose_name = "Категорию"
        verbose_name_plural = "2.2 КАТЕГОРИИ"
        ordering = [
            "name",
        ]

    translate_fields = ["name"]

    # def save(self, *args, **kwargs):

    #     if not self.slug:
    #         self.slug = slugify(self.name)
    #         unique_slug = self.slug
    #         counter = 1
    #         if Category.objects.filter(slug=unique_slug).exists():
    #             unique_slug = f'{self.slug}-{counter}'
    #             counter += 1
    #         self.slug = unique_slug

    #     super().save(*args, **kwargs)


class Brand(MyMemoryAutoTranslateMixin, models.Model):
    name = models.CharField(
        max_length=255, 
        blank=True,
        null=True, 
        unique=True,
        verbose_name="Название"
        )
    slug = models.SlugField(
        max_length=255,
        unique=True,  
        blank=True, 
        db_index=True,
        verbose_name="Slug"
    )

    def __str__(self):
        return self.name or f"Brand #{self.id}"

    class Meta:
        verbose_name = "Бренд"
        verbose_name_plural = "2.5 БРЕНДЫ"
        ordering = [
            "name",
        ]

    def clean(self):
        """Проверка перед сохранением: хотя бы одно поле названия должно быть заполнено"""
        super().clean()
        if not self.name_ru and not self.name_en:
            raise ValidationError(
                "Необходимо заполнить хотя бы одно поле: 'Название [ru]' или 'Название [en]'."
            )


    def save(self, *args, **kwargs):
        # 1. Автоматическая транслитерация недостающего языка
        if self.name_ru and not self.name_en:
            self.name_en = translit(self.name_ru, "ru", reversed=True)
        elif self.name_en and not self.name_ru:
            self.name_ru = translit(self.name_en, "ru")

        # 2. Автоматическая генерация слага, если он не задан вручную
        if not self.slug:
            # Берем за основу английское название 
            # (оно уже гарантированно есть после шага 1)
            base_name = self.name_en or translit(self.name_ru, "ru", reversed=True)
            self.slug = slugify(base_name)

        super().save(*args, **kwargs)


class Color(MyMemoryAutoTranslateMixin, models.Model):
    name = models.CharField(max_length=255, unique=True, verbose_name="Название")
    color_code = ColorField(
        default="#FF0000",
        verbose_name="Выберите цвет",
    )

    def __str__(self):
        return self.name or f"Color #{self.id}"

    class Meta:
        verbose_name = "Цвет"
        verbose_name_plural = "2.6 ЦВЕТА"
        ordering = [
            "name",
        ]

    translate_fields = ["name"]


# ------------------------------------------
# 1. Создаем функцию вверху файла models.py
def get_default_brand():
    try:
        return Brand.objects.get(name="unknown").id
    except Brand.DoesNotExist:
        return None  # Или любой другой резервный ID


def get_default_color():
    try:
        return Color.objects.get(color_code="#FF0000").id
    except Color.DoesNotExist:
        return None  # Или любой другой резервный ID


class Product(MyMemoryAutoTranslateMixin, models.Model):

    MALE = "M"
    FEMALE = "F"
    UNISEX = "U"
    GENDER_CHOICES = {MALE: "для мужчин", FEMALE: "для женщин", UNISEX: "унисекс"}

    CIRCULAR = "C"
    QUADRATIC = "Q"
    TRIANGULAR = "T"
    SHAPE_CHOICES = {
        CIRCULAR: "Круглая",
        QUADRATIC: "Квадратная",
        TRIANGULAR: "Треугольная",
    }

    class Status(models.IntegerChoices):
        AVAILABLE = 1, "в наличии"
        OUT = 0, "нет в наличии"

    name = models.CharField(max_length=255, unique=True, verbose_name="Название")
    slug = models.SlugField(
        max_length=255, unique=True, db_index=True, verbose_name="Slug"
    )

    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_DEFAULT,
        # on_delete=models.SET_NULL,
        # blank=True,
        # null=True,
        related_name="products",
        # default=Brand.objects.get(name="unknown").id,
        default=get_default_brand,
        # 🔥 ПЕРЕДАЕМ ИМЯ ФУНКЦИИ БЕЗ СКОБОК! Django вызовет её сам, когда будет нужно
        verbose_name="Бренд",
    )

    color = models.ForeignKey(
        Color,
        on_delete=models.SET_DEFAULT,
        # on_delete=models.SET_NULL,
        # blank=True,
        # null=True,
        related_name="goods",
        # default=Color.objects.get(color_code="#FF0000").id,
        default=get_default_color,
        verbose_name="Цвет",
    )

    description = models.TextField(null=True, blank=True, verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    image = models.ImageField(
        upload_to="images_products/%Y/%m/%d/", blank=True, null=True, verbose_name="Файл изображения"
    )
    featured = models.BooleanField(default=False, verbose_name="Рекомендуемый Товар")
    carousel = models.BooleanField(default=False, verbose_name="добавить в Карусель")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        related_name="products",
        blank=True,
        null=True,
        verbose_name="Категория",
    )
    gender = models.CharField(
        max_length=2, choices=GENDER_CHOICES, default=UNISEX, verbose_name="Пол"
    )

    shape = models.CharField(
        max_length=2, choices=SHAPE_CHOICES, default=QUADRATIC, verbose_name="Форма"
    )

    is_available = models.BooleanField(
        choices=tuple(map(lambda x: (bool(x[0]), x[1]), Status.choices)),
        default=Status.AVAILABLE,
        verbose_name="Наличие",
    )

    objects = models.Manager()
    available = ProductAvailabilityManager()

    def __str__(self):
        return self.name or f"Product #{self.id}"

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "2.1 ТОВАРЫ"
        ordering = [
            "name",
        ]

    # Перечисляем все поля через запятую — миксин переведет их за ОДИН пакетный запрос к API!
    translate_fields = ["name", "description"]

    # ===== функционал сохранения перевода передаём в Mixin для тиражирования =====
    # ==== Метод save() писать НЕ НУЖНО, он автоматически прилетит из миксина! ====
    # =============================================================================
    # def save(self, *args, **kwargs):
    #     # Если русское поле заполнено, а английское оставили пустым:
    #     if self.name_ru and not self.name_en:
    #         try:
    #             # Автоматически переводим через Google
    #             self.name_en = GoogleTranslator(source="ru", target="en").translate(
    #                 self.name_ru
    #             )
    #         except Exception:
    #             pass  # Если нет интернета, просто пропускаем

    #     if self.description_ru and not self.description_en:
    #         try:
    #             self.description_en = GoogleTranslator(
    #                 source="ru", target="en"
    #             ).translate(self.description_ru)
    #         except Exception:
    #             pass

    #     super().save(*args, **kwargs)


def generate_random_string(length=10):
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


class Cart(models.Model):
    cart_code = models.CharField(
        max_length=11, unique=True, default=generate_random_string
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="carts",
    )

    def __str__(self):
        return self.cart_code

    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="cartitems")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="item")
    quantity = models.IntegerField(default=1)

    @property
    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in cart {self.cart.cart_code}"

    class Meta:
        verbose_name = "Товары в корзинах"
        verbose_name_plural = "Товары в корзинах"


class Review(MyMemoryAutoTranslateMixin, models.Model):

    RATING_CHOICES = [
        (1, "1 - Poor"),
        (2, "2 - Fair"),
        (3, "3 - Good"),
        (4, "4 - Very Good"),
        (5, "5 - Excellent"),
    ]

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="reviews", verbose_name = "Товар"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews", verbose_name = "Пользователь"
    )
    rating = models.PositiveIntegerField(choices=RATING_CHOICES, verbose_name = "Рейтинг")
    review = models.TextField(verbose_name = "Отзыв")
    created = models.DateTimeField(auto_now_add=True, verbose_name = "Создано")
    updated = models.DateTimeField(auto_now=True, verbose_name = "Обновлено")

    def __str__(self):
        return f"Обзор пользователя: {self.user.username} на товар '{self.product.name}'"
        # return f"{self.user.username}'s review on {self.product.name}"

    class Meta:
        unique_together = ["user", "product"]
        ordering = ["-created"]
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    translate_fields = ["review"]


class ProductRating(models.Model):
    product = models.OneToOneField(
        Product, on_delete=models.CASCADE, related_name="rating"
    )
    average_rating = models.FloatField(default=0.0)
    total_reviews = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.product.name} - {self.average_rating} ({self.total_reviews} reviews)"

    class Meta:
        verbose_name = "Рейтинг товара"
        verbose_name_plural = "Рейтинги товаров"


class Wishlist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wishlists"
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="wishlist"
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "product"]

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"

    class Meta:
        verbose_name = 'Список "Избранное"'
        verbose_name_plural = 'Списки "Избранное"'


class Order(models.Model):
    checkout_id = models.CharField(max_length=255, unique=True)
    # stripe_checkout_id = models.CharField(max_length=255, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10)
    customer_email = models.EmailField()
    status = models.CharField(
        max_length=20, choices=[("Pending", "Pending"), ("Paid", "Paid")]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.checkout_id} - {self.status}"
        # return f"Order {self.stripe_checkout_id} - {self.status}"

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = [
            "-created_at",
        ]



class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)

    def __str__(self):
        return f"Order {self.product.name} - {self.order.checkout_id}"
        # return f"Order {self.product.name} - {self.order.stripe_checkout_id}"

    class Meta:
        verbose_name = "Товары в заказе"
        verbose_name_plural = "Товары в заказах"


class CustomerAddress(MyMemoryAutoTranslateMixin, models.Model):
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="address"
    )
    street = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="Улицы"
    )
    house = models.CharField(max_length=10, blank=True, null=True, verbose_name="Дом")
    apartment = models.CharField(
        max_length=10, blank=True, null=True, verbose_name="Квартира"
    )
    city = models.CharField(max_length=50, blank=True, null=True, verbose_name="Город")
    zip = models.CharField(max_length=6, blank=True, null=True, verbose_name="Индекс")
    region = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="Регион"
    )
    state = models.CharField(
        max_length=50, default="Россия", blank=True, null=True, verbose_name="Страна"
    )
    # phone = models.CharField(max_length=13, blank=True, null=True)

    def __str__(self):
        return f"{self.customer.email} - {self.street} - {self.city}"

    def save(self, *args, **kwargs):
        # Если заполнено только русское название, транслитерируем на английский
        if self.street_ru and not self.street_en:
            self.street_en = translit(self.street_ru, "ru", reversed=True)
        # Если заполнено только английское, выполняем обратную транслитерацию
        elif self.street_en and not self.street_ru:
            self.street_ru = translit(self.street_en, "ru")
        super().save(*args, **kwargs)

    # Перечисляем все поля через запятую — миксин переведет их за ОДИН пакетный запрос к API!
    translate_fields = ["city", "region", "state"]

    class Meta:
        verbose_name = "Адрес пользователя"
        verbose_name_plural = "Адреса пользователей"


class DeliveryOption(MyMemoryAutoTranslateMixin, models.Model):

    name = models.CharField(max_length=100, verbose_name="Название (напр. DHL)")
    description = models.TextField(blank=True, verbose_name="Описание")
    icon = models.ImageField(
        upload_to="icon_delivery",
        null=True,
        blank=True,
        verbose_name="Загрузить иконку",
    )
    price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, verbose_name="Стоимость"
    )
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    is_pickup = models.BooleanField(default=False, verbose_name="Это самовывоз?")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок сортировки")

    class Meta:
        verbose_name = "Вариант доставки"
        verbose_name_plural = "2.3 ДОСТАВКА"
        ordering = ["order"]

    def __str__(self):
        return f"{self.name} - {self.price}₽"

    # Перечисляем все поля через запятую — миксин переведет их за ОДИН пакетный запрос к API!
    translate_fields = ["name", "description"]


class PricePresets(models.Model):
    label = models.CharField(max_length=100, verbose_name="Ярлык для диапазона")
    min_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="Минимальная цена",
    )
    max_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="Максимальная цена",
    )
    order = models.PositiveIntegerField(default=0, verbose_name="№ по порядку")

    class Meta:
        verbose_name = "Диапазоны цены"
        verbose_name_plural = "2.4 ДИАПАЗОНЫ ЦЕН"
        ordering = ["order"]

    def __str__(self):
        return self.label


class CurrencyRate(models.Model):
    code = models.CharField(max_length=3, unique=True)  # USD, EUR
    rate = models.DecimalField(
        max_digits=10, decimal_places=4
    )  # Сколько рублей стоит 1 единица
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"1 {self.code} = {self.rate} RUB (updated: {self.updated_at.strftime('%Y-%m-%d %H:%M')})"

    class Meta:
        verbose_name = "Курс валюты"
        verbose_name_plural = "Курсы валют"
