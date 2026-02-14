from django.urls import path
from . import views

urlpatterns = [
    # Public pages
    path('', views.home, name='home'),
    path('categories/', views.all_categories, name='all_categories'),
    path('category/<int:category_id>/', views.category_view, name='category'),
    
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('baker-login/', views.baker_login_view, name='baker_login'),
    path('admin-login/', views.admin_login_view, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('update-cart/<int:item_id>/', views.update_cart, name='update_cart'),
    path('remove-from-cart/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    
    # Orders
    path('place-order/', views.place_order, name='place_order'),
    path('my-orders/', views.my_orders, name='my_orders'),
    
    # Baker dashboard
    path('baker/dashboard/', views.baker_dashboard, name='baker_dashboard'),
    path('baker/products/', views.baker_products, name='baker_products'),
    path('baker/products/add/', views.add_product, name='add_product'),
    path('baker/products/edit/<int:product_id>/', views.edit_product, name='edit_product'),
    path('baker/products/delete/<int:product_id>/', views.delete_product, name='delete_product'),
    path('baker/category/add/', views.add_category, name='add_category'),
    path('baker/orders/', views.baker_orders, name='baker_orders'),
    path('baker/orders/confirm/<int:order_id>/', views.confirm_order, name='confirm_order'),
    path('baker/orders/cancel/<int:order_id>/', views.cancel_order, name='cancel_order'),
    
    # Admin analytics
    path('analytics/', views.admin_analytics, name='admin_analytics'),
]
