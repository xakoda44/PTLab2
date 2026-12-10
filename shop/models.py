from django.db import models


class Product(models.Model):
    class Category(models.TextChoices):
        WINE = "wine", "Вино"
        SPARKLING = "sparkling", "Игристое"
        APERITIF = "aperitif", "Аперитив"
        SPIRITS = "spirits", "Крепкие напитки"

    name = models.CharField(max_length=200)
    price = models.PositiveIntegerField()
    category = models.CharField(max_length=20, choices=Category, blank=True)
    description = models.CharField(max_length=240, blank=True)

    def __str__(self):
        return self.name


class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    person = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)
