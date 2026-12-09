from django.utils import timezone
from django.db import models
import uuid
from django.db.models.signals import post_save, pre_delete, post_delete
from django.dispatch import receiver


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    slug = models.SlugField(null=True, unique=True, default=uuid.uuid4, verbose_name='Слаг')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


class Subcategory(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, default=1, verbose_name='Категория'
    )
    slug = models.SlugField(null=True, unique=True, default=uuid.uuid4, verbose_name='Слаг')

    class Meta:
        verbose_name = 'Подкатегория'
        verbose_name_plural = 'Подкатегории'
        ordering = ['name']

    def __str__(self):
        return self.name


class Size(models.Model):
    size = models.CharField(max_length=10, verbose_name='Размер')
    slug = models.SlugField(null=True, unique=True, default=uuid.uuid4, verbose_name='Слаг')

    class Meta:
        verbose_name = 'Размер'
        verbose_name_plural = 'Размеры'
        ordering = ['size']

    def __str__(self):
        return self.size


class Product(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    price = models.IntegerField(verbose_name='Цена, ₽')
    description = models.CharField(max_length=200, verbose_name='Описание')
    image = models.ImageField(blank=True, upload_to='images', verbose_name='Изображение')
    subcategory = models.ForeignKey(
        Subcategory, on_delete=models.CASCADE, default=1, verbose_name='Подкатегория'
    )
    sizes = models.ManyToManyField(Size, verbose_name='Размеры')
    add_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        ordering = ['-add_date']
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'

    def __str__(self) -> str:
        return self.name


class ProductSizeQty(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='product_size_qty',
        verbose_name='Товар',
    )
    size = models.ForeignKey(Size, on_delete=models.CASCADE, verbose_name='Размер')
    quantity = models.PositiveIntegerField(default=0, verbose_name='Количество')
    slug = models.SlugField(null=True, default=uuid.uuid4, verbose_name='Слаг')

    class Meta:
        verbose_name = 'Остаток по размеру'
        verbose_name_plural = 'Остатки по размерам'
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'size'],
                name='unique_product_size_qty',
            ),
        ]

    def __str__(self):
        return f'{self.product} — {self.size} ({self.quantity} шт.)'


@receiver(post_save, sender=ProductSizeQty)
def add_sizes_to_product(sender, instance, created, **kwargs):
    if created:
        product = instance.product
        size = instance.size
        product.sizes.add(size)


@receiver(pre_delete, sender=ProductSizeQty)
def remove_sizes_from_product(sender, instance, **kwargs):
    product = instance.product
    size = instance.size
    product.sizes.remove(size)


@receiver(post_delete, sender=ProductSizeQty)
def remove_unused_sizes(sender, instance, **kwargs):
    size = instance.size
    if not ProductSizeQty.objects.filter(size=size).exists() and not Product.objects.filter(sizes=size).exists():
        size.delete()
