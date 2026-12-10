from django import forms

from .cart import Cart
from .models import Purchase


class CartQuantityForm(forms.Form):
    quantity = forms.IntegerField(min_value=0, max_value=Cart.MAX_QUANTITY)


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ["person", "address"]
        labels = {"person": "Имя", "address": "Адрес доставки"}
