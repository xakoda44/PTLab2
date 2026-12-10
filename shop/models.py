from django.db import models


class Product(models.Model):
    class Category(models.TextChoices):
        WINE = "wine", "Вино"
        SPARKLING = "sparkling", "Игристое"
        APERITIF = "aperitif", "Аперитив"
        SPIRITS = "spirits", "Крепкие напитки"

    class Photo(models.IntegerChoices):
        RED_WINE = 1, "Красное вино"
        WHITE_WINE = 2, "Белое вино"
        SPARKLING = 3, "Игристое"
        VERMOUTH = 4, "Вермут"
        WHISKY = 5, "Виски"
        GIN = 6, "Джин"

    name = models.CharField(max_length=200)
    price = models.PositiveIntegerField()
    category = models.CharField(max_length=20, choices=Category, blank=True)
    description = models.CharField(max_length=240, blank=True)
    photo = models.PositiveSmallIntegerField(
        choices=Photo, blank=True, null=True,
    )

    def __str__(self):
        return self.name


class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    person = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)
