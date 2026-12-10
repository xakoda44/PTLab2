from django.test import Client, TestCase
from django.urls import reverse

from shop.cart import Cart
from shop.models import Product


class CartTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.wine = Product.objects.create(name="Вино", price=750)
        cls.cider = Product.objects.create(name="Сидр", price=300)

    def add(self, product, client=None):
        client = client or self.client
        return client.post(reverse("cart_add", args=[product.pk]))

    def update(self, product, quantity):
        return self.client.post(
            reverse("cart_update", args=[product.pk]), {"quantity": quantity}
        )

    def cart(self):
        return self.client.get(reverse("cart_detail"))

    def test_empty_cart(self):
        response = self.cart()
        self.assertContains(response, "Корзина пока пуста")
        self.assertEqual(response.context["cart"].quantity, 0)
        self.assertEqual(response.context["cart"].total, 0)

    def test_same_item_can_be_added_more_than_once(self):
        self.assertEqual(self.add(self.wine).status_code, 302)
        self.add(self.wine)
        self.add(self.cider)
        response = self.cart()
        cart = response.context["cart"]
        self.assertEqual([(line.product, line.quantity) for line in cart.lines], [
            (self.wine, 2),
            (self.cider, 1),
        ])
        self.assertEqual(cart.quantity, 3)
        self.assertEqual(cart.total, 1800)
        self.assertContains(response, 'class="cart-count">3</span>')
        self.assertContains(response, "1800 ₽")
        self.assertContains(self.client.get("/"), 'class="cart-count">3</span>')

    def test_update_and_remove(self):
        self.add(self.wine)
        self.update(self.wine, 5)
        self.assertEqual(self.cart().context["cart"].quantity, 5)
        self.update(self.wine, 0)
        self.assertContains(self.cart(), "Корзина пока пуста")

    def test_invalid_quantity_keeps_existing_items(self):
        self.add(self.wine)
        for quantity in (-1, 1000, "2.5", "bad", ""):
            with self.subTest(quantity=quantity):
                self.update(self.wine, quantity)
                response = self.cart()
                self.assertEqual(response.context["cart"].quantity, 1)
                self.assertContains(response, "Укажите целое количество")

    def test_increment_over_limit_preserves_quantity(self):
        self.update(self.wine, Cart.MAX_QUANTITY)
        self.add(self.wine)
        response = self.cart()
        self.assertEqual(response.context["cart"].quantity, Cart.MAX_QUANTITY)
        self.assertContains(response, "В корзине уже 999 экземпляров")

    def test_carts_are_isolated_by_session(self):
        self.add(self.wine)
        other_client = Client()
        self.assertContains(other_client.get(reverse("cart_detail")), "Корзина пока пуста")
        self.add(self.cider, other_client)
        self.assertEqual(self.cart().context["cart"].lines[0].product, self.wine)

    def test_cart_ignores_deleted_products(self):
        self.add(self.wine)
        self.add(self.cider)
        self.wine.delete()
        cart = self.cart().context["cart"]
        self.assertEqual(cart.quantity, 1)
        self.assertEqual(cart.total, 300)

    def test_mutations_require_post(self):
        for route in ("cart_add", "cart_update"):
            with self.subTest(route=route):
                response = self.client.get(reverse(route, args=[self.wine.pk]))
                self.assertEqual(response.status_code, 405)

    def test_mutations_require_valid_product(self):
        for route in ("cart_add", "cart_update"):
            with self.subTest(route=route):
                response = self.client.post(reverse(route, args=[99999]))
                self.assertEqual(response.status_code, 404)

    def test_mutations_require_csrf_token(self):
        response = self.add(self.wine, Client(enforce_csrf_checks=True))
        self.assertEqual(response.status_code, 403)
