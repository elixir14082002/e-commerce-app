from ninja import Router
from .models import Category, Product, ProductColor, ProductSize, Cart, Address, Order, OrderItem, OrderStatus
from .schema import CategoryOutSchema, CategoryInSchema, ProductOutSchema, SingleProductOutSchema, ProductInSchema, CartInSchema, CartOutSchema, AddressOutSchema, AddressInSchema, OrderInSchema, OrderInStatus
from accounts.auth import JWTAuth
from ninja.errors import HttpError
from django.shortcuts import get_object_or_404
from ninja.pagination import paginate
from django.db import transaction
from ninja import File, UploadedFile

router = Router()

# Categories

@router.get('/categories', response=list[CategoryOutSchema])
@paginate
def list_all_categories(request, search: str=""):
    categories = Category.objects.all() 

    if search:
        categories = categories.filter(title__icontains = search)

    return categories

@router.post('/categories', response=CategoryOutSchema, auth=JWTAuth())
def add_category(request, payload: CategoryInSchema):
    user = request.auth

    if not user.is_superuser:
        raise HttpError(403, "User is not allowed to perform this operation.")
    
    if Category.objects.filter(title=payload.title).exists():
        raise HttpError(400, "Category already exists")
    
    category = Category.objects.create(
        title=payload.title,
        description=payload.description
    )

    return category

@router.put('/categories/{cat_id}', response=CategoryOutSchema, auth=JWTAuth())
def update_category(request, payload: CategoryInSchema, cat_id: int):
    user = request.auth

    if not user.is_superuser:
        raise HttpError(403, "User is not allowed to perform this operation.")
    
    category = get_object_or_404(Category, id=cat_id)

    if Category.objects.exclude(id=cat_id).filter(title=payload.title).exists():
        raise HttpError(400, "Category already exists")
    
    category.title = payload.title
    category.description = payload.description

    category.save()

    return category

@router.delete('/categories/{cat_id}', response=str, auth=JWTAuth())
def delete_category(request, cat_id: int):
    user = request.auth

    if not user.is_superuser:
        raise HttpError(403, "User is not allowed to perform this operation.")
    
    category = get_object_or_404(Category, id=cat_id)

    category.delete()

    return "Category deleted successfully"

@router.get('/categories/{cat_id}', response=CategoryOutSchema)
def get_category(request, cat_id: int):
    category = get_object_or_404(Category, id=cat_id)

    return category

# Products

@router.get('/products', response=list[ProductOutSchema])
@paginate
def list_all_products(request, search: str="", isfeatured: bool=False, category_id: int | None = None):
    products = Product.objects.all()
    if category_id:
        products = products.filter(category_id=category_id)
    if search:
        products = products.filter(name__icontains=search)
    if isfeatured:
        products = products.order_by("-id")[:6]
    return products

@router.get('/products/{product_id}', response=SingleProductOutSchema)
def get_product(request, product_id: int):
    product = get_object_or_404(Product, id=product_id)
    colors = product.colors.all()
    sizes = product.sizes.all()
    return {
        "product": product,
        "colors": colors,
        "sizes": sizes
    }

@router.post('/products', response=SingleProductOutSchema, auth=JWTAuth())
def add_product(request, payload: ProductInSchema, front_image: UploadedFile = File(None), back_image: UploadedFile = File(None), side_image: UploadedFile = File(None)):
    user = request.auth

    if not user.is_superuser:
        raise HttpError(403, "User is not allowed to perform this operation.")
    
    if Product.objects.filter(name=payload.name).exists():
        raise HttpError(400, "Product already exists")
    
    category = get_object_or_404(Category, id=payload.category_id)

    product = Product.objects.create(
        name=payload.name,
        description=payload.description,
        category=category,
        price=payload.price,
        available_pieces=payload.available_pieces,
        front_image=front_image,
        back_image=back_image,
        side_image=side_image,
    )

    prod_color=[]
    for color in payload.colors:
        product_color = ProductColor.objects.create(
            product=product,
            color=color
        )
        prod_color.append(product_color)

    prod_size=[]
    for size in payload.sizes:
        product_size = ProductSize.objects.create(
            product=product,
            size=size
        )
        prod_size.append(product_size)

    return {
        "product": product,
        "colors": prod_color,
        "sizes": prod_size
    }

@router.put('/products/{product_id}', response=SingleProductOutSchema, auth=JWTAuth())
def update_product(request, product_id: int, payload: ProductInSchema, front_image: UploadedFile = File(None), back_image: UploadedFile = File(None), side_image: UploadedFile = File(None)):
    user = request.auth

    if not user.is_superuser:
        raise HttpError(403, "User is not allowed to perform this operation.")

    if Product.objects.exclude(id=product_id).filter(name=payload.name).exists():
        raise HttpError(400, "Product already exists")

    category = get_object_or_404(Category, id=payload.category_id)

    product = get_object_or_404(Product, id=product_id)

    product.name=payload.name
    product.description=payload.description
    product.category=category
    product.price=payload.price
    product.available_pieces=payload.available_pieces

    if front_image:
        product.front_image = front_image

    if back_image:
        product.back_image = back_image

    if side_image:
        product.side_image = side_image

    product.save()

    for color in payload.colors:
        if not ProductColor.objects.filter(product=product, color=color).exists():
            ProductColor.objects.create(
                product=product,
                color=color
            )

    for size in payload.sizes:
        if not ProductSize.objects.filter(product=product, size=size).exists():
            ProductSize.objects.create(
                product=product,
                size=size
            )

    colors = product.colors.all()
    sizes = product.sizes.all()

    return {
        "product": product,
        "colors": colors,
        "sizes": sizes
    }

@router.delete('/products/{product_id}', response=str, auth=JWTAuth())
def delete_product(request, product_id: int):
    user = request.auth

    if not user.is_superuser:
        raise HttpError(403, "User is not allowed to perform this operation.")

    product = get_object_or_404(Product, id=product_id)

    product.delete()

    return "Product deleted successfully"


@router.delete('/colors/{color_id}', response=str, auth=JWTAuth())
def delete_color(request, color_id: int):
    user = request.auth

    if not user.is_superuser:
        raise HttpError(403, "User is not allowed to perform this operation.")
    
    color = get_object_or_404(ProductColor, id=color_id)

    color.delete()

    return "Color deleted successfully"

@router.delete('/sizes/{size_id}', response=str, auth=JWTAuth())
def delete_size(request, size_id: int):
    user = request.auth

    if not user.is_superuser:
        raise HttpError(403, "User is not allowed to perform this operation.")
    
    size = get_object_or_404(ProductSize, id=size_id)

    size.delete()

    return "Size deleted successfully"

#Cart

@router.get('/cart-items', response=list[SingleProductOutSchema], auth=JWTAuth())
def list_cart_items(request):
    cart_items= Cart.objects.filter(user=request.auth)
    items=[]
    for item in cart_items:
        items.append(
            {
                "product": item.product,
                "colors": [item.color],
                "sizes": [item.size]
            }
        )

    return items

@router.delete('/cart-items/{cart_id}', response=str, auth=JWTAuth())
def delete_cart_items(request, cart_id: int):
    cart = get_object_or_404(Cart, id=cart_id, user=request.auth)
    cart.delete()
    return "Item Deleted Successfully"

@router.post('/add-cart-items', response=CartOutSchema, auth=JWTAuth())
def add_cart_items(request, payload: CartInSchema):
    product = get_object_or_404(Product, id=payload.product_id)
    color = get_object_or_404(ProductColor, id=payload.color_id)
    size = get_object_or_404(ProductSize, id=payload.size_id)

    if color.product_id != product.id:
        raise HttpError(400, "Invalid color for this product")

    if size.product_id != product.id:
        raise HttpError(400, "Invalid size for this product")

    if payload.quantity < 1:
        raise HttpError(400, "Quantity must be at least 1")
    
    cart = Cart.objects.create(
        user = request.auth,
        product = product,
        color = color,
        size = size,
        quantity = payload.quantity
    )

    return {
        "id": cart.id,
        "product": cart.product,
        "color": cart.color,
        "size": cart.size,
        "quantity": cart.quantity
    }

@router.put('/update-cart-items/{cart_id}', response=CartOutSchema, auth=JWTAuth())
def update_cart_items(request, cart_id:int, payload: CartInSchema):
    cart = get_object_or_404(Cart, id=cart_id, user=request.auth)
    product = get_object_or_404(Product, id=payload.product_id)
    color = get_object_or_404(ProductColor, id=payload.color_id)
    size = get_object_or_404(ProductSize, id=payload.size_id)

    if color.product_id != product.id:
        raise HttpError(400, "Invalid color for this product")

    if size.product_id != product.id:
        raise HttpError(400, "Invalid size for this product")

    if payload.quantity < 1:
        raise HttpError(400, "Quantity must be at least 1")

    cart.product = product
    cart.color = color
    cart.size = size
    cart.quantity = payload.quantity

    cart.save()

    return {
        "id": cart.id,
        "product": cart.product,
        "color": cart.color,
        "size": cart.size,
        "quantity": cart.quantity
    }

@router.get('/cart-count', auth=JWTAuth())
def cart_count(request):
    return Cart.objects.filter(user=request.auth).count()

#address

@router.get('/address', auth=JWTAuth(), response=list[AddressOutSchema])
def list_all_address(request):
    return Address.objects.filter(user=request.auth)

@router.post('/add-address', auth=JWTAuth(), response=AddressOutSchema)
def add_address(request, payload: AddressInSchema):
    address = Address.objects.create(
        user=request.auth,
        address=payload.address,
        pincode=payload.pincode,
        phone_number=payload.phone_number,
        relation=payload.relation
    )
    return address

@router.put('/update-address/{add_id}', auth=JWTAuth(), response=AddressOutSchema)
def update_address(request, add_id:int, payload: AddressInSchema):

    address = get_object_or_404(Address, id=add_id, user=request.auth)

    address.user=request.auth
    address.address=payload.address
    address.pincode=payload.pincode
    address.phone_number=payload.phone_number
    address.relation=payload.relation

    address.save()
    
    return address

@router.delete('/delete-address/{add_id}', auth=JWTAuth(), response=str)
def delete_address(request, add_id:int):

    address = get_object_or_404(Address, id=add_id, user=request.auth)
    address.delete()
    
    return "Address deleted successfully"

#orders

@router.post('/place-order', auth=JWTAuth(), response=str)
def place_order(request, payload: OrderInSchema):
    with transaction.atomic():
        total_price=0
        address = get_object_or_404(Address, id=payload.address_id, user=request.auth)
        order = Order.objects.create(
            user=request.auth,
            address=address,
            total_price= 0,
            status="PENDING"
        )
        for prod in payload.products:
            product = get_object_or_404(Product, id=prod.product_id)
            color = get_object_or_404(ProductColor, id=prod.color_id)
            size = get_object_or_404(ProductSize, id=prod.size_id)

            if prod.quantity <=0:
                raise HttpError(400, "Quantity should at least be 1")

            if product.available_pieces < prod.quantity:
                raise HttpError(400, "Product is out of stock")

            product.available_pieces -= prod.quantity
            product.save()
                    
            if color.product_id != product.id:
                raise HttpError(400, "Invalid color for this product")

            if size.product_id != product.id:
                raise HttpError(400, "Invalid size for this product")

            total_price += product.price*prod.quantity

            OrderItem.objects.create(
                order=order,
                product=product,
                color=color,
                size=size,
                quantity=prod.quantity,
                price=product.price
            )

        order.total_price=total_price
        order.save()

        return "Successfully placed order"
    
@router.post('/cancel-order/{order_id}', response=str, auth=JWTAuth())
def cancel_order(request, order_id: int):
    with transaction.atomic():
        order = get_object_or_404(Order, id=order_id, user=request.auth)
        if order.status == OrderStatus.CANCELLED:
            raise HttpError(400, "Order is already cancelled")
        if order.status == OrderStatus.DELIVERED:
            raise HttpError(400, "Order is already delivered")
        if order.status == OrderStatus.RETURNED:
            raise HttpError(400, "Order is already returned")
        order.status=OrderStatus.CANCELLED
        order.save()
        order_item = OrderItem.objects.filter(order_id=order_id)
        for item in order_item:
            product = item.product
            quantity = item.quantity
            product.available_pieces += quantity
            product.save()

        return "Order cancelled successfully"
    
@router.post('/return-order/{order_id}', response=str, auth=JWTAuth())
def return_order(request, order_id: int):
    with transaction.atomic():
        order = get_object_or_404(Order, id=order_id, user=request.auth)
        if order.status != OrderStatus.DELIVERED:
            raise HttpError(400, "Only delivered orders can be returned")
        if order.status == OrderStatus.RETURNED or order.status == OrderStatus.CANCELLED:
            raise HttpError(400, "Order is already cancelled or returned")
        order.status=OrderStatus.RETURNED
        order.save()
        order_item = OrderItem.objects.filter(order_id=order_id)
        for item in order_item:
            product = item.product
            quantity = item.quantity
            product.available_pieces += quantity
            product.save()

        return "Order returned successfully"
    
@router.post('/replace-order/{order_id}', response=str, auth=JWTAuth())
def replace_order(request, order_id: int):
    with transaction.atomic():
        order = get_object_or_404(Order, id=order_id, user=request.auth)
        if order.status == OrderStatus.RETURNED or order.status == OrderStatus.CANCELLED or order.status == OrderStatus.REPLACED:
            raise HttpError(400, "Order is already cancelled, returned or replaced")
        order.status=OrderStatus.REPLACED
        order.save()

        return "Order replaced successfully"
    
@router.post('/modify-order-status/{order_id}', response=str, auth=JWTAuth())
def modify_order_status(request, order_id: int, payload: OrderInStatus):
    with transaction.atomic():
        user = request.auth

        if not user.is_superuser:
            raise HttpError(403, "User is not allowed to perform this operation")
        
        order = get_object_or_404(Order, id=order_id)
        order.status=payload.status
        order.save()

        return "Order status saved successfully"
    
@router.get('/my-orders', auth=JWTAuth())
def get_my_orders(request):

    user = request.auth

    order_items = OrderItem.objects.filter(order__user=user)

    orders = []

    for item in order_items:
        orders.append({
            "id": item.order.id,
            "product": item.product.name,
            "color": item.color.id,
            "size": item.size.id,
            "quantity": item.quantity,
            "price": item.price,
            "status": item.order.status,
        })

    return orders