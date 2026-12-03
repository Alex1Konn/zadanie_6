from decimal import Decimal
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile

from shop.models import Product, ProductImage, Order
from shop.services import create_order  # ← Импорт сервиса


class Command(BaseCommand):
    help = 'Заполняет БД тестовыми данными для магазина'

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Очистить данные перед заполнением')

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('🗑 Очищаю старые данные...')
            Order.objects.all().delete()
            Product.objects.all().delete()

        self.stdout.write('📦 Создаю товары и изображения...')

        # === ДАННЫЕ ДЛЯ ЗАПОЛНЕНИЯ ===
        products_data = [
            {"name": "Ноутбук ASUS VivoBook", "price": Decimal("54990.00"), "stock": 5},
            {"name": "Мышь Logitech MX Master", "price": Decimal("7990.00"), "stock": 20},
            {"name": "Клавиатура Keychron K2", "price": Decimal("8490.00"), "stock": 0},
            {"name": "Монитор Dell UltraSharp", "price": Decimal("32990.00"), "stock": 3},
            {"name": "USB-C Хаб Baseus", "price": Decimal("1990.00"), "stock": 50},
        ]

        for data in products_data:
            product, created = Product.objects.get_or_create(
                name=data["name"],
                defaults={"price": data["price"], "stock": data["stock"]}
            )
            if created:
                self.stdout.write(f"✅ Товар: {product.name}")
                # Создаем превью (п.1 ТЗ)
                for i in range(1, 3):
                    img_content = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x10\x00\x02\x01\x03\x03\x02\x04\x03\x05\x05\x04\x04\x00\x00\x01}\x01\x02\x03\x00\x04\x11\x05\x12!1A\x06\x13Qa\x07"q\x142\x81\x91\xa1\x08#B\xb1\xc1\x15R\xd1\xf0$3br\x89\t\n\x16\x17\x18\x19\x1a%&\'()*456789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe1\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xfb\xd5\x00\x00\x00\xff\xd9'

                    pi = ProductImage(product=product)
                    pi.image.save(f"{product.id}_img{i}.jpg", ContentFile(img_content), save=True)

        self.stdout.write('🛒 Создаю тестовые заказы...')

        # Получаем актуальные ID созданных товаров
        # (предполагаем, что они создавались в том же порядке)
        try:
            laptop = Product.objects.get(name="Ноутбук ASUS VivoBook")
            mouse = Product.objects.get(name="Мышь Logitech MX Master")
            keyboard = Product.objects.get(name="Клавиатура Keychron K2")
            hub = Product.objects.get(name="USB-C Хаб Baseus")

            # Успешный заказ
            o1 = create_order([
                {"product_id": laptop.id, "quantity": 2},
                {"product_id": mouse.id, "quantity": 5}
            ])
            self.stdout.write(f"✅ Заказ #{o1.id} создан, сумма: {o1.total_price}")

            # Неудачный заказ (клавиатура имеет stock=0)
            try:
                create_order([
                    {"product_id": mouse.id, "quantity": 1},
                    {"product_id": keyboard.id, "quantity": 1}  # Тут должно упасть
                ])
            except ValueError as e:
                self.stdout.write(f"🔒 Транзакция откатилась корректно: {e}")

        except Product.DoesNotExist:
            self.stderr.write(
                "❌ Не удалось найти товары для создания заказов. Запусти сначала без --clear или проверь названия.")

        self.stdout.write(self.style.SUCCESS('✅ Заполнение завершено!'))