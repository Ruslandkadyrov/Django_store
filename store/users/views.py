from django.shortcuts import render, redirect
from django.contrib import auth, messages
from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.views import LogoutView

from cart.utils import merge_session_carts
from orders.models import Order, OrderItem
from .forms import NewUserForm, ProfileForm, UserLoginForm


def register(request):
    if request.method == 'POST':
        form = NewUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            session_key = request.session.session_key
            auth.login(request, user)
            merge_session_carts(session_key, user)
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
