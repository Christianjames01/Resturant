from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    """Extended user profile with profile picture"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=50, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def get_profile_picture_url(self):
        """Get profile picture URL or default avatar"""
        if self.profile_picture:
            return self.profile_picture.url
        return f'https://ui-avatars.com/api/?name={self.user.get_full_name() or self.user.username}&background=ef4444&color=fff&size=200'


# Signal to automatically create UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create UserProfile when User is created"""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save UserProfile when User is saved"""
    if hasattr(instance, 'profile'):
        instance.profile.save()


class ItemList(models.Model):
    """Category model for organizing menu items"""
    Category_name = models.CharField(max_length=50, unique=True)
    
    class Meta:
        ordering = ['Category_name']
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
    
    def __str__(self):
        return self.Category_name


class Items(models.Model):
    """Menu items model"""
    Item_name = models.CharField(max_length=100)
    description = models.TextField()
    Price = models.IntegerField()
    Category = models.ForeignKey(
        ItemList, 
        on_delete=models.CASCADE, 
        related_name='items'
    )
    Image = models.ImageField(upload_to='items/', blank=True)
    
    class Meta:
        ordering = ['Item_name']
        verbose_name = 'Item'
        verbose_name_plural = 'Items'
    
    def __str__(self):
        return self.Item_name


class AboutUs(models.Model):
    """About Us content model"""
    Description = models.TextField()
    
    class Meta:
        verbose_name = 'About Us'
        verbose_name_plural = 'About Us'
    
    def __str__(self):
        return "About Us Content"


class Feedback(models.Model):
    """Customer feedback and reviews"""
    User_name = models.CharField(max_length=50)
    Description = models.TextField()
    Rating = models.IntegerField()
    Image = models.ImageField(upload_to='feedback/', blank=True)
    
    class Meta:
        ordering = ['-id']
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedbacks'
    
    def __str__(self):
        return f"{self.User_name} - {self.Rating}★"


class BookTable(models.Model):
    """Table reservation model"""
    Name = models.CharField(max_length=100)
    Phone_number = models.IntegerField()
    Email = models.EmailField()
    Total_person = models.IntegerField()
    Booking_date = models.DateField()
    
    class Meta:
        ordering = ['-Booking_date']
        verbose_name = 'Table Booking'
        verbose_name_plural = 'Table Bookings'
    
    def __str__(self):
        return f"{self.Name} - {self.Booking_date}"


class Cart(models.Model):
    """Shopping cart model"""
    user = models.ForeignKey(User, related_name='cart', on_delete=models.CASCADE)
    item = models.ForeignKey(Items, related_name='cart_items', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(99)]
    )
    
    class Meta:
        unique_together = ['user', 'item']
        verbose_name = 'Cart Item'
        verbose_name_plural = 'Cart Items'
    
    def __str__(self):
        return f"{self.user.username} - {self.item.Item_name} x{self.quantity}"
    
    def get_total_price(self):
        """Calculate total price for this cart item"""
        return self.item.Price * self.quantity


class Order(models.Model):
    """Order model"""
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )
    
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    
    # Customer information
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    
    # Delivery address
    address = models.CharField(max_length=255)
    address2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    zip_code = models.CharField(max_length=10)
    country = models.CharField(max_length=50, default='Philippines')
    
    # Order details
    notes = models.TextField(blank=True)
    payment_method = models.CharField(max_length=20)
    
    # Pricing
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
    
    def __str__(self):
        return f"Order #{self.id} - {self.first_name} {self.last_name}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_full_address(self):
        address_parts = [self.address]
        if self.address2:
            address_parts.append(self.address2)
        address_parts.extend([self.city, self.state, self.zip_code, self.country])
        return ', '.join(address_parts)


class OrderItem(models.Model):
    """Order items model"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Items, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text='Price at time of order')
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'
    
    def __str__(self):
        return f"{self.quantity}x {self.item.Item_name} (Order #{self.order.id})"
    
    def save(self, *args, **kwargs):
        # Auto-calculate total if not provided
        if not self.total:
            self.total = self.price * self.quantity
        super().save(*args, **kwargs)