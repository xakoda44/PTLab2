from django.core.management import BaseCommand, call_command

from shop.models import Product


class Command(BaseCommand):
    help = "Загрузить демонстрационный каталог в пустую базу."

    def handle(self, *args, **options):
        if not Product.objects.exists():
            call_command("loaddata", "products.yaml")
