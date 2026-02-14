from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from store.models import Category, Product


class Command(BaseCommand):
    help = 'Set up the bakery with sample data and default users'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('🍰 Setting up Sweet Haven Bakery...\n'))

        # Create Baker group and user
        self.stdout.write('👨‍🍳 Creating Baker user...')
        baker_group, created = Group.objects.get_or_create(name='Baker')
        
        baker_user, created = User.objects.get_or_create(
            username='baker'
        )
        if created:
            baker_user.set_password('baker123')
            baker_user.save()
            baker_user.groups.add(baker_group)
            self.stdout.write(self.style.SUCCESS('   ✓ Baker user created (username: baker, password: baker123)'))
        else:
            self.stdout.write(self.style.WARNING('   ℹ Baker user already exists'))

        # Create categories
        self.stdout.write('\n📁 Creating categories...')
        categories_data = ['Cakes', 'Breads', 'Pastries', 'Cookies', 'Cupcakes', 'Pies']
        
        categories = {}
        for cat_name in categories_data:
            cat, created = Category.objects.get_or_create(name=cat_name)
            categories[cat_name] = cat
            if created:
                self.stdout.write(self.style.SUCCESS(f'   ✓ Created category: {cat_name}'))

        # Create sample products
        self.stdout.write('\n🍞 Creating sample products...')
        products_data = [
            {'name': 'Chocolate Fudge Cake', 'category': 'Cakes', 'price': 45.99, 'quantity': 10},
            {'name': 'Vanilla Birthday Cake', 'category': 'Cakes', 'price': 42.50, 'quantity': 8},
            {'name': 'Sourdough Loaf', 'category': 'Breads', 'price': 6.50, 'quantity': 30},
            {'name': 'French Baguette', 'category': 'Breads', 'price': 4.99, 'quantity': 40},
            {'name': 'Croissant', 'category': 'Pastries', 'price': 3.50, 'quantity': 50},
            {'name': 'Pain au Chocolat', 'category': 'Pastries', 'price': 4.25, 'quantity': 45},
            {'name': 'Chocolate Chip Cookies', 'category': 'Cookies', 'price': 12.99, 'quantity': 60},
            {'name': 'Oatmeal Raisin Cookies', 'category': 'Cookies', 'price': 11.50, 'quantity': 55},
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
                self.stdout.write(self.style.SUCCESS(f'   ✓ Created: {product_data["name"]}'))

        # Add sample sales
        self.stdout.write('\n📊 Adding sample sales data...')
        for product in Product.objects.all()[:5]:
            product.total_sold = 25
            product.save()

        self.stdout.write(self.style.SUCCESS('\n✅ Setup complete!'))
        self.stdout.write(f'\n📝 Summary:')
        self.stdout.write(f'   Categories: {Category.objects.count()}')
        self.stdout.write(f'   Products: {Product.objects.count()}')
        self.stdout.write('\n🎉 Your bakery is ready!')
        self.stdout.write('\nDefault credentials:')
        self.stdout.write('   Baker - username: baker, password: baker123')
