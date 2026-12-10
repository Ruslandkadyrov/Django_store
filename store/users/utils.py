from .models import Favorite


def get_user_favorites(request):
    """Возвращает избранное авторизованного пользователя или гостя."""
    if request.user.is_authenticated:
        return Favorite.objects.filter(user=request.user).select_related('product')
    if not request.session.session_key:
        request.session.create()
    return Favorite.objects.filter(
        session_key=request.session.session_key, user__isnull=True
    ).select_related('product')


def merge_session_favorites(session_key, user):
    """Переносит избранное из сессии в аккаунт после входа."""
    if not session_key:
        return

    anonymous_favorites = Favorite.objects.filter(
        session_key=session_key, user__isnull=True
    )
    for favorite in anonymous_favorites:
        user_favorite = Favorite.objects.filter(
            user=user, product=favorite.product
        ).first()
        if user_favorite:
            favorite.delete()
        else:
            favorite.user = user
            favorite.session_key = None
            favorite.save(update_fields=['user', 'session_key'])
