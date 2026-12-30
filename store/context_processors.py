from decimal import Decimal
from .models import Category, WishlistItem


def get_cart_data(request):
    cart = request.session.get('cart', {})
    count = 0
    subtotal = Decimal('0.00')
    for item in cart.values():
        qty = int(item.get('quantity', 1))
        price = Decimal(str(item.get('price', '0.00')))
        count += qty
        subtotal += price * qty
    return count, subtotal


def global_context(request):
    cart_count, cart_subtotal = get_cart_data(request)
    wishlist_ids = []
    if request.user.is_authenticated:
        wishlist_ids = list(
            WishlistItem.objects.filter(user=request.user).values_list('product_id', flat=True)
        )
    else:
        wishlist_ids = request.session.get('wishlist', [])

    return {
        'nav_categories': Category.objects.all()[:6],
        'cart_count': cart_count,
        'cart_subtotal': cart_subtotal,
        'wishlist_count': len(wishlist_ids),
        'wishlist_ids': wishlist_ids,
        'free_shipping_threshold': Decimal('2999.00'),
    }
