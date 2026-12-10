from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST, require_safe
from django.views.generic.edit import CreateView

from .cart import Cart
from .forms import CartQuantityForm, PurchaseForm
from .models import Product, Purchase


@require_safe
def index(request):
    return render(request, "shop/index.html", {
        "products": Product.objects.order_by("pk"),
    })


@require_safe
def cart_detail(request):
    return render(request, "shop/cart.html")


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    if Cart(request.session).add(product.pk):
        messages.success(request, f"В корзине: {product.name}")
    else:
        messages.error(request, "В корзине уже 999 экземпляров этого товара.")
    return redirect("/#catalog")


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    form = CartQuantityForm(request.POST)
    if form.is_valid():
        Cart(request.session).set_quantity(
            product.pk, form.cleaned_data["quantity"]
        )
    else:
        messages.error(request, "Укажите целое количество от 0 до 999.")
    return redirect("cart_detail")


class PurchaseCreate(CreateView):
    model = Purchase
    form_class = PurchaseForm
    success_url = reverse_lazy("purchase_complete")

    def dispatch(self, request, *args, **kwargs):
        self.product = get_object_or_404(Product, pk=kwargs["product_id"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return super().get_context_data(product=self.product, **kwargs)

    def form_valid(self, form):
        form.instance.product = self.product
        return super().form_valid(form)
