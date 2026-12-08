from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

from cart.models import Cart
from cart.utils import get_user_carts
from myapp.models import Product, ProductSizeQty, Size


def _parse_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _cart_error(message, status=400):
    return JsonResponse({"message": message}, status=status)


@require_POST
def cart_add(request):
    product_id = _parse_int(request.POST.get("product_id"))
    size_id = _parse_int(request.POST.get("size_id"))
    if product_id is None or size_id is None:
        return _cart_error("Некорректный товар или размер")

    product = Product.objects.filter(id=product_id).first()
    size = Size.objects.filter(id=size_id).first()
    if not product or not size:
        return _cart_error("Товар или размер не найден")

    stock = (
        ProductSizeQty.objects.filter(product=product, size=size)
        .values_list("quantity", flat=True)
        .first()
    )
    if not stock:
        return _cart_error("Товара нет в наличии")

    # get_user_carts() создаёт сессию для анонимного пользователя,
    # поэтому session_key уже будет заполнен при создании Cart.
    user_carts = get_user_carts(request)
    cart = user_carts.filter(product=product, size=size).first()

    if cart is None:
        lookup = {"product": product, "size": size}
        if request.user.is_authenticated:
            lookup["user"] = request.user
        else:
            lookup["session_key"] = request.session.session_key
        # get_or_create защищает от гонки двух одновременных запросов.
        cart, _ = Cart.objects.get_or_create(
            defaults={"quantity": 0}, **lookup
        )

    if cart.quantity >= stock:
        return _cart_error("Недостаточно товара на складе")

    cart.quantity += 1
    cart.save(update_fields=["quantity"])

    user_cart = get_user_carts(request)
    cart_items_html = render_to_string(
        "cart/includes/included_cart.html", {"carts": user_cart}, request=request
    )
    response_data = {
        "message": "Товар добавлен в корзину",
        "cart_items_html": cart_items_html,
    }
    return JsonResponse(response_data)


@require_POST
def cart_change(request):
    cart_id = _parse_int(request.POST.get("cart_id"))
    quantity = _parse_int(request.POST.get("quantity"))
    if cart_id is None or quantity is None:
        return _cart_error("Некорректное количество")
    if quantity < 1:
        return _cart_error("Количество должно быть больше нуля")

    cart = get_object_or_404(get_user_carts(request), id=cart_id)
    stock = (
        ProductSizeQty.objects.filter(product=cart.product, size=cart.size)
        .values_list("quantity", flat=True)
        .first()
    )
    if not stock or quantity > stock:
        return _cart_error("Недостаточно товара на складе")

    cart.quantity = quantity
    cart.save(update_fields=["quantity"])

    user_cart = get_user_carts(request)
    cart_items_html = render_to_string(
        "cart/includes/included_cart.html", {"carts": user_cart}, request=request
    )
    response_data = {
        "message": "Количество изменено",
        "cart_items_html": cart_items_html,
        "quantity": cart.quantity,
    }
    return JsonResponse(response_data)


@require_POST
def cart_remove(request):
    cart_id = _parse_int(request.POST.get("cart_id"))
    if cart_id is None:
        return _cart_error("Некорректная корзина")

    cart = get_object_or_404(get_user_carts(request), id=cart_id)
    quantity = cart.quantity
    cart.delete()

    user_cart = get_user_carts(request)
    cart_items_html = render_to_string(
        "cart/includes/included_cart.html", {"carts": user_cart}, request=request
    )
    response_data = {
        "message": "Товар удален",
        "cart_items_html": cart_items_html,
        "quantity_deleted": quantity,
    }
    return JsonResponse(response_data)
