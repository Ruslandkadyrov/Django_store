from django import forms

from .models import Product


class ProductUpdateForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ("name", "price", "description", "image")
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "review_form_input", "placeholder": "Название"}
            ),
            "price": forms.NumberInput(
                attrs={"class": "review_form_input", "placeholder": "Цена", "min": 0}
            ),
            "description": forms.Textarea(
                attrs={"class": "review_form_text", "placeholder": "Описание продукта"}
            ),
            "image": forms.ClearableFileInput(
                attrs={"class": "review_form_input", "accept": "image/*"}
            ),
        }

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price < 0:
            raise forms.ValidationError("Цена не может быть отрицательной")
        return price
