from django.contrib import admin
from .models import Category, Product, Review, Address, Order, OrderItem, WishlistItem, ChatMessage


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "sale_price", "stock", "rating")
    list_filter = ("category",)
    search_fields = ("name",)
    inlines = [ReviewInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "user", "status", "total", "created_at")
    list_filter = ("status",)
    inlines = [OrderItemInline]


admin.site.register(Category)
admin.site.register(Address)
admin.site.register(WishlistItem)
admin.site.register(ChatMessage)
