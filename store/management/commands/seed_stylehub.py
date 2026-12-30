from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from decimal import Decimal
from store.models import Category, Product
from accounts.models import UserProfile
from orders.models import Order, OrderItem


class Command(BaseCommand):
    help = 'Seed STYLEHUB with curated international fashion categories, products, and sample orders.'

    def handle(self, *args, **options):
        categories_data = [
            {
                'name': 'Outerwear',
                'slug': 'outerwear',
                'description': 'Architectural coats, tailored blazers, and sculptural trench silhouettes.',
                'image_url': 'https://images.unsplash.com/photo-1539533018447-63fcce2678e3?auto=format&fit=crop&w=900&q=85',
                'featured': True,
                'order': 1,
            },
            {
                'name': 'Dresses',
                'slug': 'dresses',
                'description': 'Fluid eveningwear, minimalist slip dresses, and linen day silhouettes.',
                'image_url': 'https://images.unsplash.com/photo-1595777457583-95e059d581b8?auto=format&fit=crop&w=900&q=85',
                'featured': True,
                'order': 2,
            },
            {
                'name': 'Tailoring',
                'slug': 'tailoring',
                'description': 'Precision-cut suits, pleated trousers, and crisp poplin shirting.',
                'image_url': 'https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=900&q=85',
                'featured': True,
                'order': 3,
            },
            {
                'name': 'Knitwear',
                'slug': 'knitwear',
                'description': 'Fine merino layers, relaxed cashmere silhouettes, and brushed cotton knits.',
                'image_url': 'https://images.unsplash.com/photo-1576566588028-4147f3842f27?auto=format&fit=crop&w=900&q=85',
                'featured': True,
                'order': 4,
            },
            {
                'name': 'Accessories',
                'slug': 'accessories',
                'description': 'Italian leather totes, minimalist eyewear, and sculptural hardware.',
                'image_url': 'https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=900&q=85',
                'featured': False,
                'order': 5,
            },
        ]

        cat_map = {}
        for c in categories_data:
            obj, _ = Category.objects.update_or_create(slug=c['slug'], defaults=c)
            cat_map[c['slug']] = obj

        products_data = [
            # WOMEN
            {
                'name': 'Atelier Wool Belted Trench',
                'slug': 'atelier-wool-belted-trench',
                'sku': 'SH-W-101',
                'collection': 'women',
                'category': cat_map['outerwear'],
                'description': 'Double-faced virgin wool trench coat with architectural storm flaps, tonal horn buttons, and an elongated tie belt.',
                'price': Decimal('8490.00'),
                'compare_at_price': Decimal('10990.00'),
                'badge': 'new',
                'image_url': 'https://images.unsplash.com/photo-1544022613-e87ca75a784a?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1551488831-00ddcb6c6bd3?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['XS', 'S', 'M', 'L'],
                'available_colors': ['#E9E2D5', '#111111', '#77736B'],
                'stock': 18,
                'is_featured': True,
                'is_trending': True,
                'is_new_arrival': True,
            },
            {
                'name': 'Ivory Silk Column Dress',
                'slug': 'ivory-silk-column-dress',
                'sku': 'SH-W-102',
                'collection': 'women',
                'category': cat_map['dresses'],
                'description': 'Cut on the bias from pure mulberry silk satin for a fluid drape that catches light effortlessly from day to evening.',
                'price': Decimal('6990.00'),
                'compare_at_price': None,
                'badge': 'bestseller',
                'image_url': 'https://images.unsplash.com/photo-1515372039744-b8f02a3ae446?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1496747611176-843222e1e57c?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['XS', 'S', 'M', 'L'],
                'available_colors': ['#FFFFFF', '#111111', '#E9E2D5'],
                'stock': 14,
                'is_featured': True,
                'is_trending': True,
                'is_new_arrival': True,
            },
            {
                'name': 'Sculpted Linen Blazer',
                'slug': 'sculpted-linen-blazer',
                'sku': 'SH-W-103',
                'collection': 'women',
                'category': cat_map['tailoring'],
                'description': 'Relaxed single-breasted blazer tailored in breathable Belgian linen with softly padded shoulders and peak lapels.',
                'price': Decimal('5490.00'),
                'compare_at_price': Decimal('6490.00'),
                'badge': 'trending',
                'image_url': 'https://images.unsplash.com/photo-1591047139829-d91aecb6caea?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1525507119028-ed4c629a60a3?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['XS', 'S', 'M', 'L', 'XL'],
                'available_colors': ['#E9E2D5', '#111111'],
                'stock': 8,
                'is_featured': True,
                'is_trending': True,
                'is_new_arrival': True,
            },
            {
                'name': 'Cashmere Ribbed Turtleneck',
                'slug': 'cashmere-ribbed-turtleneck',
                'sku': 'SH-W-104',
                'collection': 'women',
                'category': cat_map['knitwear'],
                'description': 'Ultra-soft two-ply cashmere knit featuring a high ribbed collar and gently dropped shoulder seams.',
                'price': Decimal('4290.00'),
                'compare_at_price': None,
                'badge': 'new',
                'image_url': 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1576566588028-4147f3842f27?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['XS', 'S', 'M', 'L'],
                'available_colors': ['#F7F5F0', '#77736B', '#111111'],
                'stock': 22,
                'is_featured': False,
                'is_trending': True,
                'is_new_arrival': True,
            },
            # MEN
            {
                'name': 'Noir Overcoat in Brushed Wool',
                'slug': 'noir-overcoat-brushed-wool',
                'sku': 'SH-M-201',
                'collection': 'men',
                'category': cat_map['outerwear'],
                'description': 'Minimalist full-length overcoat crafted from brushed Italian wool blend with concealed placket and clean welt pockets.',
                'price': Decimal('9290.00'),
                'compare_at_price': Decimal('11490.00'),
                'badge': 'limited',
                'image_url': 'https://images.unsplash.com/photo-1593030761757-71fae45fa0e7?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['S', 'M', 'L', 'XL', 'XXL'],
                'available_colors': ['#111111', '#77736B'],
                'stock': 9,
                'is_featured': True,
                'is_trending': True,
                'is_new_arrival': True,
            },
            {
                'name': 'Relaxed Pleated Wool Trousers',
                'slug': 'relaxed-pleated-wool-trousers',
                'sku': 'SH-M-202',
                'collection': 'men',
                'category': cat_map['tailoring'],
                'description': 'Double-pleated tailored trousers in fluid tropical wool with a tapered leg and extended waist tab.',
                'price': Decimal('3990.00'),
                'compare_at_price': None,
                'badge': 'bestseller',
                'image_url': 'https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1617137968427-85924c800a22?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['S', 'M', 'L', 'XL'],
                'available_colors': ['#111111', '#E9E2D5', '#77736B'],
                'stock': 30,
                'is_featured': True,
                'is_trending': False,
                'is_new_arrival': True,
            },
            {
                'name': 'Minimalist Leather Overshirt',
                'slug': 'minimalist-leather-overshirt',
                'sku': 'SH-M-203',
                'collection': 'men',
                'category': cat_map['outerwear'],
                'description': 'Supple matte calfskin overshirt with tonal snap fastenings, sharp collar, and breathable cupro lining.',
                'price': Decimal('11990.00'),
                'compare_at_price': None,
                'badge': 'trending',
                'image_url': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1521223890158-f9f7c3d5d504?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['M', 'L', 'XL'],
                'available_colors': ['#111111', '#77736B'],
                'stock': 6,
                'is_featured': True,
                'is_trending': True,
                'is_new_arrival': False,
            },
            {
                'name': 'Merino Crewneck Essential',
                'slug': 'merino-crewneck-essential',
                'sku': 'SH-M-204',
                'collection': 'men',
                'category': cat_map['knitwear'],
                'description': 'Fine-gauge extra-fine merino sweater designed for effortless layering under tailored coats or worn solo.',
                'price': Decimal('3490.00'),
                'compare_at_price': Decimal('4290.00'),
                'badge': 'new',
                'image_url': 'https://images.unsplash.com/photo-1617127365659-c47fa864d8bc?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1516257984-b1b4d707412e?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['S', 'M', 'L', 'XL', 'XXL'],
                'available_colors': ['#E9E2D5', '#111111', '#F7F5F0'],
                'stock': 24,
                'is_featured': False,
                'is_trending': True,
                'is_new_arrival': True,
            },
            # KIDS
            {
                'name': 'Junior Organic Cotton Knit Set',
                'slug': 'junior-organic-cotton-knit-set',
                'sku': 'SH-K-301',
                'collection': 'kids',
                'category': cat_map['knitwear'],
                'description': 'Two-piece breathable organic cotton set in soft oatmeal beige for all-day comfort and timeless styling.',
                'price': Decimal('2490.00'),
                'compare_at_price': None,
                'badge': 'new',
                'image_url': 'https://images.unsplash.com/photo-1519238263530-99bdd11df2ea?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1503919545889-aef636e10ad4?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['XS', 'S', 'M', 'L'],
                'available_colors': ['#E9E2D5', '#FFFFFF'],
                'stock': 20,
                'is_featured': True,
                'is_trending': False,
                'is_new_arrival': True,
            },
            {
                'name': 'Heritage Corduroy Jacket',
                'slug': 'heritage-corduroy-jacket',
                'sku': 'SH-K-302',
                'collection': 'kids',
                'category': cat_map['outerwear'],
                'description': 'Warm-lined fine-wale corduroy jacket with wooden buttons and relaxed cuffs for effortless weekend dressing.',
                'price': Decimal('2990.00'),
                'compare_at_price': Decimal('3490.00'),
                'badge': 'bestseller',
                'image_url': 'https://images.unsplash.com/photo-1518831959646-742c3a14ebf7?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1471286174890-9c112ffca5b4?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['XS', 'S', 'M', 'L'],
                'available_colors': ['#E9E2D5', '#77736B', '#111111'],
                'stock': 16,
                'is_featured': False,
                'is_trending': True,
                'is_new_arrival': True,
            },
            # ACCESSORIES
            {
                'name': 'Structured Calfskin Tote',
                'slug': 'structured-calfskin-tote',
                'sku': 'SH-A-401',
                'collection': 'accessories',
                'category': cat_map['accessories'],
                'description': 'Architectural everyday tote handcrafted from full-grain Italian leather with suede interior and brushed brass feet.',
                'price': Decimal('7490.00'),
                'compare_at_price': None,
                'badge': 'trending',
                'image_url': 'https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['OS'],
                'available_colors': ['#111111', '#E9E2D5'],
                'stock': 12,
                'is_featured': True,
                'is_trending': True,
                'is_new_arrival': False,
            },
            {
                'name': 'Minimalist Acetate Sunglasses',
                'slug': 'minimalist-acetate-sunglasses',
                'sku': 'SH-A-402',
                'collection': 'accessories',
                'category': cat_map['accessories'],
                'description': 'Hand-polished tortoiseshell and obsidian acetate frames fitted with 100% UV-protective polarized lenses.',
                'price': Decimal('3290.00'),
                'compare_at_price': Decimal('3990.00'),
                'badge': 'new',
                'image_url': 'https://images.unsplash.com/photo-1511499767150-a48a237f0083?auto=format&fit=crop&w=900&q=85',
                'hover_image_url': 'https://images.unsplash.com/photo-1572635196237-14b3f281503f?auto=format&fit=crop&w=900&q=85',
                'available_sizes': ['OS'],
                'available_colors': ['#111111', '#77736B'],
                'stock': 28,
                'is_featured': False,
                'is_trending': True,
                'is_new_arrival': True,
            },
        ]

        created_products = []
        for p in products_data:
            obj, _ = Product.objects.update_or_create(slug=p['slug'], defaults=p)
            created_products.append(obj)

        # Create demo customer account if not present
        demo_user, created = User.objects.get_or_create(
            username='elena',
            defaults={
                'email': 'elena@stylehub.com',
                'first_name': 'Elena',
                'last_name': 'Vance',
            }
        )
        if created:
            demo_user.set_password('stylehub123')
            demo_user.save()
            UserProfile.objects.get_or_create(
                user=demo_user,
                defaults={
                    'phone': '+91 98765 43210',
                    'address': '42 MG Road, Atelier Residency',
                    'city': 'Bengaluru',
                    'state': 'Karnataka',
                    'postal_code': '560001',
                    'country': 'India',
                }
            )

        # Seed a couple of sample orders for the dashboard
        if Order.objects.count() == 0 and created_products:
            order1 = Order.objects.create(
                user=demo_user,
                full_name='Elena Vance',
                email='elena@stylehub.com',
                phone='+91 98765 43210',
                address='42 MG Road, Atelier Residency',
                city='Bengaluru',
                state='Karnataka',
                postal_code='560001',
                country='India',
                payment_method='card',
                status='delivered',
                subtotal=created_products[0].price + created_products[1].price,
                shipping=Decimal('0.00'),
                total=created_products[0].price + created_products[1].price,
            )
            OrderItem.objects.create(
                order=order1,
                product=created_products[0],
                product_name=created_products[0].name,
                product_image=created_products[0].image_url,
                size='M',
                color='#E9E2D5',
                price=created_products[0].price,
                quantity=1,
            )
            OrderItem.objects.create(
                order=order1,
                product=created_products[1],
                product_name=created_products[1].name,
                product_image=created_products[1].image_url,
                size='S',
                color='#FFFFFF',
                price=created_products[1].price,
                quantity=1,
            )

            order2 = Order.objects.create(
                user=demo_user,
                full_name='Marcus Sterling',
                email='marcus@stylehub.com',
                phone='+91 91234 56789',
                address='18 Linking Road, Bandra West',
                city='Mumbai',
                state='Maharashtra',
                postal_code='400050',
                country='India',
                payment_method='cod',
                status='shipped',
                subtotal=created_products[4].price,
                shipping=Decimal('0.00'),
                total=created_products[4].price,
            )
            OrderItem.objects.create(
                order=order2,
                product=created_products[4],
                product_name=created_products[4].name,
                product_image=created_products[4].image_url,
                size='L',
                color='#111111',
                price=created_products[4].price,
                quantity=1,
            )

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {Category.objects.count()} categories, {Product.objects.count()} products, {Order.objects.count()} orders.'
        ))
{
    'name': 'Streetwear',
    'slug': 'streetwear',  # lowercase, no spaces
    'description': 'Relaxed everyday streetwear silhouettes.',
    'image_url': 'https://your-image-url-here.jpg',
    'featured': True,
    'order': 6,
},