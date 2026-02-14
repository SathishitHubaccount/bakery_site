"""
Sample Data Setup Script
Run this after migrations to populate your bakery with sample data.

Usage: python manage.py shell < setup_sample_data.py
"""

from django.contrib.auth.models import User, Group
from store.models import Category, Product

print("🍰 Setting up Sweet Haven Bakery with sample data...\n")

# Create Baker group and user
print("👨‍🍳 Creating Baker user...")
baker_group, created = Group.objects.get_or_create(name='Baker')
if created:
    print("   ✓ Baker group created")

baker_user, created = User.objects.get_or_create(
    username='baker',
    defaults={'password': 'pbkdf2_sha256$600000$baker123'}  # Password: baker123
)
if created:
    baker_user.set_password('baker123')
    baker_user.save()
    baker_user.groups.add(baker_group)
    print("   ✓ Baker user created (username: baker, password: baker123)")
else:
    print("   ℹ Baker user already exists")

# Create categories
print("\n📁 Creating categories...")
categories_data = [
    'Cakes',
    'Breads',
    'Pastries',
    'Cookies',
    'Cupcakes',
    'Pies',
]

categories = {}
for cat_name in categories_data:
    cat, created = Category.objects.get_or_create(name=cat_name)
    categories[cat_name] = cat
    if created:
        print(f"   ✓ Created category: {cat_name}")
    else:
        print(f"   ℹ Category exists: {cat_name}")

# Create sample products
print("\n🍞 Creating sample products...")
products_data = [
    # Cakes
    {'name': 'Chocolate Fudge Cake', 'category': 'Cakes', 'price': 45.99, 'quantity': 10},
    {'name': 'Vanilla Birthday Cake', 'category': 'Cakes', 'price': 42.50, 'quantity': 8},
    {'name': 'Red Velvet Cake', 'category': 'Cakes', 'price': 48.00, 'quantity': 6},
    {'name': 'Carrot Cake', 'category': 'Cakes', 'price': 38.99, 'quantity': 12},
    
    # Breads
    {'name': 'Sourdough Loaf', 'category': 'Breads', 'price': 6.50, 'quantity': 30},
    {'name': 'French Baguette', 'category': 'Breads', 'price': 4.99, 'quantity': 40},
    {'name': 'Whole Wheat Bread', 'category': 'Breads', 'price': 5.50, 'quantity': 25},
    {'name': 'Cinnamon Raisin Bread', 'category': 'Breads', 'price': 7.25, 'quantity': 20},
    
    # Pastries
    {'name': 'Croissant', 'category': 'Pastries', 'price': 3.50, 'quantity': 50},
    {'name': 'Pain au Chocolat', 'category': 'Pastries', 'price': 4.25, 'quantity': 45},
    {'name': 'Danish Pastry', 'category': 'Pastries', 'price': 4.75, 'quantity': 35},
    {'name': 'Apple Turnover', 'category': 'Pastries', 'price': 4.50, 'quantity': 30},
    
    # Cookies
    {'name': 'Chocolate Chip Cookies', 'category': 'Cookies', 'price': 12.99, 'quantity': 60},
    {'name': 'Oatmeal Raisin Cookies', 'category': 'Cookies', 'price': 11.50, 'quantity': 55},
    {'name': 'Sugar Cookies', 'category': 'Cookies', 'price': 10.99, 'quantity': 50},
    {'name': 'Double Chocolate Cookies', 'category': 'Cookies', 'price': 13.50, 'quantity': 45},
    
    # Cupcakes
    {'name': 'Vanilla Cupcakes (6 pack)', 'category': 'Cupcakes', 'price': 18.99, 'quantity': 25},
    {'name': 'Chocolate Cupcakes (6 pack)', 'category': 'Cupcakes', 'price': 19.99, 'quantity': 20},
    {'name': 'Red Velvet Cupcakes (6 pack)', 'category': 'Cupcakes', 'price': 21.50, 'quantity': 18},
    {'name': 'Lemon Cupcakes (6 pack)', 'category': 'Cupcakes', 'price': 19.50, 'quantity': 22},
    
    # Pies
    {'name': 'Apple Pie', 'category': 'Pies', 'price': 24.99, 'quantity': 15},
    {'name': 'Pumpkin Pie', 'category': 'Pies', 'price': 22.50, 'quantity': 12},
    {'name': 'Pecan Pie', 'category': 'Pies', 'price': 26.99, 'quantity': 10},
    {'name': 'Cherry Pie', 'category': 'Pies', 'price': 23.99, 'quantity': 14},
]

for product_data in products_data:
    product, created = Product.objects.get_or_create(
        name=product_data['name'],
        defaults={
            'category': categories[product_data['category']],
            'price': product_data['price'],
            'quantity': product_data['quantity'],
        }
    )
    if created:
        print(f"   ✓ Created product: {product_data['name']}")
    else:
        print(f"   ℹ Product exists: {product_data['name']}")

# Add some sales data to make top sellers work
print("\n📊 Adding sample sales data...")
top_products = Product.objects.filter(name__in=[
    'Chocolate Chip Cookies',
    'French Baguette',
    'Croissant',
    'Chocolate Fudge Cake',
    'Sourdough Loaf'
])

for product in top_products:
    product.total_sold = 50 + (hash(product.name) % 100)
    product.save()
    print(f"   ✓ Added sales data to: {product.name}")

print("\n✅ Sample data setup complete!")
print("\n📝 Summary:")
print(f"   Categories: {Category.objects.count()}")
print(f"   Products: {Product.objects.count()}")
print(f"   Users: {User.objects.count()}")
print("\n🎉 Your bakery is ready to go!")
print("\nDefault credentials:")
print("   Baker - username: baker, password: baker123")
print("   Admin - use your superuser credentials")
