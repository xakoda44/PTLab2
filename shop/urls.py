from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:product_id>/", views.cart_update, name="cart_update"),
    path("buy/<int:product_id>/", views.PurchaseCreate.as_view(), name="buy"),
    path(
        "buy/done/",
        TemplateView.as_view(template_name="shop/purchase_complete.html"),
        name="purchase_complete",
    ),
]
