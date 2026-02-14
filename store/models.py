from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Category(models.Model):
    """Product categories"""
    name = models.CharField(max_length=100, unique=True)
    
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """Bakery products"""
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    price = models.FloatField(validators=[MinValueValidator(0.0)])
    quantity = models.IntegerField(validators=[MinValueValidator(0)], default=0)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    total_sold = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def in_stock(self):
        return self.quantity > 0


class Cart(models.Model):
    """Shopping cart items"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items', null=True, blank=True)
    session_key = models.CharField(max_length=40, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(validators=[MinValueValidator(1)], default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['user', 'product'], ['session_key', 'product']]
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    @property
    def subtotal(self):
        return self.product.price * self.quantity


class Order(models.Model):
    """Customer orders"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.id} - {self.product.name} x {self.quantity}"
    
    @property
    def total(self):
        return self.product.price * self.quantity
    
    def save(self, *args, **kwargs):
        # Check if this is an update (not a new order)
        if self.pk:
            old_order = Order.objects.get(pk=self.pk)
            old_status = old_order.status
            new_status = self.status
            
            # Status changed from pending to confirmed
            if old_status == 'pending' and new_status == 'confirmed':
                if self.product.quantity >= self.quantity:
                    self.product.quantity -= self.quantity
                    self.product.total_sold += self.quantity
                    self.product.save()
                else:
                    raise ValueError("Insufficient stock to confirm order")
            
            # Status changed from confirmed to cancelled
            elif old_status == 'confirmed' and new_status == 'cancelled':
                self.product.quantity += self.quantity
                self.product.total_sold -= self.quantity
                self.product.save()
            
            # Status changed from pending to cancelled (no stock adjustment needed)
            elif old_status == 'pending' and new_status == 'cancelled':
                pass
        
        super().save(*args, **kwargs)
