from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.db.models import Sum, Count
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from store.models import Product, Category
from orders.models import Order


@staff_member_required(login_url='accounts:login')
def dashboard_overview(request):
    total_revenue = Order.objects.exclude(status='cancelled').aggregate(s=Sum('total'))['s'] or 0
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    total_customers = User.objects.filter(is_staff=False).count()
    low_stock_products = Product.objects.filter(stock__lte=10).order_by('stock')[:6]
    recent_orders = Order.objects.select_related('user').all()[:8]

    collection_stats = list(
        Product.objects.values('collection').annotate(count=Count('id')).order_by('-count')
    )
    status_stats = list(
        Order.objects.values('status').annotate(count=Count('id')).order_by('-count')
    )

    return render(request, 'dashboard/overview.html', {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'total_products': total_products,
        'total_customers': total_customers,
        'low_stock_products': low_stock_products,
        'recent_orders': recent_orders,
        'collection_stats': collection_stats,
        'status_stats': status_stats,
        'active_tab': 'overview',
    })


@staff_member_required(login_url='accounts:login')
def dashboard_products(request):
    products = Product.objects.select_related('category').all()
    categories = Category.objects.all()
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        price = request.POST.get('price', '0').strip()
        stock = request.POST.get('stock', '10').strip()
        collection = request.POST.get('collection', 'women')
        cat_id = request.POST.get('category')
        image_url = request.POST.get('image_url', '').strip()
        if name and price:
            slug = name.lower().replace(' ', '-')[:60]
            sku = f"SH-{Product.objects.count() + 101}"
            Product.objects.create(
                name=name,
                slug=f"{slug}-{Product.objects.count() + 1}",
                sku=sku,
                collection=collection,
                category_id=cat_id or None,
                description=request.POST.get('description', 'Curated STYLEHUB editorial piece.'),
                price=price,
                stock=int(stock or 10),
                image_url=image_url or 'https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?auto=format&fit=crop&w=900&q=80',
                available_sizes=['XS', 'S', 'M', 'L', 'XL'],
                available_colors=['#111111', '#E9E2D5'],
                is_new_arrival=True,
            )
            messages.success(request, f"Product '{name}' added to catalog.")
            return redirect('dashboard:products')
    return render(request, 'dashboard/products.html', {
        'products': products,
        'categories': categories,
        'active_tab': 'products',
    })


@staff_member_required(login_url='accounts:login')
@require_POST
def dashboard_update_stock(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        product.stock = max(0, int(request.POST.get('stock', product.stock)))
        product.save(update_fields=['stock'])
        messages.success(request, f"Updated stock for {product.name}.")
    except ValueError:
        messages.error(request, 'Invalid stock value.')
    return redirect('dashboard:products')


@staff_member_required(login_url='accounts:login')
def dashboard_orders(request):
    orders = Order.objects.prefetch_related('items').all()
    return render(request, 'dashboard/orders.html', {
        'orders': orders,
        'active_tab': 'orders',
    })


@staff_member_required(login_url='accounts:login')
@require_POST
def dashboard_update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    new_status = request.POST.get('status', order.status)
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save(update_fields=['status'])
        messages.success(request, f"Order {order.order_number} updated to {order.get_status_display()}.")
    return redirect('dashboard:orders')


@staff_member_required(login_url='accounts:login')
def dashboard_customers(request):
    customers = User.objects.filter(is_staff=False).annotate(order_count=Count('orders')).order_by('-date_joined')
    return render(request, 'dashboard/customers.html', {
        'customers': customers,
        'active_tab': 'customers',
    })
