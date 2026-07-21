from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"categories", views.CategoryViewSet, basename="category")
router.register(r"products", views.ProductViewSet, basename="product")
router.register(r"orders", views.OrderViewSet, basename="order")
router.register(r"addresses", views.AddressViewSet, basename="address")
router.register(r"wishlist", views.WishlistViewSet, basename="wishlist")

urlpatterns = [
    path("", include(router.urls)),
    path("chat/", views.chat, name="chat"),
]
