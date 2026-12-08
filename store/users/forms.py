from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser
from django import forms


class NewUserForm(UserCreationForm):
    first_name = forms.CharField(required=True, max_length=150)
    last_name = forms.CharField(required=True, max_length=150)
    contact_number = forms.CharField(required=True, max_length=11)
    password1 = forms.CharField(
        required=True,
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    password2 = forms.CharField(
        required=True,
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    class Meta:
        model = CustomUser
        fields = (
            'first_name',
            'last_name',
            'contact_number',
            'password1',
            'password2'
        )

    def clean_contact_number(self):
        contact_number = self.cleaned_data["contact_number"]
        if not contact_number.isdigit() or len(contact_number) != 11:
            raise forms.ValidationError(
                "Номер телефона должен состоять из 11 цифр"
            )
        return contact_number


class ProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("first_name", "last_name", "contact_number")
        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "class": "checkout_input checkout_input_50",
                    "placeholder": "Имя",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "checkout_input checkout_input_50",
                    "placeholder": "Фамилия",
                }
            ),
            "contact_number": forms.TextInput(
                attrs={
                    "class": "checkout_input",
                    "placeholder": "Номер телефона (8ХХХХХХХХХХ)",
                }
            ),
        }

    def clean_contact_number(self):
        contact_number = self.cleaned_data["contact_number"]
        if not contact_number.isdigit() or len(contact_number) != 11:
            raise forms.ValidationError(
                "Номер телефона должен состоять из 11 цифр"
            )
        if (
            CustomUser.objects.exclude(pk=self.instance.pk)
            .filter(contact_number=contact_number)
            .exists()
        ):
            raise forms.ValidationError(
                "Пользователь с таким номером телефона уже существует"
            )
        return contact_number


class UserLoginForm(AuthenticationForm):

    class Meta:
        model = CustomUser
        fields = ['contact_number', 'password']

    contact_number = forms.CharField(max_length=11)
    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )
    username = forms.CharField(required=False)
