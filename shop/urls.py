from django.urls import path
from shop import views
from .admin import shop_admin_site

urlpatterns = [
    path('', views.index),
    path('shop-admin/', shop_admin_site.urls),
]