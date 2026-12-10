from django.db import models
from django.contrib.auth.models import AbstractUser

from myapp.models import Product
from .manager import UserManager


class CustomUser(AbstractUser):
    contact_number = models.CharField(
        max_length=11, unique=True, verbose_name='Номер телефона'
    )
    email = None
    username = models.CharField(
        max_length=11, null=True, blank=True, unique=False, verbose_name='Логин'
    )

    USERNAME_FIELD = 'contact_number'
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-date_joined']

    def __str__(self):
        full_name = f'{self.first_name} {self.last_name}'.strip()
        return full_name or self.contact_number


class Favorite(models.Model):
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='favorites',
        verbose_name='Пользователь',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name='Товар',
    )
    session_key = models.CharField(
        max_length=32, null=True, blank=True, verbose_name='Ключ сессии'
    )
    created_timestamp = models.DateTimeField(
        auto_now_add=True, verbose_name='Дата добавления'
    )

    class Meta:
        db_table = 'favorite'
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        ordering = ['-created_timestamp']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'product'],
                condition=models.Q(user__isnull=False),
                name='unique_favorite_user_product',
            ),
            models.UniqueConstraint(
                fields=['session_key', 'product'],
                condition=models.Q(
                    user__isnull=True, session_key__isnull=False
                ),
                name='unique_favorite_session_product',
            ),
        ]

    def __str__(self):
        owner = str(self.user) if self.user else 'Гость'
        return f'Избранное {owner} | Товар {self.product.name}'
