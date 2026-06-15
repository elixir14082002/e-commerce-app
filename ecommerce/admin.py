from django.contrib import admin
from .models import (
    Cart,
    Category,
    Product,
    ProductColor,
    ProductSize,
    Address,
    Order,
    OrderItem
)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "title"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "name",
        "category",
        "price",
        "available_pieces"
    ]


@admin.register(ProductColor)
class ProductColorAdmin(admin.ModelAdmin):
    list_display = ["id", "product", "color"]


@admin.register(ProductSize)
class ProductSizeAdmin(admin.ModelAdmin):
    list_display = ["id", "product", "size"]

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "product", "color", "size", "quantity"]

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "address", "pincode", "phone_number", "relation"]

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "created_at", "address", "total_price", "status"]

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin): 
    list_display = ["id", "order", "product", "color", "size", "quantity", "price"]