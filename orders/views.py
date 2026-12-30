from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from store.models import Product
from .models import Order, OrderItem


def _cart_summary(cart):
    items = []
    subtotal = Decimal('0.00')
    count = 0
    for key, data in cart.items():
        qty = int(data.get('quantity', 1))
        price = Decimal(str(data.get('price', '0.00')))
        line_total = price * qty
        subtotal += line_total
        count += qty
        items.append({
            'key': key,
            'product_id': data.get('product_id'),
            'name': data.get('name'),
            'slug': data.get('slug'),
            'image_url': data.get('image_url'),
            'size': data.get('size', 'M'),
            'color': data.get('color', '#111111'),
            'price': float(price),
            'quantity': qty,
            'line_total': float(line_total),
        })
    shipping = Decimal('0.00') if (subtotal >= Decimal('2999.00') or subtotal == 0) else Decimal('199.00')
    total = subtotal + shipping
    return items, subtotal, shipping, total, count


def cart_view(request):
    cart = request.session.get('cart', {})
    items, subtotal, shipping, total, count = _cart_summary(cart)
    return render(request, 'orders/cart.html', {
        'items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'count': count,
    })


def api_cart_state(request):
    cart = request.session.get('cart', {})
    items, subtotal, shipping, total, count = _cart_summary(cart)
    return JsonResponse({
        'items': items,
        'subtotal': float(subtotal),
        'shipping': float(shipping),
        'total': float(total),
        'count': count,
    })


@require_POST
def api_cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    size = request.POST.get('size', (product.available_sizes[0] if product.available_sizes else 'M')).strip()
    color = request.POST.get('color', (product.available_colors[0] if product.available_colors else '#111111')).strip()
    try:
        qty = max(1, int(request.POST.get('quantity', 1)))
    except ValueError:
        qty = 1

    cart = request.session.get('cart', {})
    key = f"{product.id}:{size}:{color}"
    if key in cart:
        cart[key]['quantity'] = min(product.stock or 99, int(cart[key]['quantity']) + qty)
    else:
        cart[key] = {
            'product_id': product.id,
            'name': product.name,
            'slug': product.slug,
            'image_url': product.image_url,
            'size': size,
            'color': color,
            'price': str(product.price),
            'quantity': qty,
        }
    request.session['cart'] = cart
    request.session.modified = True

    items, subtotal, shipping, total, count = _cart_summary(cart)
    return JsonResponse({
        'ok': True,
        'message': f"Added {product.name} ({size}) to your bag.",
        'items': items,
        'subtotal': float(subtotal),
        'shipping': float(shipping),
        'total': float(total),
        'count': count,
    })


@require_POST
def api_cart_update(request):
    key = request.POST.get('key', '')
    try:
        qty = int(request.POST.get('quantity', 1))
    except ValueError:
        qty = 1

    cart = request.session.get('cart', {})
    if key in cart:
        if qty <= 0:
            del cart[key]
        else:
            cart[key]['quantity'] = qty
        request.session['cart'] = cart
        request.session.modified = True

    items, subtotal, shipping, total, count = _cart_summary(cart)
    return JsonResponse({
        'ok': True,
        'items': items,
        'subtotal': float(subtotal),
        'shipping': float(shipping),
        'total': float(total),
        'count': count,
    })


@require_POST
def api_cart_remove(request):
    key = request.POST.get('key', '')
    cart = request.session.get('cart', {})
    if key in cart:
        del cart[key]
        request.session['cart'] = cart
        request.session.modified = True

    items, subtotal, shipping, total, count = _cart_summary(cart)
    return JsonResponse({
        'ok': True,
        'items': items,
        'subtotal': float(subtotal),
        'shipping': float(shipping),
        'total': float(total),
        'count': count,
    })


def checkout_view(request):
    cart = request.session.get('cart', {})
    items, subtotal, shipping, total, count = _cart_summary(cart)
    if not items:
        messages.info(request, 'Your shopping bag is empty.')
        return redirect('store:shop')

    initial = {}
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        initial = {
            'full_name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
            'email': request.user.email,
            'phone': profile.phone if profile else '',
            'address': profile.address if profile else '',
            'city': profile.city if profile else '',
            'state': profile.state if profile else '',
            'postal_code': profile.postal_code if profile else '',
            'country': profile.country if profile else 'India',
        }

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        state = request.POST.get('state', '').strip()
        postal_code = request.POST.get('postal_code', '').strip()
        country = request.POST.get('country', 'India').strip()
        payment_method = request.POST.get('payment_method', 'cod').strip()
        notes = request.POST.get('notes', '').strip()

        if not all([full_name, email, phone, address, city, postal_code]):
            messages.error(request, 'Please complete all required shipping fields.')
        else:
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                full_name=full_name,
                email=email,
                phone=phone,
                address=address,
                city=city,
                state=state,
                postal_code=postal_code,
                country=country,
                payment_method=payment_method,
                status='confirmed',
                subtotal=subtotal,
                shipping=shipping,
                total=total,
                notes=notes,
            )
            for item in items:
                product = Product.objects.filter(id=item['product_id']).first()
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=item['name'],
                    product_image=item['image_url'],
                    size=item['size'],
                    color=item['color'],
                    price=Decimal(str(item['price'])),
                    quantity=item['quantity'],
                )
                if product and product.stock >= item['quantity']:
                    product.stock -= item['quantity']
                    product.save(update_fields=['stock'])

            request.session['cart'] = {}
            request.session.modified = True
            return redirect('orders:confirmation', order_number=order.order_number)

    return render(request, 'orders/checkout.html', {
        'items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'initial': initial,
    })


def order_confirmation_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'orders/confirmation.html', {'order': order})
