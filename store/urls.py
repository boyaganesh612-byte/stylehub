from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', views.shop, name='shop'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('api/quick-view/<int:product_id>/', views.api_quick_view, name='api_quick_view'),
    path('api/search/', views.api_search_suggestions, name='api_search'),
    path('api/wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='api_wishlist_toggle'),
    path('api/newsletter/', views.newsletter_subscribe, name='api_newsletter'),
]
