from django.db import transaction
import stripe
import json
from django.conf import settings
from django.shortcuts import get_object_or_404, render
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q, Max
from django.http import JsonResponse
import requests
from requests.auth import HTTPBasicAuth

from rest_framework.response import Response
from rest_framework import status
from .models import (
    Cart,
    CartItem,
    Category,
    CustomerAddress,
    Order,
    OrderItem,
    Product,
    Review,
    Wishlist,
    DeliveryOption,
    Brand,
    Color,
    PricePresets,
)
from .serializers import (
    CartItemSerializer,
    CartSerializer,
    CategoryDetailSerializer,
    CategoryListSerializer,
    CustomerAddressSerializer,
    OrderSerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    ReviewSerializer,
    SimpleCartSerializer,
    WishlistSerializer,
    DeliveryOptionSerializer,
)
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from django.views.decorators.csrf import csrf_exempt  # Если React на другом порту

# from rest_framework import permissions
from rest_framework.permissions import AllowAny

from django.http import HttpResponse
from rest_framework.authentication import SessionAuthentication
from api.utils.currency import get_actual_rates

# from .utils.currency import get_actual_rates  # Скорректируйте путь


class UnsafeSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return  # Пропускаем проверку CSRF


User = get_user_model()

# Create your views here.

stripe.api_key = settings.STRIPE_SECRET_KEY

endpoint_secret = settings.WEBHOOK_SECRET

BASE_URL_FRONTEND = settings.BASE_URL_FRONTEND

# ========================= Products ===============================


@api_view(["GET"])
@permission_classes([AllowAny])
# @permission_classes([IsAuthenticated])
def featured_product_list(request):
    products = Product.objects.filter(featured=True)
    serializer = ProductListSerializer(products, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([AllowAny])
def products_for_carousel(request):
    products = Product.objects.filter(carousel=True)
    serializer = ProductListSerializer(products, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([AllowAny])
def product_detail(request, slug):
    product = Product.objects.get(slug=slug)
    serializer = ProductDetailSerializer(product)
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([AllowAny])
def product_search(request):
    query = request.query_params.get("query")
    # query = request.data.get("query")
    if not query:
        return Response("No query provided", status=400)

    products = Product.objects.filter(
        Q(name__icontains=query)
        | Q(description__icontains=query)
        | Q(category__name__icontains=query)
    )
    serializer = ProductListSerializer(products, many=True)
    return Response(serializer.data)


# ======================= Filtering =============================
@api_view(["GET"])
@permission_classes([AllowAny])
def product_filtering(request):
    # Извлекаем параметры
    page_number = request.query_params.get("page", 1)
    page_size = request.query_params.get("page_size", 10)  # 10 по умолчанию

    search_query = request.query_params.get("search", "")
    shape_query = request.query_params.get("shape", "")
    brand_query = request.query_params.get("brand", "")
    min_p = request.query_params.get("min_price")
    max_p = request.query_params.get("max_price")
    color_query = request.query_params.get("color")
    rating_query = request.query_params.get("rating")
    in_stock = request.query_params.get("in_stock")

    # Получаем параметр сортировки:
    # например, "price_asc", "price_desc", "name_asc", "rating_desc"
    ordering = request.query_params.get("ordering", "-id")  # По умолчанию новые (по ID)

    # Начинаем со всех товаров
    products = Product.objects.all().order_by(
        "id"
    )  # Сначала ВСЕГДА инициализируем базовый QuerySet
    # .order_by('id') ОБЯЗАТЕЛЕН для стабильной пагинации

    # Добавляем фильтр по форме
    if shape_query:
        # products = products.filter(shape__icontains=shape_query)
        products = products.filter(shape=shape_query)
    # Фильтруем по строке поиска
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(brand__name__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    # Добавляем фильтр по бренду
    if brand_query:
        # "4,6" -> [4, 6]
        brand_ids = [int(x) for x in brand_query.split(",")]
        products = products.filter(brand_id__in=brand_ids)

    # Добавляем фильтр по цене
    # Фильтруем только если значения переданы и они не пустые
    if min_p and min_p != "undefined":
        products = products.filter(price__gte=float(min_p))

    if max_p and max_p != "undefined":
        # Если на фронте maxLimit, можем вообще не ограничивать сверху
        # или ограничивать по присланному числу
        products = products.filter(price__lte=float(max_p))

    # Добавляем фильтр по цвету
    if color_query:
        color_ids = [int(x) for x in color_query.split(",")]
        products = products.filter(color_id__in=color_ids)

    if rating_query and rating_query.isdigit():
        # Используем двойное подчеркивание для обращения к связанному полю
        # average_rating
        # gte = Greater Than or Equal (>=)
        products = products.filter(rating__average_rating__gte=int(rating_query))

    if in_stock == "true":
        products = products.filter(is_available=True)

    if ordering == "price_asc":
        products = products.order_by("price")
    elif ordering == "price_desc":
        products = products.order_by("-price")
    elif ordering == "name_asc":
        products = products.order_by("name")
    elif ordering == "name_desc":
        products = products.order_by("-name")
    elif ordering == "rating_desc":
        # Сортировка по связанной модели ProductRating
        # Знак минус перед rating__average_rating означает "по убыванию"
        products = products.order_by("-rating__average_rating")
    elif ordering == "availability":
        # В Django True > False, поэтому '-is_available' поднимет товары
        # в наличии наверх,
        # а вторым аргументом '-created_at' отсортирует их по новизне
        products = products.order_by("-is_available", "-id")
        # products = products.order_by("-is_available", "-created_at")
    else:
        products = products.order_by("-id")

    rating_stats = {
        "four_plus": products.filter(rating__average_rating__gte=4).count(),
        "three_plus": products.filter(rating__average_rating__gte=3).count(),
        "two_plus": products.filter(rating__average_rating__gte=2).count(),
        "one_plus": products.filter(rating__average_rating__gte=1).count(),
    }

    # Только ПОСЛЕ сортировки применяем пагинацию
    paginator = Paginator(products, page_size)

    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    except Exception as e:
        # ОБЯЗАТЕЛЬНО возвращаем Response при ошибке!
        return Response({"error": str(e)}, status=500)

        # serializer = ProductListSerializer(products, many=True)
        # return Response(serializer.data)

    serializer = ProductListSerializer(page_obj, many=True)

    return Response(
        {
            "count": paginator.count,  # Общее количество товаров
            "rating_stats": rating_stats,  # Отдаем эти цифры фронтенду
            "total_pages": paginator.num_pages,  # Всего страниц
            "current_page": page_obj.number,
            "results": serializer.data,  # Список товаров
        }
    )

    # except Exception as e:
    #     # Это выведет точную ошибку в терминал Django
    #     print(f"Error in filtering: {str(e)}")
    #     return Response({"error": str(e)}, status=500)


# ------------------- Filters --------------------------
@api_view(["GET"])
@permission_classes([AllowAny])
def filter_metadata(request):
    return Response(
        {
            "shapes": [
                {"value": k, "label": v} for k, v in Product.SHAPE_CHOICES.items()
            ],
            "brands": Brand.objects.values("id", "name"),
            "colors": Color.objects.all().values("id", "name", "color_code"),
            "max_price": Product.objects.aggregate(Max("price"))["price__max"],
            # "max_price": Product.objects.aggregate(Max("price"))["price__max"] or 2000,
            "price_presets": PricePresets.objects.values(
                "id",
                "label",
                "min_price",
                "max_price",
                "order",
            ),
        }
    )


# ========================= Category ===============================


@api_view(["GET"])
@permission_classes([AllowAny])
def category_list(request):
    categories = Category.objects.all()
    serializer = CategoryListSerializer(categories, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([AllowAny])
def category_detail(request, slug):
    category = Category.objects.get(slug=slug)
    serializer = CategoryDetailSerializer(category)
    return Response(serializer.data)


# =============================== CART =============================
@api_view(["POST"])
@permission_classes([AllowAny])
def add_to_cart(request):
    cart_code = request.data.get("cart_code")
    product_id = request.data.get("product_id")

    # 1. Ищем корзину или создаём по коду
    cart, created = Cart.objects.get_or_create(cart_code=cart_code)

    # 2. Если пользователь залогинен, а корзина еще "ничья" или чужая — привязываем
    if request.user.is_authenticated and cart.user is None:
        # if cart.user != request.user:
        cart.user = request.user
        cart.save()

    product = get_object_or_404(Product, id=product_id)
    # 3. Добавляем товар
    cartitem, item_created = CartItem.objects.get_or_create(product=product, cart=cart)
    if not item_created:
        cartitem.quantity += 1
    else:
        cartitem.quantity = 1
    cartitem.save()

    # # ---------------- Предыдущая логика -------------------
    # # 1. Определяем владельца (может быть None для гостей)
    # user = request.user if request.user.is_authenticated else None

    # # 2. Ищем или создаем корзину
    # # Используем defaults, чтобы при создании применился user
    # cart, created = Cart.objects.get_or_create(
    #     cart_code=cart_code, defaults={"user": user}
    # )

    # # Если корзина уже была (гостевая), а юзер залогинился — привязываем
    # if not cart.user and user:
    #     cart.user = user
    #     cart.save()

    # cartitem, created = CartItem.objects.get_or_create(product=product, cart=cart)
    # cartitem.quantity = 1
    # cartitem.save()
    # -------------------------------------------------------

    serializer = CartSerializer(cart)
    return Response(serializer.data)


# @api_view(["GET"])
# def get_cart(request, cart_code):
#     cart = Cart.objects.filter(cart_code=cart_code).first()

#     if not cart:
#         # Вместо 404 возвращаем структуру пустой корзины, чтобы фронтенд не падал
#         return Response({"items": [], "total_cart_price": 0}, status=200)

#     serializer = CartSerializer(cart)
#     return Response(serializer.data, status=status.HTTP_200_OK)

# if cart:
#     serializer = CartSerializer(cart)
#     return Response(serializer.data, status=status.HTTP_200_OK)

# return Response({"error": "Cart not found."}, status=status.HTTP_404_NOT_FOUND)


# @api_view(["GET"])
# def get_cart_stat(request):
#     cart_code = request.query_params.get("cart_code")
#     cart = Cart.objects.filter(cart_code=cart_code).first()

#     if cart:
#         serializer = SimpleCartSerializer(cart)
#         return Response(serializer.data)
#     return Response({"error": "Cart not found."}, status=status.HTTP_404_NOT_FOUND)


@api_view(["GET"])
@permission_classes([AllowAny])
def product_in_cart(request):
    cart_code = request.query_params.get("cart_code")
    product_id = request.query_params.get("product_id")

    cart = Cart.objects.filter(cart_code=cart_code).first()
    product = Product.objects.get(id=product_id)

    product_exists_in_cart = CartItem.objects.filter(
        cart=cart, product=product
    ).exists()

    return Response({"product_in_cart": product_exists_in_cart})


@api_view(["PUT"])
def update_cartitem_quantity(request):
    cartitem_id = request.data.get("item_id")
    quantity = request.data.get("quantity")

    quantity = int(quantity)

    cartitem = CartItem.objects.get(id=cartitem_id)
    cartitem.quantity = quantity
    cartitem.save()

    serializer = CartItemSerializer(cartitem)
    return Response(
        {"data": serializer.data, "message": "Cartitem updated successfully!"}
    )


@api_view(["DELETE"])
def delete_cartitem(request, pk):
    cartitem = CartItem.objects.get(id=pk)
    cartitem.delete()

    return Response("Cartitem deleted successfully!", status=204)


@api_view(["GET"])
@permission_classes([AllowAny])
def cart_items_with_total(request):
    # Получаем cart_code из параметров URL: ?cart_code=abc
    cart_code = request.query_params.get("cart_code")

    # Используем filter, чтобы не вызывать DoesNotExist
    cart = Cart.objects.filter(cart_code=cart_code).first()

    if not cart:
        return Response({"items": [], "total_cart_price": 0}, status=200)

    # Фильтруем через связь ForeignKey:
    # cart (поле в CartItem) -> cart_code (поле в Cart)
    # cart_items = CartItem.objects.filter(cart__cart_code=cart_code)

    cart_items = cart.cartitems.all()  # Используйте related_name
    # Вместо if cart_items.exists() просто возвращаем данные
    # Передаем queryset и флаг many=True
    serializer = CartItemSerializer(cart_items, many=True)
    # Считаем общий итог всей корзины на бэкенде (так надежнее)
    total_cart_price = sum(item.total_price for item in cart_items)

    # Если товаров нет, вернется {"items": [], "total_cart_price": 0} и статус 200
    return Response(
        {"items": serializer.data, "total_cart_price": total_cart_price},
        status=status.HTTP_200_OK,
    )


# ========================= REVIEW ================================


@api_view(["POST"])
def add_review(request):

    product_id = request.data.get("product_id")
    email = request.data.get("email")
    rating = request.data.get("rating")
    review_text = request.data.get("review")

    product = Product.objects.get(id=product_id)
    user = User.objects.get(email=email)

    if Review.objects.filter(product=product, user=user).exists():
        return Response(
            {"error": "You already dropped a review for this product"}, status=400
        )

    review = Review.objects.create(
        product=product, user=user, rating=rating, review=review_text
    )
    serializer = ReviewSerializer(review)
    return Response(serializer.data)


@api_view(["PUT"])
def update_review(request, pk):
    review = Review.objects.get(id=pk)
    rating = request.data.get("rating")
    review_text = request.data.get("review")

    review.rating = rating
    review.review = review_text
    review.save()

    serializer = ReviewSerializer(review)
    return Response(serializer.data)


@api_view(["DELETE"])
def delete_review(request, pk):
    review = Review.objects.get(id=pk)
    review.delete()

    return Response("Review deleted successfully!", status=204)


# =================================== WISHLIST ================================


@api_view(["POST"])
def add_to_wishlist(request):
    email = request.data.get("email")
    product_id = request.data.get("product_id")

    user = User.objects.get(email=email)
    product = Product.objects.get(id=product_id)

    wishlist = Wishlist.objects.filter(user=user, product=product)
    if wishlist:
        wishlist.delete()
        return Response("Wishlist deleted successfully!", status=204)

    new_wishlist = Wishlist.objects.create(user=user, product=product)
    serializer = WishlistSerializer(new_wishlist)
    return Response(serializer.data)


@api_view(["GET"])
def my_wishlists(request):
    email = request.query_params.get("email")
    wishlists = Wishlist.objects.filter(user__email=email)
    serializer = WishlistSerializer(wishlists, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def product_in_wishlist(request):
    email = request.query_params.get("email")
    product_id = request.query_params.get("product_id")

    if Wishlist.objects.filter(product__id=product_id, user__email=email).exists():
        return Response({"product_in_wishlist": True})
    return Response({"product_in_wishlist": False})


# ----------------------------------------------------------------
@api_view(["POST"])
def create_checkout_session(request):
    cart_code = request.data.get("cart_code")
    email = request.data.get("email")
    cart = Cart.objects.get(cart_code=cart_code)
    try:
        checkout_session = stripe.checkout.Session.create(
            customer_email=email,
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {"name": item.product.name},
                        "unit_amount": int(item.product.price * 100),  # Amount in cents
                    },
                    "quantity": item.quantity,
                }
                for item in cart.cartitems.all()
            ],
            mode="payment",
            success_url=f"{BASE_URL_FRONTEND}/success",
            cancel_url=f"{BASE_URL_FRONTEND}/failed",
            # success_url="https://e-website-ts.vercel.app/success",
            # cancel_url="https://e-website-ts.vercel.app/failed",
            metadata={"cart_code": cart_code},
        )
        return Response({"data": checkout_session})
    except stripe.error.CardError as e:
        # Since it's a decline, stripe.error.CardError will be caught
        print("Status is: %s" % e.http_status)
        print("Code is: %s" % e.code)
        # param is '' in this case
        print("Param is: %s" % e.param)
        print("Message is: %s" % e.user_message)
    except Exception as e:
        return Response({"error": str(e)}, status=400)


# @api_view(["POST"])
# def create_checkout_session(request):
#     cart_code = request.data.get("cart_code")
#     email = request.data.get("email")
#     cart = Cart.objects.get(cart_code=cart_code)

#     try:
#         checkout_session = stripe.checkout.Session.create(
#             customer_email=email,
#             payment_method_types=["card"],
#             line_items=[
#                 {
#                     "price_data": {
#                         "currency": "usd",
#                         "product_data": {"name": item.product.name},
#                         "unit_amount": int(item.product.price * 100),  # Amount in cents
#                     },
#                     "quantity": item.quantity,
#                 }
#                 for item in cart.cartitems.all()
#             ]
#             + [
#                 {
#                     "price_data": {
#                         "currency": "usd",
#                         "product_data": {"name": "VAT Fee"},
#                         "unit_amount": 500,  # $5 in cents
#                     },
#                     "quantity": 1,
#                 }
#             ],
#             mode="payment",
#             success_url=f"{BASE_URL_FRONTEND}success",
#             cancel_url=f"{BASE_URL_FRONTEND}failed",
#             # success_url=BASE_URL_FRONTEND + "success",
#             # cancel_url=BASE_URL_FRONTEND + "failed",
#             # success_url="https://eshop-xi-green.vercel.app/success",
#             # cancel_url="https://eshop-xi-green.vercel.app/failed",
#             metadata={"cart_code": cart_code},
#         )
#         return Response({"data": checkout_session})
#     except Exception as e:
#         return Response({"error": str(e)}, status=400)


@csrf_exempt
def my_webhook_view(request):
    payload = request.body
    sig_header = request.META["HTTP_STRIPE_SIGNATURE"]
    event = None

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret)
    except ValueError as e:
        # Invalid payload
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        return HttpResponse(status=400)

    if (
        event["type"] == "checkout.session.completed"
        or event["type"] == "checkout.session.async_payment_succeeded"
    ):
        session = event["data"]["object"]
        cart_code = session.get("metadata", {}).get("cart_code")

        fulfill_checkout(session, cart_code)

    return HttpResponse(status=200)


def fulfill_checkout(session, cart_code):

    amount_in_cents = int(session["amount_total"])
    amount_in_currency = amount_in_cents / 100

    order = Order.objects.create(
        checkout_id=session["id"],
        # stripe_checkout_id=session["id"],
        amount=amount_in_currency,
        # amount=session["amount_total"],
        currency=session["currency"],
        customer_email=session["customer_email"],
        status="Paid",
    )

    print(session)

    cart = Cart.objects.get(cart_code=cart_code)
    cartitems = cart.cartitems.all()

    for item in cartitems:
        orderitem = OrderItem.objects.create(
            order=order, product=item.product, quantity=item.quantity
        )

    cart.delete()


# Newly Added


# ========================== User ===========================

# @api_view(["POST"])
# def create_user(request):
#     username = request.data.get("username")
#     email = request.data.get("email")
#     first_name = request.data.get("first_name")
#     last_name = request.data.get("last_name")
#     profile_picture_url = request.data.get("profile_picture_url")

#     new_user = User.objects.create(username=username, email=email,
#                                        first_name=first_name, last_name=last_name, profile_picture_url=profile_picture_url)
#     serializer = UserSerializer(new_user)
#     return Response(serializer.data)


@api_view(["GET"])
def existing_user(request, email):
    try:
        User.objects.get(email=email)
        return Response({"exists": True}, status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({"exists": False}, status=status.HTTP_404_NOT_FOUND)


# ========================== ORDERS ===========================


@api_view(["GET"])
def get_orders(request):
    email = request.query_params.get("email")
    orders = Order.objects.filter(customer_email=email).order_by("-created_at")
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def user_orders_list(request):
    # Извлекаем только заказы текущего пользователя и сортируем: сначала новые
    orders = Order.objects.filter(customer_email=request.user).order_by("-created_at")
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(["POST"])
def add_address(request):
    email = request.data.get("email")
    street = request.data.get("street")
    house = request.data.get("house")
    apartment = request.data.get("apartment")
    city = request.data.get("city")
    zip = request.data.get("zip")
    region = request.data.get("region")
    state = request.data.get("state")
    # phone = request.data.get("phone")

    if not email:
        return Response({"error": "Email is required"}, status=400)

    customer = User.objects.get(email=email)

    address, created = CustomerAddress.objects.get_or_create(customer=customer)
    address.email = email
    address.street = street
    address.house = house
    address.apartment = apartment
    address.city = city
    address.zip = zip
    address.region = region
    address.state = state
    # address.phone = phone
    address.save()

    serializer = CustomerAddressSerializer(address)
    return Response(serializer.data)


@api_view(["GET"])
def get_address(request):
    email = request.query_params.get("email")
    address = CustomerAddress.objects.filter(customer__email=email)
    if address.exists():
        address = address.last()
        serializer = CustomerAddressSerializer(address)
        return Response(serializer.data, status=status.HTTP_200_OK)
    return Response({"error": "Address not found"}, status=200)


# ======================= proceed with CloudPayments =========================
# Этот вариант с использованием DRF не хочет отключать авторизацию,
# поэтому приводит к ошибке 403.
# Ниже эта вьюшка переписаны в "чистом" Django/
# ------------------------------------------------------------------
# # 1. Сначала говорим Django, что это API-вьюшка
# @api_view(["POST"])
# # 2. Затем ПОЛНОСТЬЮ отключаем встроенную аутентификацию
# # (чтобы не искал куки/CSRF)
# @authentication_classes([])
# # 3. Затем разрешаем доступ всем (перебиваем глобальный IsAuthenticated)
# @permission_classes([AllowAny])
# # 4. В самом конце отключаем CSRF на уровне ядра Django
# @csrf_exempt
# def process_payment(request):
#     # Получаем данные из запроса
#     cart_code = request.data.get("cart_code")

#     try:
#         # Ищем корзину ТОЛЬКО по cart_code.
#         # Это сработает и для авторизованных пользователей, и для гостей.
#         cart = Cart.objects.get(cart_code=cart_code)

#     # try:
#     #     # Ищем корзину, которая ПРИНАДЛЕЖИТ юзеру И имеет нужный КОД
#     #     if request.user and request.user.is_authenticated:
#     #         cart = Cart.objects.get(user=request.user, cart_code=cart_code)
#     #     else:
#     #         # Для гостевой оплаты (если вы её разрешаете)
#     #         cart = Cart.objects.get(cart_code=cart_code, user__isnull=True)

#     except Cart.DoesNotExist:
#         return Response({"error": "Cart not found or access denied"}, status=404)

#         # 2. Считаем итоговую сумму на сервере
#     total_amount = sum(item.total_price for item in cart.cartitems.all())
#     # if cart:
#     #     total_amount = sum(item.total_price for item in cart.cartitems.all())

#     if not request.data:
#         return Response({"error": "Empty body"}, status=400)

#     # Данные для CloudPayments API
#     # (!!! поля должны начинаться с Большой буквы - это важно для CP)
#     payload = {
#         # "Amount": float(total_amount),  # Берем честную сумму из БД,
#         "Amount": int(total_amount * 100) / 100,  # Берем честную сумму из БД,
#         # "Amount": request.data.get("amount"),
#         "Currency": request.data.get("currency", "RUB"),
#         "Name": request.data.get("name"),
#         "CardCryptogramPacket": request.data.get("cryptogram"),
#         "InvoiceId": request.data.get("invoiceId"),
#         "Description": request.data.get("description"),
#     }

#     # print("CHECK-payload:", payload)

#     # 3. Делаем запрос на правильный URL
#     url = "https://api.cloudpayments.ru/payments/cards/charge"

#     # Запрос к CloudPayments (используйте свои API Key и Public ID)

#     auth = HTTPBasicAuth(
#         settings.CLOUD_PAYMENTS_PUBLIC_ID, settings.CLOUD_PAYMENTS_API_SECRET_KEY
#     )

#     try:
#         response = requests.post(url, json=payload, auth=auth, timeout=10)
#         # Всегда ставьте таймаут для внешних API
#         print(f"DEBUG: Status {response.status_code}, Content: {response.text}")

#         # Имитируем успех, если получили 401 (нет ключей) или 200 (есть ключи)
#         # В реальном коде заменить на =200
#         if response.status_code in [200, 401]:
#             # if response.status_code == 200: когда реально подписан на CP
#             with transaction.atomic():

#                 # Безопасное получение email, чтобы не упасть в ошибку 500,
#                 # если user анонимен
#                 customer_email = "guest@example.com"

#                 # if request.user and request.user.is_authenticated:
#                 #     customer_email = request.user.email
#                 # elif request.data.get("jsonData"):
#                 # Попробуем достать email изjsonData, который прислал фронтенд

#                 try:
#                     js_data = json.loads(request.data.get("jsonData"))
#                     customer_email = js_data.get("customerReceipt", {}).get(
#                         "email", customer_email
#                     )
#                 except Exception:
#                     pass

#                 # 2. Создаем основной заказ
#                 order = Order.objects.create(
#                     checkout_id=request.data.get("invoiceId", f"INV-{cart.id}"),
#                     amount=total_amount,
#                     currency="RUB",
#                     customer_email=customer_email,
#                     # customer_email=(
#                     #     request.user.email
#                     #     if request.user.is_authenticated
#                     #     else "guest@example.com"
#                     # ),
#                     status="Paid",  # Ставим Paid, так как мы в режиме эмуляции успеха
#                 )

#                 # 3. Переносим товары из корзины в OrderItem
#                 for item in cart.cartitems.all():
#                     OrderItem.objects.create(
#                         order=order, product=item.product, quantity=item.quantity
#                     )

#                 # 4. Удаляем корзину
#                 cart.delete()

#             return Response(
#                 {
#                     "Success": True,
#                     "Message": "Order created (Dev Mode)",
#                     "TransactionId": order.checkout_id,
#                     # "cart_deleted": True,  # Сигнал фронтенду
#                 },
#                 status=200,
#             )

#         return Response(
#             {"Success": False, "Message": "Payment Failed"}, status=response.status_code
#         )

#     except Cart.DoesNotExist:
#         return Response({"error": "Cart not found"}, status=404)
#     except Exception as e:
#         return Response({"error": str(e)}, status=500)


# ======================= proceed with CloudPayments =========================
# -- Альтернативный вариант (на чистом Django), если DRF продолжает блокировать --


# Вспомогательная функция-"хелпер", чтобы заголовки не повторять по несколько раз
def cors_json_response(data, status=200):
    response = JsonResponse(data, status=status)
    response["Access-Control-Allow-Origin"] = settings.BASE_URL_FRONTEND
    response["Access-Control-Allow-Credentials"] = "true"
    return response


# -------------------------------------------------------


@csrf_exempt  # Чистый Django-декоратор, работает без сбоев
def process_payment(request):
    # ОБЯЗАТЕЛЬНО обрабатываем предзапрос OPTIONS от браузера
    if request.method == "OPTIONS":
        response = JsonResponse({"status": "ok"})
        response["Access-Control-Allow-Origin"] = settings.BASE_URL_FRONTEND
        response["Access-Control-Allow-Credentials"] = "true"
        response["Access-Control-Allow-Methods"] = "POST, OPTIONS"
        response["Access-Control-Allow-Headers"] = "Content-Type, X-CSRFToken, Accept"
        return response

    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    # В чистом Django данные берутся из request.body
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    cart_code = data.get("cart_code")

    try:
        cart = Cart.objects.get(cart_code=cart_code)
    except Cart.DoesNotExist:
        return JsonResponse({"error": "Cart not found"}, status=404)

    total_amount = sum(item.total_price for item in cart.cartitems.all())

    # payload = {
    #     "Amount": int(total_amount * 100) / 100,
    #     "Currency": data.get("currency", "RUB"),
    #     "Name": data.get("name"),
    #     "CardCryptogramPacket": data.get("cryptogram"),
    #     "InvoiceId": data.get("invoiceId"),
    #     "Description": data.get("description"),
    # }

    # url = "https://cloudpayments.ru"
    # auth = HTTPBasicAuth(
    #     settings.CLOUD_PAYMENTS_PUBLIC_ID, settings.CLOUD_PAYMENTS_API_SECRET_KEY
    # )

    try:
        # ==================== РЕЖИМ ЭМУЛЯЦИИ ДЛЯ РАЗРАБОТКИ ====================
        # response = requests.post(url, json=payload, auth=auth, timeout=10)

        # if response.status_code == 200:
        # if response.status_code in [200, 401]:  # Режим эмуляции успеха

        # Просто создаем виртуальный успешный статус, как будто шлюз ответил "ОК"
        payment_is_successful = True

        if payment_is_successful:
            # ================================================================

            # Достаем email из переданного фронтендом jsonData
            customer_email = "guest@example.com"
            js_data_str = data.get("jsonData")
            if js_data_str:
                try:
                    js_data = json.loads(js_data_str)
                    customer_email = js_data.get("customerReceipt", {}).get(
                        "email", customer_email
                    )
                except Exception:
                    pass

            with transaction.atomic():

                # Генерируем ID транзакции
                transaction_id = data.get("invoiceId", f"INV-{cart.id}")

                order = Order.objects.create(
                    checkout_id=data.get("invoiceId", f"INV-{cart.id}"),
                    amount=total_amount,
                    currency="RUB",
                    customer_email=customer_email,
                    status="Paid",
                )

                for item in cart.cartitems.all():
                    OrderItem.objects.create(
                        order=order, product=item.product, quantity=item.quantity
                    )

                cart.delete()  # Удаляем корзину из БД

            # ------------ Вместо длинного блока пишем в одну строчку: --------
            return cors_json_response(
                {
                    "Success": True,
                    "Message": "Order created (Dev Mode)",
                    "TransactionId": transaction_id,
                },
                status=200,
            )

            # response = JsonResponse(
            #     {
            #         "Success": True,
            #         "Message": "Order created (Dev Mode)",
            #         "TransactionId": transaction_id,
            #     },
            #     status=200,
            # )

            # # ВРУЧНУЮ ДОБАВЛЯЕМ CORS ДЛЯ WITH_CREDENTIALS:
            # # response["Access-Control-Allow-Origin"] = "http://localhost:5173"
            # response["Access-Control-Allow-Origin"] = settings.BASE_URL_FRONTEND
            # response["Access-Control-Allow-Credentials"] = "true"

            # return response
            # ---------------------------------------------------------------

        # ------------ Вместо длинного блока пишем в одну строчку: --------
        return cors_json_response(
            {"Success": False, "Message": "Payment Failed"}, status=400
        )

        # response = JsonResponse(
        #     {"Success": False, "Message": "Payment Failed"}, status=400
        # )
        # # ВРУЧНУЮ ДОБАВЛЯЕМ CORS ДЛЯ WITH_CREDENTIALS:
        # response["Access-Control-Allow-Origin"] = settings.BASE_URL_FRONTEND
        # response["Access-Control-Allow-Credentials"] = "true"

        # return response
        # ---------------------------------------------------------------

    except Exception as e:
        # ------------ Вместо длинного блока пишем в одну строчку: --------
        return cors_json_response({"error": str(e)}, status=500)

        # response = JsonResponse({"error": str(e)}, status=500)
        # # ВРУЧНУЮ ДОБАВЛЯЕМ CORS ДЛЯ WITH_CREDENTIALS:
        # response["Access-Control-Allow-Origin"] = settings.BASE_URL_FRONTEND
        # response["Access-Control-Allow-Credentials"] = "true"

        # return response


# -----------------------------------------------------------------


@api_view(["POST"])
def post3ds(request):
    transaction_id = request.data.get("MD")  # ID транзакции от банка
    pa_res = request.data.get("PaRes")  # Результат проверки СМС

    # В реальности здесь идет запрос к CloudPayments:
    # requests.post(".../payments/cards/post3ds", data={"TransactionId": transaction_id, "PaRes": pa_res})

    # Эмулируем успех (как бы ответ с сервера):
    try:
        if transaction_id & pa_res:
            with transaction.atomic():

                try:
                    cart = Cart.objects.get(user=request.user)
                except Cart.DoesNotExist:
                    return Response({"error": "Cart not found"}, status=404)

                    # 2. Считаем итоговую сумму на сервере
                total_amount = sum(item.total_price for item in cart.cartitems.all())

                order = Order.objects.create(
                    checkout_id=request.data.get("invoiceId", f"INV-{cart.id}"),
                    amount=total_amount,
                    currency="RUB",
                    customer_email=(
                        request.user.email
                        if request.user.is_authenticated
                        else "guest@example.com"
                    ),
                    status="Paid",
                )

                for item in cart.cartitems.all():
                    OrderItem.objects.create(
                        order=order, product=item.product, quantity=item.quantity
                    )

                # 4. Удаляем корзину
                cart.delete()

            return Response(
                {
                    "Success": True,
                    "Message": "Order created (Dev Mode)",
                    "TransactionId": order.checkout_id,
                },
                status=200,
            )

        # После успеха нужно перенаправить пользователя обратно на фронтенд
        # Т.к. это POST от банка, мы возвращаем HTML с редиректом
        return HttpResponse(f"""
            <html>
                <body onload="window.parent.postMessage('3ds-success', '*');">
                    Redirecting...
                </body>
            </html>
        """)
    except Exception as e:
        return HttpResponse(
            f'<html><body onload=\'window.parent.postMessage("3ds-fail", "*");\'>Error</body></html>'
        )


@api_view(["GET"])
@permission_classes([AllowAny])  # Тарифы должны видеть все
def delivery_options(request):
    options = DeliveryOption.objects.filter(is_active=True)
    serializer = DeliveryOptionSerializer(options, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([AllowAny])  # Курсы должны видеть даже неавторизованные гости
def global_currency_rates(request):
    # Локальный импорт решает проблему инициализации раз и навсегда!
    # from api.utils.currency import get_actual_rates

    rates = get_actual_rates()
    # Возвращает структуру типа: {"USD": 90.5200, "EUR": 98.1500}
    return Response(rates)
