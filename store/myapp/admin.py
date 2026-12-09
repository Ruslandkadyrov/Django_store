from django.contrib import admin
from django.utils.html import format_html

from .models import Product, ProductSizeQty, Size, Category, Subcategory


class ProductSizeQtyInline(admin.TabularInline):
    model = ProductSizeQty
    fields = ('size', 'quantity')
    autocomplete_fields = ('size',)
    extra = 1
    verbose_name = 'Остаток по размеру'
    verbose_name_plural = 'Остатки по размерам'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'price',
        'image_show',
        'subcategory',
        'sizes_and_quantities',
        'add_date',
    )
    list_editable = ('price',)
    list_display_links = ('name',)
    list_filter = ('subcategory__category', 'subcategory')
    search_fields = ('name', 'description')
    list_select_related = ('subcategory',)
    date_hierarchy = 'add_date'
    autocomplete_fields = ('subcategory',)
    exclude = ('sizes',)
    inlines = (ProductSizeQtyInline,)
    list_per_page = 25
    save_on_top = True

    @admin.display(description='Фото')
    def image_show(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:48px;border-radius:4px;" />',
                obj.image.url,
            )
        return '—'

    @admin.display(description='Размеры / остатки')
    def sizes_and_quantities(self, obj):
        items = [
            f'{item.size}: {item.quantity} шт.'
            for item in obj.product_size_qty.all()
        ]
        return '; '.join(items) if items else '—'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    exclude = ('slug',)
    list_per_page = 25


@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)
    list_select_related = ('category',)
    exclude = ('slug',)
    list_per_page = 25


@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display = ('size',)
    search_fields = ('size',)
    exclude = ('slug',)
    list_per_page = 25


@admin.register(ProductSizeQty)
class ProductSizeQtyAdmin(admin.ModelAdmin):
    list_display = ('product', 'size', 'quantity')
    list_filter = ('size',)
    search_fields = ('product__name',)
    list_select_related = ('product', 'size')
    autocomplete_fields = ('product', 'size')
    exclude = ('slug',)
    list_per_page = 50
