from .models import Favorite


def favorites(request):
    """Отдаёт id избранных товаров и их количество для шапки и карточек."""
    if request.user.is_authenticated:
        favorites_qs = Favorite.objects.filter(user=request.user)
    elif request.session.session_key:
        favorites_qs = Favorite.objects.filter(
            session_key=request.session.session_key, user__isnull=True
        )
    else:
        return {'favorite_ids': set(), 'favorites_count': 0}

    favorite_ids = set(
        favorites_qs.values_list('product_id', flat=True)
    )
    return {
        'favorite_ids': favorite_ids,
        'favorites_count': len(favorite_ids),
    }
