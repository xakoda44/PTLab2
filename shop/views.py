from urllib.parse import urlencode

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST, require_safe
from django.views.generic.edit import CreateView

from .cart import Cart
from .forms import CartQuantityForm, PurchaseForm
from .models import Product, Purchase


@require_safe
def index(request):
    category = request.GET.get("category", "")
    query = request.GET.get("q", "").strip()[:100]
    products = Product.objects.order_by("pk")
    if category in Product.Category.values:
        products = products.filter(category=category)
    else:
        category = ""
    if query:
        # Keep Cyrillic search case-insensitive on both PostgreSQL and SQLite.
        needle = query.casefold()
        products = [
            product for product in products
            if needle in product.name.casefold()
            or needle in product.description.casefold()
        ]

    category_links = []
    for value, label in [("", "Все товары"), *Product.Category.choices]:
        params = {"q": query} if query else {}
        if value:
            params["category"] = value
        category_links.append((value, label, urlencode(params)))
    return render(request, "shop/index.html", {
        "products": products,
        "categories": category_links,
        "active_category": category,
        "query": query,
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
    params = {
        key: request.POST[key][:100] for key in ("category", "q")
        if request.POST.get(key)
    }
    catalog_url = reverse("index")
    return redirect(f"{catalog_url}?{urlencode(params)}" if params else catalog_url)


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
