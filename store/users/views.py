from django.shortcuts import render, redirect
from django.contrib import auth, messages
from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.http import JsonResponse
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.views import LogoutView
from django.views.decorators.http import require_POST

from cart.utils import merge_session_carts
from myapp.models import Product
from orders.models import Order, OrderItem
from .forms import NewUserForm, ProfileForm, UserLoginForm
from .models import Favorite
from .utils import get_user_favorites, merge_session_favorites


def register(request):
    if request.method == 'POST':
        form = NewUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            session_key = request.session.session_key
            auth.login(request, user)
            merge_session_carts(session_key, user)
            merge_session_favorites(session_key, user)
            messages.success(request, f"{user.first_name}, Вы зарегистрировались")
            return redirect("myapp:index")
    else:
        form = NewUserForm()
    context = {'form': form}
    return render(request, 'users/checkout.html', context)


@login_required
def profile(request):
    user = request.user
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль успешно обновлён")
            return redirect('users:profile')
    else:
        form = ProfileForm(instance=user)
    orders = Order.objects.filter(user=request.user).prefetch_related(
                Prefetch(
                    "orderitem_set",
                    queryset=OrderItem.objects.select_related("product"),
                )
            ).order_by("-id")
    context = {
        'user': user,
        'orders': orders,
        'form': form,
    }
    return render(request, 'users/profile.html', context)


def users_cart(request):
    return render(request, 'users/cart.html')


def favorites(request):
    user_favorites = get_user_favorites(request)
    items = [favorite.product for favorite in user_favorites]
    context = {
        'items': items,
        'favorites_count': len(items),
        'title': 'Избранное — Wish',
    }
    return render(request, 'users/favorites.html', context)


@require_POST
def favorite_toggle(request):
    try:
        product_id = int(request.POST.get('product_id', ''))
    except (TypeError, ValueError):
        return JsonResponse(
            {'status': 'error', 'message': 'Некорректный товар'},
            status=400,
        )

    product = Product.objects.filter(id=product_id).first()
    if product is None:
        return JsonResponse(
            {'status': 'error', 'message': 'Товар не найден'},
            status=404,
        )

    if request.user.is_authenticated:
        lookup = {'user': request.user, 'product': product}
    else:
        if not request.session.session_key:
            request.session.create()
        lookup = {'session_key': request.session.session_key, 'product': product}

    favorite, created = Favorite.objects.get_or_create(**lookup)
    if created:
        status = 'added'
        message = 'Товар добавлен в избранное'
    else:
        favorite.delete()
        status = 'removed'
        message = 'Товар удалён из избранного'

    if request.user.is_authenticated:
        favorites_count = Favorite.objects.filter(user=request.user).count()
    else:
        favorites_count = Favorite.objects.filter(
            session_key=request.session.session_key, user__isnull=True
        ).count()

    return JsonResponse({
        'status': status,
        'message': message,
        'favorites_count': favorites_count,
        'product_id': product.id,
    })


def login(request):
    next_url = request.POST.get('next') or request.GET.get('next') or ''
    if request.method == 'POST':
        form_data = request.POST.copy()
        form_data['username'] = form_data.get('contact_number', '')  # Копируем значение из contact_number в username
        form = UserLoginForm(data=form_data)  # Передаем скорректированные данные в форму
        if form.is_valid():
            contact_number = request.POST.get('contact_number', '')
            password = request.POST.get('password', '')
            user = auth.authenticate(request=request, contact_number=contact_number, password=password)

            session_key = request.session.session_key

            if user:
                auth.login(request, user)
                merge_session_carts(session_key, user)
                merge_session_favorites(session_key, user)
                messages.success(request, f"{contact_number}, Вы вошли в аккаунт")

                if (
                    next_url
                    and next_url != reverse('users:logout')
                    and url_has_allowed_host_and_scheme(
                        next_url,
                        allowed_hosts={request.get_host()},
                        require_https=request.is_secure(),
                    )
                ):
                    return redirect(next_url)

                return redirect('myapp:index')
    else:
        form = UserLoginForm()

    context = {
        'title': 'Home - Авторизация',
        'form': form,
        'next': next_url,
    }
    return render(request, 'users/login.html', context)


class CustomLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        messages.success(self.request, "Вы успешно вышли из системы.")
        return super().dispatch(request, *args, **kwargs)
