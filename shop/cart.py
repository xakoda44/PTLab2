from dataclasses import dataclass
from functools import cached_property

from .models import Product


@dataclass(frozen=True)
class CartLine:
    product: Product
    quantity: int

    @property
    def subtotal(self):
        return self.product.price * self.quantity


class Cart:
    SESSION_KEY = "cart"
    MAX_QUANTITY = 999

    def __init__(self, session):
        self.session = session
        self.quantities = session.get(self.SESSION_KEY, {}).copy()

    @cached_property
    def lines(self):
        products = Product.objects.in_bulk(self.quantities)
        return [
            CartLine(products[int(key)], quantity)
            for key, quantity in self.quantities.items()
            if int(key) in products
        ]

    @property
    def quantity(self):
        return sum(line.quantity for line in self.lines)

    @property
    def total(self):
        return sum(line.subtotal for line in self.lines)

    def add(self, product_id):
        return self.set_quantity(
            product_id, self.quantities.get(str(product_id), 0) + 1
        )

    def set_quantity(self, product_id, quantity):
        if not 0 <= quantity <= self.MAX_QUANTITY:
            return False
        key = str(product_id)
        if quantity:
            self.quantities[key] = quantity
        else:
            self.quantities.pop(key, None)
        self.session[self.SESSION_KEY] = self.quantities
        self.__dict__.pop("lines", None)
        return True
