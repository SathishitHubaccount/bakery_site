from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.http import JsonResponse
from .models import Product, Category, Cart, Order
from .forms import CustomUserCreationForm, CustomAuthenticationForm, ProductForm, CategoryForm
import random


# Helper functions
def get_or_create_session_key(request):
    """Get or create session key for anonymous users"""
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def is_baker(user):
    """Check if user is in baker group"""
    return user.groups.filter(name='Baker').exists()


def is_admin_user(user):
    """Check if user is superuser"""
    return user.is_superuser


# Public views
def home(request):
    """Homepage with top sellers and recommendations"""
    # Top 5 sellers
    top_sellers = Product.objects.filter(quantity__gt=0).order_by('-total_sold')[:5]
    
    # Random 5 products for recommendations
    all_products = Product.objects.filter(quantity__gt=0)
    recommended = random.sample(list(all_products), min(5, len(all_products)))
    
    # All categories for preview
    categories = Category.objects.all()[:6]
    
    context = {
        'top_sellers': top_sellers,
        'recommended': recommended,
        'categories': categories,
    }
    return render(request, 'store/home.html', context)


def category_view(request, category_id):
    """View products by category"""
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category, quantity__gt=0)
    
    context = {
        'category': category,
        'products': products,
    }
    return render(request, 'store/category.html', context)


def all_categories(request):
    """View all categories"""
    categories = Category.objects.all()
    context = {
        'categories': categories,
    }
    return render(request, 'store/all_categories.html', context)


# Authentication views
def register_view(request):
    """User registration"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'store/register.html', {'form': form})


def login_view(request):
    """Customer login"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                
                # Merge session cart with user cart
                session_key = request.session.session_key
                if session_key:
                    session_cart = Cart.objects.filter(session_key=session_key)
                    for item in session_cart:
                        user_cart, created = Cart.objects.get_or_create(
                            user=user,
                            product=item.product,
                            defaults={'quantity': item.quantity}
                        )
                        if not created:
                            user_cart.quantity += item.quantity
                            user_cart.save()
                        item.delete()
                
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'store/login.html', {'form': form})


def baker_login_view(request):
    """Baker login"""
    if request.user.is_authenticated:
        if is_baker(request.user):
            return redirect('baker_dashboard')
        else:
            logout(request)
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None and is_baker(user):
                login(request, user)
                return redirect('baker_dashboard')
            else:
                messages.error(request, 'Invalid baker credentials')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'dashboard/login.html', {'form': form, 'user_type': 'Baker'})


def admin_login_view(request):
    """Admin login"""
    if request.user.is_authenticated:
        if is_admin_user(request.user):
            return redirect('admin_analytics')
        else:
            logout(request)
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None and is_admin_user(user):
                login(request, user)
                return redirect('admin_analytics')
            else:
                messages.error(request, 'Invalid admin credentials')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'dashboard/login.html', {'form': form, 'user_type': 'Admin'})


def logout_view(request):
    """Logout"""
    logout(request)
    return redirect('home')


# Cart views
def cart_view(request):
    """View shopping cart"""
    if request.user.is_authenticated:
        cart_items = Cart.objects.filter(user=request.user)
    else:
        session_key = get_or_create_session_key(request)
        cart_items = Cart.objects.filter(session_key=session_key)
    
    total = sum(item.subtotal for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'store/cart.html', context)


def add_to_cart(request, product_id):
    """Add product to cart"""
    product = get_object_or_404(Product, id=product_id)
    
    if product.quantity < 1:
        messages.error(request, 'Sorry, this product is out of stock')
        return redirect(request.META.get('HTTP_REFERER', 'home'))
    
    if request.user.is_authenticated:
        cart_item, created = Cart.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={'quantity': 1}
        )
        if not created:
            if cart_item.quantity < product.quantity:
                cart_item.quantity += 1
                cart_item.save()
            else:
                messages.error(request, 'Cannot add more than available stock')
    else:
        session_key = get_or_create_session_key(request)
        cart_item, created = Cart.objects.get_or_create(
            session_key=session_key,
            product=product,
            defaults={'quantity': 1}
        )
        if not created:
            if cart_item.quantity < product.quantity:
                cart_item.quantity += 1
                cart_item.save()
            else:
                messages.error(request, 'Cannot add more than available stock')
    
    messages.success(request, f'{product.name} added to cart!')
    return redirect(request.META.get('HTTP_REFERER', 'home'))


def update_cart(request, item_id):
    """Update cart item quantity"""
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        
        if request.user.is_authenticated:
            cart_item = get_object_or_404(Cart, id=item_id, user=request.user)
        else:
            session_key = get_or_create_session_key(request)
            cart_item = get_object_or_404(Cart, id=item_id, session_key=session_key)
        
        if quantity > 0 and quantity <= cart_item.product.quantity:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Cart updated!')
        else:
            messages.error(request, 'Invalid quantity')
    
    return redirect('cart')


def remove_from_cart(request, item_id):
    """Remove item from cart"""
    if request.user.is_authenticated:
        cart_item = get_object_or_404(Cart, id=item_id, user=request.user)
    else:
        session_key = get_or_create_session_key(request)
        cart_item = get_object_or_404(Cart, id=item_id, session_key=session_key)
    
    cart_item.delete()
    messages.success(request, 'Item removed from cart')
    return redirect('cart')


# Order views
@login_required
def place_order(request):
    """Place order from cart"""
    cart_items = Cart.objects.filter(user=request.user)
    
    if not cart_items:
        messages.error(request, 'Your cart is empty')
        return redirect('cart')
    
    # Create orders from cart
    for item in cart_items:
        if item.product.quantity >= item.quantity:
            Order.objects.create(
                user=request.user,
                product=item.product,
                quantity=item.quantity,
                status='pending'
            )
        else:
            messages.error(request, f'Insufficient stock for {item.product.name}')
    
    # Clear cart
    cart_items.delete()
    
    messages.success(request, 'Order placed successfully! Waiting for confirmation.')
    return redirect('my_orders')


@login_required
def my_orders(request):
    """View user's orders"""
    orders = Order.objects.filter(user=request.user)
    
    context = {
        'orders': orders,
    }
    return render(request, 'store/my_orders.html', context)


# Baker dashboard views
@login_required
@user_passes_test(is_baker)
def baker_dashboard(request):
    """Baker dashboard overview"""
    total_products = Product.objects.count()
    low_stock = Product.objects.filter(quantity__lte=5).count()
    pending_orders = Order.objects.filter(status='pending').count()
    
    recent_products = Product.objects.all()[:5]
    
    context = {
        'total_products': total_products,
        'low_stock': low_stock,
        'pending_orders': pending_orders,
        'recent_products': recent_products,
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
@user_passes_test(is_baker)
def baker_products(request):
    """View all products"""
    products = Product.objects.all()
    categories = Category.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
    }
    return render(request, 'dashboard/products.html', context)


@login_required
@user_passes_test(is_baker)
def add_product(request):
    """Add new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('baker_products')
    else:
        form = ProductForm()
    
    return render(request, 'dashboard/product_form.html', {'form': form, 'action': 'Add'})


@login_required
@user_passes_test(is_baker)
def edit_product(request, product_id):
    """Edit existing product"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('baker_products')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'dashboard/product_form.html', {'form': form, 'action': 'Edit', 'product': product})


@login_required
@user_passes_test(is_baker)
def delete_product(request, product_id):
    """Delete product"""
    product = get_object_or_404(Product, id=product_id)
    product.delete()
    messages.success(request, 'Product deleted successfully!')
    return redirect('baker_products')


@login_required
@user_passes_test(is_baker)
def add_category(request):
    """Add new category"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('baker_products')
    else:
        form = CategoryForm()
    
    return render(request, 'dashboard/category_form.html', {'form': form})


@login_required
@user_passes_test(is_baker)
def baker_orders(request):
    """View and manage orders"""
    # Separate orders by status
    pending_orders = Order.objects.filter(status='pending')
    confirmed_orders = Order.objects.filter(status='confirmed')
    cancelled_orders = Order.objects.filter(status='cancelled')
    
    context = {
        'pending_orders': pending_orders,
        'confirmed_orders': confirmed_orders,
        'cancelled_orders': cancelled_orders,
    }
    return render(request, 'dashboard/orders.html', context)


@login_required
@user_passes_test(is_baker)
def confirm_order(request, order_id):
    """Confirm an order"""
    order = get_object_or_404(Order, id=order_id)
    
    if order.status == 'pending':
        try:
            order.status = 'confirmed'
            order.save()
            messages.success(request, f'Order #{order.id} confirmed!')
        except ValueError as e:
            messages.error(request, str(e))
    
    return redirect('baker_orders')


@login_required
@user_passes_test(is_baker)
def cancel_order(request, order_id):
    """Cancel an order"""
    order = get_object_or_404(Order, id=order_id)
    
    if order.status in ['pending', 'confirmed']:
        order.status = 'cancelled'
        order.save()
        messages.success(request, f'Order #{order.id} cancelled!')
    
    return redirect('baker_orders')


# Admin analytics views
@login_required
@user_passes_test(is_admin_user)
def admin_analytics(request):
    """Admin analytics dashboard"""
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    confirmed_orders = Order.objects.filter(status='confirmed').count()
    cancelled_orders = Order.objects.filter(status='cancelled').count()
    pending_orders = Order.objects.filter(status='pending').count()
    
    # Top 5 selling products
    top_sellers = Product.objects.filter(total_sold__gt=0).order_by('-total_sold')[:5]
    
    # Revenue calculation
    total_revenue = sum(order.total for order in Order.objects.filter(status='confirmed'))
    
    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'confirmed_orders': confirmed_orders,
        'cancelled_orders': cancelled_orders,
        'pending_orders': pending_orders,
        'top_sellers': top_sellers,
        'total_revenue': total_revenue,
    }
    return render(request, 'admin/analytics.html', context)
