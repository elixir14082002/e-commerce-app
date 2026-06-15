from django.db import models
from accounts.models import User

class SizeChoices(models.TextChoices):
    XS = "XS", "XS"
    S = "S", "S"
    M = "M", "M"
    L = "L", "L"
    XL = "XL", "XL"

class RelationChoices(models.TextChoices):
    HOME = "HOME", "Home"
    WORK = "WORK", "Work"
    OTHERS = "OTHERS", "Others"

class OrderStatus(models.TextChoices):
    PLACED = "PLACED", "Placed"
    RETURNED = "RETURNED", "Returned"
    REPLACED = "REPLACED", "Replaced"
    DELIVERED = "DELIVERED", "Delivered"
    DISPACHED = "DISPACHED", "Dispached"
    CANCELLED = "CANCELLED", "Cancelled"

class Category(models.Model):
    title = models.CharField(unique=True, max_length=100)
    description = models.CharField(max_length=200, null=True, blank=True)

class Product(models.Model):
    name = models.CharField(unique=True, max_length=100)
    description = models.CharField(max_length=200, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="products")
    front_image = models.ImageField(
        upload_to="products/",
        null=True,
        blank=True
    )

    back_image = models.ImageField(
        upload_to="products/",
        null=True,
        blank=True
    )

    side_image = models.ImageField(
        upload_to="products/",
        null=True,
        blank=True
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    available_pieces = models.PositiveBigIntegerField()

class ProductColor(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="colors")
    color = models.CharField(max_length=50)

class ProductSize(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="sizes")
    size = models.CharField(max_length=5, choices=SizeChoices.choices)

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="cart")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="cart")
    color = models.ForeignKey(ProductColor, on_delete=models.CASCADE, related_name="cart")
    size = models.ForeignKey(ProductSize, on_delete=models.CASCADE, related_name="cart")
    quantity = models.PositiveBigIntegerField(default=1)

class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="address")
    address = models.TextField()
    pincode = models.CharField(max_length=6)
    phone_number = models.CharField(max_length=10)
    relation = models.CharField(max_length=10, choices=RelationChoices.choices)

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="order")
    created_at = models.DateTimeField(auto_now_add=True)
    address = models.ForeignKey(Address, on_delete=models.CASCADE, related_name="order")
    total_price = models.PositiveBigIntegerField(default=0)
    status = models.CharField(max_length=10, choices=OrderStatus.choices)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="order_item")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="order_item")
    color = models.ForeignKey(ProductColor, on_delete=models.CASCADE, related_name="order_item")
    size = models.ForeignKey(ProductSize, on_delete=models.CASCADE, related_name="order_item")
    quantity = models.PositiveBigIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)