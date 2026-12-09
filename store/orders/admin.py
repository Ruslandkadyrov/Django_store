from django.contrib import admin

from orders.models import Order, OrderItem


class OrderItemTabularInline(admin.TabularInline):
    model = OrderItem
    fields = ('product', 'name', 'price', 'quantity', 'size', 'total_display')
    readonly_fields = ('total_display',)
    autocomplete_fields = ('product',)
    extra = 0
    verbose_name = 'Позиция заказа'
    verbose_name_plural = 'Позиции заказа'

    @admin.display(description='Сумма, ₽')
    def total_display(self, obj):
        if obj.pk:
            return obj.products_price()
        return '—'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'phone_number',
        'status',
        'payment_on_get',
        'is_paid',
        'total_display',
        'created_timestamp',
    )
    list_display_links = ('id',)
    list_editable = ('status', 'is_paid')
    list_filter = ('status', 'payment_on_get', 'is_paid')
    search_fields = (
        'id',
        'phone_number',
        'user__contact_number',
        'user__first_name',
        'user__last_name',
    )
    list_select_related = ('user',)
    date_hierarchy = 'created_timestamp'
    readonly_fields = ('created_timestamp',)
    inlines = (OrderItemTabularInline,)
    list_per_page = 25
    save_on_top = True

    fieldsets = (
        (
            'Клиент',
            {'fields': ('user', 'phone_number', 'delivery_address')},
        ),
        (
            'Оплата и статус',
            {'fields': ('status', 'payment_on_get', 'is_paid')},
        ),
        ('Служебное', {'fields': ('created_timestamp',)}),
    )

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related('user')
            .prefetch_related('orderitem_set')
        )

    @admin.display(description='Сумма, ₽')
    def total_display(self, obj):
        return sum(item.products_price() for item in obj.orderitem_set.all())


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        'order',
        'product',
        'name',
        'price',
        'quantity',
        'size',
        'total_display',
        'created_timestamp',
    )
    list_filter = ('size', 'created_timestamp')
    search_fields = ('order__id', 'product__name', 'name', 'size')
    list_select_related = ('order', 'product')
    date_hierarchy = 'created_timestamp'
    list_per_page = 50

    @admin.display(description='Сумма, ₽')
    def total_display(self, obj):
        return obj.products_price()
