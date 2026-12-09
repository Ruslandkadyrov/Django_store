from django.contrib import admin

from cart.models import Cart


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = (
        'user_display',
        'product_display',
        'product_size',
        'quantity',
        'created_timestamp',
    )
    list_filter = ('created_timestamp', 'size')
    search_fields = ('user__contact_number', 'user__first_name', 'product__name')
    list_select_related = ('user', 'product', 'size')
    date_hierarchy = 'created_timestamp'
    list_per_page = 50

    @admin.display(description='Пользователь', ordering='user')
    def user_display(self, obj):
        if obj.user:
            return str(obj.user)
        return 'Анонимный пользователь'

    @admin.display(description='Товар', ordering='product__name')
    def product_display(self, obj):
        return obj.product.name

    @admin.display(description='Размер', ordering='size')
    def product_size(self, obj):
        return str(obj.size)
