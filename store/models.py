from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return f"{reverse('store:shop')}?category={self.slug}"


class Product(models.Model):
    COLLECTION_CHOICES = [
        ('women', 'Women'),
        ('men', 'Men'),
        ('kids', 'Kids'),
        ('accessories', 'Accessories'),
    ]

    BADGE_CHOICES = [
        ('', 'None'),
        ('new', 'New Arrival'),
        ('trending', 'Trending'),
        ('bestseller', 'Bestseller'),
        ('limited', 'Limited Edition'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    sku = models.CharField(max_length=50, unique=True)
    collection = models.CharField(max_length=20, choices=COLLECTION_CHOICES, default='women')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products')
    description = models.TextField()
    fabric_care = models.TextField(blank=True, default='Dry clean recommended. Crafted from responsibly sourced premium fabrics.')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    compare_at_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    badge = models.CharField(max_length=20, choices=BADGE_CHOICES, blank=True, default='')
    image_url = models.URLField(max_length=500)
    hover_image_url = models.URLField(max_length=500, blank=True)
    gallery_urls = models.JSONField(default=list, blank=True)
    available_sizes = models.JSONField(default=list, blank=True)
    available_colors = models.JSONField(default=list, blank=True)
    stock = models.PositiveIntegerField(default=25)
    is_featured = models.BooleanField(default=False)
    is_trending = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('store:product_detail', kwargs={'slug': self.slug})

    @property
    def discount_percent(self):
        if self.compare_at_price and self.compare_at_price > self.price:
            return int(((self.compare_at_price - self.price) / self.compare_at_price) * 100)
        return 0

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def all_images(self):
        imgs = [self.image_url]
        if self.hover_image_url and self.hover_image_url not in imgs:
            imgs.append(self.hover_image_url)
        for g in (self.gallery_urls or []):
            if g and g not in imgs:
                imgs.append(g)
        return imgs


class WishlistItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlisted_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
