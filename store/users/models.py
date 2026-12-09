from django.db import models
from django.contrib.auth.models import AbstractUser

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
