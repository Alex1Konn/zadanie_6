import logging
from django.contrib import admin
from .models import Product, ProductImage, Order, OrderItem

logger = logging.getLogger(__name__)


shop_admin_site = admin.AdminSite(name='shop_admin')
shop_admin_site.site_header = "🛒 Админка магазина"
shop_admin_site.site_title = "Shop Admin"
shop_admin_site.index_title = "Управление магазином"


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    readonly_fields = ('preview',)

@admin.register(Product, site=shop_admin_site)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock')
    inlines = [ProductImageInline]

# Inline для позиций заказа (п.8)
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('price',)


class StatusFilter(admin.SimpleListFilter):
    title = 'Статус заказа'
    parameter_name = 'custom_status'

    def lookups(self, request, model_admin):
        return [('active', 'Активные'), ('closed', 'Завершённые')]

    def queryset(self, request, queryset):
        if self.value() == 'active':
            return queryset.filter(status__in=['new', 'processing'])
        if self.value() == 'closed':
            return queryset.filter(status__in=['completed', 'cancelled'])
        return queryset

@admin.action(description='Отметить как выполненные')
def mark_as_completed(modeladmin, request, queryset):
    count = queryset.update(status='completed')
    logger.info(f"Пользователь {request.user} массово изменил статус {count} заказов на 'completed'")

@admin.register(Order, site=shop_admin_site)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'status', 'total_price', 'created_at')
    list_filter = (StatusFilter, 'created_at')
    actions = [mark_as_completed]
    inlines = [OrderItemInline]
    readonly_fields = ('total_price',)

    def total_price(self, obj):
        return obj.total_price
    total_price.short_description = "Сумма заказа"