from ninja import Schema
from decimal import Decimal
from enum import Enum

class SizeEnum(str, Enum):
    XS = "XS"
    S = "S"
    M = "M"
    L = "L"
    XL = "XL"

class RelationEnum(str, Enum):
    HOME = "HOME"
    WORK = "WORK"
    OTHERS = "OTHERS"

class OrderStatusEnum(str, Enum):
    PLACED = "PLACED"
    RETURNED = "RETURNED"
    REPLACED = "REPLACED"
    DELIVERED = "DELIVERED"
    DISPACHED = "DISPACHED"
    CANCELLED = "CANCELLED"

class CategoryOutSchema(Schema):
    id: int
    title: str
    description: str

class CategoryInSchema(Schema):
    title: str
    description: str

class ProductInSchema(Schema):
    name: str
    description: str
    category_id: int
    price: Decimal
    available_pieces: int
    colors: list[str]
    sizes: list[SizeEnum]

class ProductOutSchema(Schema):
    id: int
    name: str
    description: str
    category: CategoryOutSchema | None = None
    front_image: str | None = None
    back_image: str | None = None
    side_image: str | None = None
    price: Decimal
    available_pieces: int

class ColorsOutSchema(Schema):
    id: int
    color: str

class SizeOutSchema(Schema):
    id: int
    size: SizeEnum

class SingleProductOutSchema(Schema):
    product: ProductOutSchema
    colors: list[ColorsOutSchema]
    sizes: list[SizeOutSchema]

class CartInSchema(Schema):
    product_id: int
    color_id: int
    size_id: int
    quantity: int

class CartOutSchema(Schema):
    id: int
    product: ProductOutSchema
    color: ColorsOutSchema
    size: SizeOutSchema
    quantity: int

class AddressInSchema(Schema):
    address: str
    pincode: str
    phone_number: str
    relation: RelationEnum

class AddressOutSchema(Schema):
    id: int
    address: str
    pincode: str
    phone_number: str
    relation: str

class ProductInSchema(Schema):
    product_id: int
    color_id: int
    size_id: int
    quantity: int

class OrderInSchema(Schema):
    products: list[ProductInSchema]
    address_id: int

class OrderInStatus(Schema):
    status: OrderStatusEnum

class OrderListOut(Schema):
    id: int
    product: ProductOutSchema
    colors: ColorsOutSchema
    sizes: SizeOutSchema
    quantity: int
    price: int