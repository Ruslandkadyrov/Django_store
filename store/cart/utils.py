from cart.models import Cart


def get_user_carts(request):
    if request.user.is_authenticated:
        return Cart.objects.filter(user=request.user).select_related('product')
    if not request.session.session_key:
        request.session.create()
    return Cart.objects.filter(session_key=request.session.session_key).select_related('product')


def merge_session_carts(session_key, user):
    """Переносит корзину из сессии в корзину пользователя после входа."""
    if not session_key:
        return

    anonymous_carts = Cart.objects.filter(
        session_key=session_key, user__isnull=True
    )
    for anonymous_cart in anonymous_carts:
        user_cart = Cart.objects.filter(
            user=user,
            product=anonymous_cart.product,
            size=anonymous_cart.size,
        ).first()
        if user_cart:
            user_cart.quantity += anonymous_cart.quantity
            user_cart.save(update_fields=['quantity'])
            anonymous_cart.delete()
        else:
            anonymous_cart.user = user
            anonymous_cart.save(update_fields=['user'])
