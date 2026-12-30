from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from .models import Product, Category, WishlistItem, NewsletterSubscriber


def home(request):
    new_arrivals = Product.objects.filter(is_active=True, is_new_arrival=True)[:8]
    trending_products = Product.objects.filter(is_active=True, is_trending=True)[:8]
    featured_categories = Category.objects.filter(featured=True)[:4]
    women_preview = Product.objects.filter(is_active=True, collection='women')[:4]
    men_preview = Product.objects.filter(is_active=True, collection='men')[:4]
    kids_preview = Product.objects.filter(is_active=True, collection='kids')[:4]

    return render(request, 'store/home.html', {
        'new_arrivals': new_arrivals,
        'trending_products': trending_products,
        'featured_categories': featured_categories,
        'women_preview': women_preview,
        'men_preview': men_preview,
        'kids_preview': kids_preview,
    })


def shop(request):
    products = Product.objects.filter(is_active=True).select_related('category')
    categories = Category.objects.all()

    collection = request.GET.get('collection', '').strip().lower()
    category_slug = request.GET.get('category', '').strip().lower()
    search_q = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'featured').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    size_filter = request.GET.get('size', '').strip().upper()

    if collection in ('women', 'men', 'kids', 'accessories'):
        products = products.filter(collection=collection)

    if category_slug:
        products = products.filter(category__slug=category_slug)

    if search_q:
        products = products.filter(
            Q(name__icontains=search_q) |
            Q(description__icontains=search_q) |
            Q(category__name__icontains=search_q) |
            Q(collection__icontains=search_q)
        )

    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass

    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass

    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')
    elif sort == 'trending':
        products = products.order_by('-is_trending', '-created_at')
    else:
        products = products.order_by('-is_featured', '-created_at')

    # Size filter (JSONField filtering done cleanly in Python for SQLite compatibility)
    if size_filter:
        products = [p for p in products if size_filter in (p.available_sizes or [])]

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'store/shop.html', {
        'page_obj': page_obj,
        'products': page_obj.object_list,
        'categories': categories,
        'active_collection': collection,
        'active_category': category_slug,
        'search_q': search_q,
        'active_sort': sort,
        'min_price': min_price,
        'max_price': max_price,
        'active_size': size_filter,
        'total_count': paginator.count,
        'available_sizes_list': ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = Product.objects.filter(
        is_active=True, collection=product.collection
    ).exclude(id=product.id)[:4]

    return render(request, 'store/product_detail.html', {
        'product': product,
        'related_products': related_products,
    })


def api_quick_view(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    return JsonResponse({
        'id': product.id,
        'name': product.name,
        'slug': product.slug,
        'url': product.get_absolute_url(),
        'price': float(product.price),
        'compare_at_price': float(product.compare_at_price) if product.compare_at_price else None,
        'collection': product.get_collection_display(),
        'category': product.category.name if product.category else '',
        'description': product.description,
        'image_url': product.image_url,
        'sizes': product.available_sizes or ['XS', 'S', 'M', 'L', 'XL'],
        'colors': product.available_colors or ['#111111', '#E9E2D5'],
        'stock': product.stock,
        'badge': product.get_badge_display() if product.badge else '',
    })


def api_search_suggestions(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})
    matches = Product.objects.filter(
        is_active=True
    ).filter(
        Q(name__icontains=q) |
        Q(collection__icontains=q) |
        Q(category__name__icontains=q)
    )[:6]
    results = [{
        'id': p.id,
        'name': p.name,
        'price': f"{p.price:,.0f}",
        'collection': p.get_collection_display(),
        'image_url': p.image_url,
        'url': p.get_absolute_url(),
    } for p in matches]
    return JsonResponse({'results': results})


@require_POST
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    if request.user.is_authenticated:
        item = WishlistItem.objects.filter(user=request.user, product=product).first()
        if item:
            item.delete()
            added = False
            message = f"Removed {product.name} from wishlist."
        else:
            WishlistItem.objects.create(user=request.user, product=product)
            added = True
            message = f"Saved {product.name} to wishlist."
        count = WishlistItem.objects.filter(user=request.user).count()
    else:
        wl = request.session.get('wishlist', [])
        if product.id in wl:
            wl.remove(product.id)
            added = False
            message = f"Removed {product.name} from wishlist."
        else:
            wl.append(product.id)
            added = True
            message = f"Saved {product.name} to wishlist."
        request.session['wishlist'] = wl
        request.session.modified = True
        count = len(wl)

    return JsonResponse({'added': added, 'count': count, 'message': message})


def wishlist_view(request):
    if request.user.is_authenticated:
        products = Product.objects.filter(wishlisted_by__user=request.user, is_active=True)
    else:
        wl = request.session.get('wishlist', [])
        products = Product.objects.filter(id__in=wl, is_active=True)
    return render(request, 'store/wishlist.html', {'products': products})


@require_POST
def newsletter_subscribe(request):
    email = request.POST.get('email', '').strip().lower()
    if not email or '@' not in email:
        return JsonResponse({'ok': False, 'message': 'Please enter a valid email address.'}, status=400)
    sub, created = NewsletterSubscriber.objects.get_or_create(email=email)
    if created:
        return JsonResponse({'ok': True, 'message': 'Welcome to STYLEHUB. You are subscribed to our editorial newsletter.'})
    return JsonResponse({'ok': True, 'message': 'You are already subscribed to STYLEHUB updates.'})
