from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.forms import ValidationError
from django.shortcuts import redirect, render

from cart.models import Cart

from orders.forms import CreateOrderForm
from orders.models import Order, OrderItem
from cart.utils import get_user_carts


@login_required
def create_order(request):
    user_cart = get_user_carts(request)
    if request.method == 'POST':
        form = CreateOrderForm(data=request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = request.user
                    # Блокируем корзину, чтобы двойная отправка формы
                    # не создала два одинаковых заказа.
                    cart_items = (
                        Cart.objects.filter(user=user)
                        .select_for_update()
                        .order_by('product_id', 'size_id')
                    )
                    if cart_items.exists():
                        # Создать заказ
                        order = Order.objects.create(
                            user=user,
                            phone_number=form.cleaned_data['phone_number'],
                            delivery_address=form.cleaned_data['delivery_address'],
                            payment_on_get=form.cleaned_data['payment_on_get'],
                        )
                        # Создать заказанные товары
                        for cart_item in cart_items:
                            product = cart_item.product
                            name = cart_item.product.name
                            price = cart_item.product.price
                            quantity = cart_item.quantity
                            size = cart_item.size
                            product_size_qty = (
                                product.product_size_qty.select_for_update()
                                .filter(size=size)
                                .first()
                            )
                            if product_size_qty is None:
                                raise ValidationError(
                                    f'Невозможно найти товар с размером {size}'
                                )

                            size_qty = product_size_qty.quantity
                            if size_qty < quantity:
                                raise ValidationError(
                                    f'Недостаточное количество товара {name} '
                                    f'на складе. В наличии - {size_qty}'
                                )

                            OrderItem.objects.create(
                                order=order,
                                product=product,
                                name=name,
                                price=price,
                                quantity=quantity,
                                size=size,
                            )
                            size_qty -= quantity
                            product_size_qty.quantity = size_qty
                            product_size_qty.save(update_fields=['quantity'])
                            if size_qty == 0:
                                product_size_qty.delete()


                        # Очистить корзину пользователя после создания заказа
                        cart_items.delete()

                        messages.success(request, 'Заказ оформлен!')
                        return redirect('users:users_cart')

                    messages.warning(request, 'Ваша корзина пуста')
                    return redirect('users:users_cart')
            except ValidationError as e:
                messages.error(request, '; '.join(e.messages))
                return redirect('orders:create_order')
    else:
        initial = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'phone_number': request.user.contact_number,
            }

        form = CreateOrderForm(initial=initial)

    context = {
        'form': form,
        'orders': True,
        'carts': user_cart,
    }
    return render(request, 'orders/create_order.html', context=context)