from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import ReadOnlyPasswordHashField
from django.core.exceptions import ValidationError

from .models import CustomUser, Favorite


class CustomUserChangeForm(forms.ModelForm):
    password = ReadOnlyPasswordHashField(
        label='Пароль',
        help_text=(
            'Пароли хранятся в зашифрованном виде. '
            'Чтобы изменить пароль, воспользуйтесь '
            '<a href="../password/">этой формой</a>.'
        ),
    )

    class Meta:
        model = CustomUser
        fields = '__all__'


class CustomUserCreationForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput,
        help_text='Не короче 8 символов.',
    )
    password2 = forms.CharField(
        label='Повторите пароль',
        widget=forms.PasswordInput,
    )

    class Meta:
        model = CustomUser
        fields = ('contact_number', 'first_name', 'last_name', 'username')

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('Пароли не совпадают.')
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm

    list_display = (
        'contact_number',
        'first_name',
        'last_name',
        'is_staff',
        'is_active',
        'date_joined',
    )
    list_filter = ('is_staff', 'is_active', 'is_superuser', 'date_joined')
    search_fields = ('contact_number', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    list_per_page = 50
    readonly_fields = ('last_login', 'date_joined')

    fieldsets = (
        (None, {'fields': ('contact_number', 'password')}),
        ('Личные данные', {'fields': ('first_name', 'last_name', 'username')}),
        (
            'Права доступа',
            {
                'fields': (
                    'is_active',
                    'is_staff',
                    'is_superuser',
                    'groups',
                    'user_permissions',
                )
            },
        ),
        ('Служебное', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': (
                    'contact_number',
                    'first_name',
                    'last_name',
                    'username',
                    'password1',
                    'password2',
                ),
            },
        ),
    )

    filter_horizontal = ('groups', 'user_permissions')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'product',
        'user',
        'session_key',
        'created_timestamp',
    )
    list_filter = ('created_timestamp',)
    search_fields = (
        'product__name',
        'user__contact_number',
        'user__first_name',
        'user__last_name',
    )
    readonly_fields = ('created_timestamp',)
    list_per_page = 50
