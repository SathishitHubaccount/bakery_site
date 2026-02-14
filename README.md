# 🍰 Sweet Haven Bakery - Complete Bakery Management System

A modern, full-featured bakery website with customer store and baker/admin dashboards. Built with Django, featuring beautiful UI, automatic inventory management, and zero-cost deployment options.

## ✨ Features

### Customer Features
- Browse products without login
- View products by category
- Add items to cart (works for guests and logged-in users)
- User registration and authentication
- Place orders (requires login)
- View order history with status tracking
- Responsive, mobile-first design

### Baker Dashboard
- View comprehensive dashboard with metrics
- Add, edit, and delete products
- Upload product images
- Create and manage categories
- Update stock manually
- View all orders organized by status
- Confirm or cancel orders
- Automatic inventory updates

### Admin Analytics
- Total products and orders overview
- Confirmed, pending, and cancelled order counts
- Top 5 selling products
- Total revenue calculation
- Visual charts with Chart.js
- Order status distribution

### Automatic Inventory Management
- Confirmed order → stock decreases, total_sold increases
- Cancelled order (from confirmed) → stock increases, total_sold decreases
- Cancelled order (from pending) → no stock changes
- Prevents negative inventory

## 🛠️ Technology Stack

- **Backend**: Django 5.0.1
- **Database**: SQLite (included)
- **Frontend**: HTML5, CSS3, JavaScript
- **CSS Framework**: Bootstrap 5
- **Fonts**: Google Fonts (Quicksand, Playfair Display)
- **Icons**: Bootstrap Icons
- **Charts**: Chart.js
- **Image Processing**: Pillow

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## 🚀 Installation & Setup

### 1. Clone or Download the Project

```bash
# If using git
git clone <repository-url>
cd bakery_site

# Or extract the downloaded zip file
cd bakery_site
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Enter your desired username and password. This will be your admin account.

### 6. Create Baker User

```bash
python manage.py shell
```

Then in the Python shell:

```python
from django.contrib.auth.models import User, Group

# Create Baker group
baker_group, created = Group.objects.get_or_create(name='Baker')

# Create baker user
baker = User.objects.create_user(username='baker', password='baker123')
baker.groups.add(baker_group)
baker.save()

exit()
```

### 7. Run Development Server

```bash
python manage.py runserver
```

Visit: `http://127.0.0.1:8000/`

## 👥 Default Login Credentials

### Admin (created in step 5)
- Username: (your chosen username)
- Password: (your chosen password)
- Access: Admin Analytics Dashboard

### Baker (created in step 6)
- Username: `baker`
- Password: `baker123`
- Access: Baker Dashboard

### Customer
- Register a new account on the website
- Or create via Django admin

## 📁 Project Structure

```
bakery_site/
├── bakery_site/          # Project settings
│   ├── settings.py       # Django settings
│   ├── urls.py          # Main URL configuration
│   ├── wsgi.py          # WSGI config
│   └── asgi.py          # ASGI config
├── store/               # Main application
│   ├── models.py        # Database models
│   ├── views.py         # View logic
│   ├── urls.py          # URL routing
│   ├── forms.py         # Django forms
│   ├── admin.py         # Admin configuration
│   ├── templates/       # HTML templates
│   │   ├── store/       # Customer templates
│   │   ├── dashboard/   # Baker templates
│   │   └── admin/       # Admin templates
│   └── static/          # Static files
│       └── css/
│           └── styles.css
├── media/               # Uploaded images
│   └── products/        # Product images
├── manage.py            # Django management
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## 🎨 Using the System

### As a Customer

1. **Browse Products**
   - Visit homepage to see top sellers and recommendations
   - Click "Categories" to browse by category
   - No login required

2. **Add to Cart**
   - Click "Add to Cart" on any product
   - Works without login (uses session)

3. **Place Order**
   - Go to Cart
   - Click "Login to Checkout" if not logged in
   - After login, click "Place Order"
   - View orders in "My Orders"

### As a Baker

1. **Login**
   - Click "Baker" button in navigation
   - Use baker credentials

2. **Manage Products**
   - Dashboard → Products
   - Add new products with images
   - Edit existing products
   - Update stock quantities

3. **Manage Categories**
   - Click "Add Category"
   - Create product categories

4. **Handle Orders**
   - Dashboard → Orders
   - View pending orders (highlighted)
   - Confirm orders (reduces stock automatically)
   - Cancel orders (restores stock if already confirmed)

### As an Admin

1. **Login**
   - Click "Admin" button in navigation
   - Use superuser credentials

2. **View Analytics**
   - See total products and orders
   - View top 5 selling products
   - Track revenue from confirmed orders
   - See order status distribution chart

## 🔧 Database Models

### Category
- name (unique)

### Product
- name
- category (ForeignKey)
- price
- quantity (stock)
- image (ImageField)
- total_sold (auto-updated)

### Cart
- user (or session_key for guests)
- product
- quantity

### Order
- user
- product
- quantity
- status (pending/confirmed/cancelled)
- created_at

## 🎯 Key Features Explained

### Automatic Inventory Management

The system automatically handles inventory when order status changes:

```python
# When order is confirmed:
product.quantity -= order.quantity
product.total_sold += order.quantity

# When confirmed order is cancelled:
product.quantity += order.quantity
product.total_sold -= order.quantity
```

### Guest Cart System

Anonymous users can add items to cart using session keys. When they log in, their session cart automatically merges with their user cart.

### Top Sellers Algorithm

Products are ranked by `total_sold` field, which automatically increments when orders are confirmed.

## 🌐 Deployment

### Option 1: Render (Free Tier)

1. Create account on [Render.com](https://render.com)

2. Create new Web Service:
   - Connect your Git repository
   - Or upload files directly

3. Configure:
   ```
   Build Command: pip install -r requirements.txt && python manage.py migrate
   Start Command: gunicorn bakery_site.wsgi:application
   ```

4. Add to `requirements.txt`:
   ```
   gunicorn==21.2.0
   ```

5. Update `settings.py`:
   ```python
   ALLOWED_HOSTS = ['*']  # Or your specific domain
   
   # For production
   DEBUG = False
   ```

6. Set environment variable:
   ```
   DJANGO_SETTINGS_MODULE=bakery_site.settings
   ```

### Option 2: PythonAnywhere (Free Tier)

1. Create account on [PythonAnywhere.com](https://www.pythonanywhere.com)

2. Upload your project files

3. Create virtual environment:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 bakery
   pip install -r requirements.txt
   ```

4. Configure WSGI file in Web tab

5. Set static files:
   - URL: `/static/`
   - Directory: `/home/yourusername/bakery_site/staticfiles/`

6. Set media files:
   - URL: `/media/`
   - Directory: `/home/yourusername/bakery_site/media/`

7. Reload web app

### Static Files for Production

Before deploying:

```bash
python manage.py collectstatic
```

## 🔒 Security Notes

**For Production:**

1. Change SECRET_KEY in settings.py
2. Set DEBUG = False
3. Update ALLOWED_HOSTS with your domain
4. Use environment variables for sensitive data
5. Enable HTTPS
6. Set secure cookie settings

## 🐛 Troubleshooting

### Images not loading
- Check MEDIA_URL and MEDIA_ROOT in settings.py
- Ensure media folder has write permissions
- For production, configure static/media file serving

### Database errors
- Delete db.sqlite3 and run migrations again
- Check model definitions match

### "No such table" errors
- Run: `python manage.py migrate`

### Permission denied on media folder
```bash
# Linux/Mac
chmod -R 755 media/

# Windows: Right-click → Properties → Security
```

## 📱 Responsive Design

The website is fully responsive and works on:
- Desktop (1920px+)
- Laptop (1366px - 1920px)
- Tablet (768px - 1365px)
- Mobile (320px - 767px)

## 🎨 Customization

### Change Colors

Edit `store/static/css/styles.css`:

```css
:root {
    --cream: #FFF6E9;        /* Background */
    --soft-brown: #6B4F4F;   /* Text */
    --warm-pink: #F7C8C8;    /* Primary color */
    --accent-yellow: #FFD93D; /* Accent */
}
```

### Change Fonts

Update in `base.html`:

```html
<link href="https://fonts.googleapis.com/css2?family=YOUR_FONT&display=swap" rel="stylesheet">
```

### Modify Logo

Edit in `base.html`:

```html
<a class="navbar-brand" href="{% url 'home' %}">
    <i class="bi bi-YOUR-ICON"></i> Your Brand Name
</a>
```

## 📊 Sample Data

To add sample products:

1. Login as baker
2. Add categories: Cakes, Breads, Pastries, Cookies
3. Add products with prices and images
4. Set stock quantities

Or use Django admin for bulk operations.

## 🤝 Contributing

Feel free to fork and customize for your needs!

## 📄 License

This project is open source and available for personal and commercial use.

## 💡 Tips

- **Regular Backups**: Backup your database regularly
- **Image Optimization**: Compress images before upload for faster loading
- **Stock Alerts**: Monitor low stock items in baker dashboard
- **Testing**: Test order flow thoroughly before going live
- **Mobile Testing**: Always test on real mobile devices

## 📞 Support

For issues or questions:
1. Check this README first
2. Review Django documentation
3. Check browser console for errors

---

Made with ❤️ for bakeries everywhere
