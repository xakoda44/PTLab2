from django.test import TestCase
from django.urls import reverse

from shop.models import Product, Purchase


class CatalogTests(TestCase):
    fixtures = ["products.yaml"]

    def test_catalog_lists_fixture_products(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Красный купаж")
        self.assertContains(response, "Выдержанный виски")
        self.assertEqual(len(response.context["products"]), 6)

    def test_category_filters_catalog(self):
        response = self.client.get(reverse("index"), {"category": "spirits"})
        self.assertEqual(len(response.context["products"]), 2)
        self.assertContains(response, "Выдержанный виски")
        self.assertNotContains(response, "Красный купаж")

    def test_search_is_case_insensitive_for_cyrillic(self):
        response = self.client.get(reverse("index"), {"q": "КУПАЖ"})
        self.assertEqual([p.pk for p in response.context["products"]], [1])
        self.assertContains(response, "Красный купаж")

    def test_cart_add_preserves_catalog_filter(self):
        response = self.client.post(
            reverse("cart_add", args=[1]), {"category": "wine", "q": "Купаж"}
        )
        self.assertRedirects(
            response, "/?category=wine&q=%D0%9A%D1%83%D0%BF%D0%B0%D0%B6"
        )


class PurchaseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.wine = Product.objects.create(name="Вино", price=750)
        cls.cider = Product.objects.create(name="Сидр", price=300)

    def test_purchase_uses_product_from_url(self):
        response = self.client.post(
            reverse("buy", args=[self.wine.pk]),
            {"product": self.cider.pk, "person": "Тест", "address": "Тест"},
        )
        self.assertRedirects(response, reverse("purchase_complete"))
        self.assertEqual(Purchase.objects.get().product, self.wine)

    def test_purchase_requires_person_and_address(self):
        response = self.client.post(reverse("buy", args=[self.wine.pk]), {})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.context["form"].errors), {"person", "address"})
        self.assertFalse(Purchase.objects.exists())

    def test_unknown_purchase_product_returns_404(self):
        self.assertEqual(
            self.client.get(reverse("buy", args=[99999])).status_code, 404
        )
