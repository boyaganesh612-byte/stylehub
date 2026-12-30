from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_overview, name='overview'),
    path('products/', views.dashboard_products, name='products'),
    path('products/<int:product_id>/stock/', views.dashboard_update_stock, name='update_stock'),
    path('orders/', views.dashboard_orders, name='orders'),
    path('orders/<int:order_id>/status/', views.dashboard_update_order_status, name='update_order_status'),
    path('customers/', views.dashboard_customers, name='customers'),
]
