from django.core.management.base import BaseCommand
from shop.models import Product, Order
import os
from decimal import Decimal
from django.core.files.base import ContentFile
from shop.models import Product, ProductImage, Order
from shop.services import create_order

class Command(BaseCommand):
    help = 'Заполняет БД тестовыми данными для магазина'

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Очистить данные перед заполнением')

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('🗑 Очищаю старые данные...')
            Order.objects.all().delete()
            Product.objects.all().delete()

        self.stdout.write('📦 Начинаю заполнение...')

        def populate():
            # === 1-4. Товары и изображения (проверка превью, multiple images, cloud-ready) ===
            products_data = [
                {"name": "Ноутбук ASUS VivoBook", "price": Decimal("54990.00"), "stock": 5},
                {"name": "Мышь Logitech MX Master", "price": Decimal("7990.00"), "stock": 20},
                {"name": "Клавиатура Keychron K2", "price": Decimal("8490.00"), "stock": 0},  # Нет в наличии!
                {"name": "Монитор Dell UltraSharp", "price": Decimal("32990.00"), "stock": 3},
                {"name": "USB-C Хаб Baseus", "price": Decimal("1990.00"), "stock": 50},
            ]

            for data in products_data:
                product, created = Product.objects.get_or_create(
                    name=data["name"],
                    defaults={"price": data["price"], "stock": data["stock"]}
                )
                if created:
                    print(f"✅ Создан товар: {product.name} (остаток: {product.stock})")

                    # Создаем 2-3 изображения на товар (п.2 + проверка превью п.1)
                    for i in range(1, 3):
                        # Генерируем тестовый файл-заглушку (1x1 пиксель)
                        img_content = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x00\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
                        filename = f"{product.id}_img{i}.gif"

                        pi = ProductImage(product=product)
                        pi.image.save(filename, ContentFile(img_content), save=True)
                        print(f"   📷 Изображение {i} сохранено, превью создано автоматически")

            # === 5-6. Заказы: успешный + провальный (транзакция + select_for_update) ===

            # Успешный заказ (списание остатков)
            try:
                order1 = create_order([
                    {"product_id": 1, "quantity": 2},  # Ноутбук: 5 → 3
                    {"product_id": 2, "quantity": 5},  # Мышь: 20 → 15
                ])
                print(f"\n🛒 Заказ #{order1.id} создан успешно, сумма: {order1.total_price}")
            except Exception as e:
                print(f"❌ Ошибка заказа: {e}")

            # Заказ с превышением остатка (должен откатиться целиком!)
            try:
                order_fail = create_order([
                    {"product_id": 2, "quantity": 1},  # Мышь: хватит
                    {"product_id": 3, "quantity": 1},  # Клавиатура: stock=0 → FAIL
                ])
                print(f"⚠️ Заказ #{order_fail.id} не должен был создаться!")
            except ValueError as e:
                print(f"\n🔒 Транзакция откатилась корректно: {e}")
                # Проверяем, что мышь НЕ списалась
                mouse = Product.objects.get(id=2)
                print(f"   Остаток мыши после неудачи: {mouse.stock} (должно быть 15)")

            # Еще один успешный заказ для теста массовых действий
            order2 = create_order([{"product_id": 5, "quantity": 10}])
            print(f"🛒 Заказ #{order2.id} создан, сумма: {order2.total_price}")

            print("\n✅ Данные загружены! Можно проверять админку.")

        populate()

        self.stdout.write(self.style.SUCCESS('✅ Данные успешно загружены!'))