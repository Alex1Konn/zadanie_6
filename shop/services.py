from django.db import transaction
from .models import Product, Order, OrderItem


def create_order(items: list[dict]):
    """
    Атомарное создание заказа с блокировкой строк (п.5, п.6 ТЗ)
    """
    with transaction.atomic():
        product_ids = [item['product_id'] for item in items]

        # select_for_update защищает от гонок при списании остатков
        products = {
            p.id: p for p in
            Product.objects.select_for_update().filter(id__in=product_ids)
        }

        order = Order.objects.create(status='new')

        for item in items:
            product = products[item['product_id']]
            qty = item['quantity']

            if product.stock < qty:
                raise ValueError(f"Недостаточно товара: {product.name}")

            product.stock -= qty
            product.save(update_fields=['stock'])

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty,
                price=product.price
            )

    return order