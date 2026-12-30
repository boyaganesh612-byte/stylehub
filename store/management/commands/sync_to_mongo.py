from django.core.management.base import BaseCommand
from stylehub_project.db_mongo import get_mongo_db
from store.models import Category, Product, NewsletterSubscriber
from orders.models import Order


class Command(BaseCommand):
    help = 'Sync STYLEHUB categories, products, orders, and subscribers to MongoDB Atlas.'

    def handle(self, *args, **options):
        db = get_mongo_db()
        if db is None:
            self.stderr.write(self.style.ERROR('MongoDB Atlas is not connected. Check MONGO_URI in .env.'))
            return

        # Sync Categories
        cat_col = db['categories']
        for c in Category.objects.all():
            cat_col.update_one(
                {'slug': c.slug},
                {'$set': {
                    'name': c.name,
                    'slug': c.slug,
                    'description': c.description,
                    'image_url': c.image_url,
                    'featured': c.featured,
                    'order': c.order,
                }},
                upsert=True,
            )

        # Sync Products
        prod_col = db['products']
        for p in Product.objects.select_related('category').all():
            prod_col.update_one(
                {'sku': p.sku},
                {'$set': {
                    'name': p.name,
                    'slug': p.slug,
                    'sku': p.sku,
                    'collection': p.collection,
                    'category': p.category.name if p.category else None,
                    'description': p.description,
                    'fabric_care': p.fabric_care,
                    'price': float(p.price),
                    'compare_at_price': float(p.compare_at_price) if p.compare_at_price else None,
                    'badge': p.badge,
                    'image_url': p.image_url,
                    'hover_image_url': p.hover_image_url,
                    'available_sizes': p.available_sizes,
                    'available_colors': p.available_colors,
                    'stock': p.stock,
                    'is_featured': p.is_featured,
                    'is_trending': p.is_trending,
                    'is_new_arrival': p.is_new_arrival,
                    'is_active': p.is_active,
                    'created_at': p.created_at,
                }},
                upsert=True,
            )

        # Sync Orders
        ord_col = db['orders']
        for o in Order.objects.prefetch_related('items').all():
            ord_col.update_one(
                {'order_number': o.order_number},
                {'$set': {
                    'order_number': o.order_number,
                    'full_name': o.full_name,
                    'email': o.email,
                    'phone': o.phone,
                    'address': o.address,
                    'city': o.city,
                    'state': o.state,
                    'postal_code': o.postal_code,
                    'country': o.country,
                    'payment_method': o.payment_method,
                    'status': o.status,
                    'subtotal': float(o.subtotal),
                    'shipping': float(o.shipping),
                    'total': float(o.total),
                    'notes': o.notes,
                    'created_at': o.created_at,
                    'items': [
                        {
                            'product_name': item.product_name,
                            'product_image': item.product_image,
                            'size': item.size,
                            'color': item.color,
                            'price': float(item.price),
                            'quantity': item.quantity,
                        }
                        for item in o.items.all()
                    ],
                }},
                upsert=True,
            )

        # Sync Newsletter Subscribers
        sub_col = db['newsletter_subscribers']
        for s in NewsletterSubscriber.objects.all():
            sub_col.update_one(
                {'email': s.email},
                {'$set': {'email': s.email, 'subscribed_at': s.subscribed_at}},
                upsert=True,
            )

        self.stdout.write(self.style.SUCCESS(
            f"Synced to MongoDB Atlas '{db.name}': "
            f"{cat_col.count_documents({})} categories, "
            f"{prod_col.count_documents({})} products, "
            f"{ord_col.count_documents({})} orders, "
            f"{sub_col.count_documents({})} subscribers."
        ))
