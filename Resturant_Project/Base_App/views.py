from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count, Q, F, Avg
from django.utils import timezone
from datetime import timedelta, datetime
from decimal import Decimal
from .models import *
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db import transaction
from .models import Order, OrderItem, Cart
import json
from django.db.models import Sum, Count, Q, F, Avg
from django.db.models.functions import TruncDate, TruncHour, ExtractHour
from datetime import timedelta, datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count, Q, F, Avg
from django.utils import timezone
from datetime import timedelta, datetime
from decimal import Decimal
from .models import *
import json

# ============================================
# AUTHENTICATION VIEWS
# ============================================

def LoginView(request):
    """User login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('Home')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    
    return render(request, 'login.html')


def SignupView(request):
    """User registration view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if password != confirm_password:
            return render(request, 'signup.html', {'error': 'Passwords do not match'})
        
        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists'})
        
        if User.objects.filter(email=email).exists():
            return render(request, 'signup.html', {'error': 'Email already exists'})
        
        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return redirect('Home')
    
    return render(request, 'signup.html')


def LogoutView(request):
    """User logout view"""
    logout(request)
    return redirect('Home')


# ============================================
# USER VIEWS
# ============================================



def HomeView(request):
    """Homepage view with ALL items"""
    items = Items.objects.all()  # CHANGED: Removed [:6] to show all items
    categories = ItemList.objects.all()
    feedbacks = Feedback.objects.all().order_by('-id')[:3]
    
    context = {
        'items': items,
        'list': categories,
        'feedbacks': feedbacks
    }
    return render(request, 'index.html', context)


def MenuView(request):
    """Full menu view"""
    items = Items.objects.all()
    categories = ItemList.objects.all()
    
    context = {
        'items': items,
        'list': categories
    }
    return render(request, 'menu.html', context)


def AboutView(request):
    """About page view"""
    about = AboutUs.objects.first()
    context = {'about': about}
    return render(request, 'about.html', context)


def BookTableView(request):
    """Table booking view"""
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        persons = request.POST.get('persons')
        booking_date = request.POST.get('date')
        
        BookTable.objects.create(
            Name=name,
            Phone_number=phone,
            Email=email,
            Total_person=persons,
            Booking_date=booking_date
        )
        return render(request, 'book_table.html', {'success': 'Table booked successfully!'})
    
    return render(request, 'book_table.html')


def FeedbackView(request):
    """Customer feedback view"""
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        rating = request.POST.get('rating')
        image = request.FILES.get('image')
        
        Feedback.objects.create(
            User_name=name,
            Description=description,
            Rating=rating,
            Image=image
        )
        return render(request, 'feedback.html', {'success': 'Thank you for your feedback!'})
    
    return render(request, 'feedback.html')


# ============================================
# CART & CHECKOUT VIEWS
# ============================================

@login_required
def add_to_cart(request):
    """Add item to cart via AJAX"""
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        quantity = int(request.POST.get('quantity', 1))
        
        try:
            item = Items.objects.get(id=item_id)
            cart_item, created = Cart.objects.get_or_create(
                user=request.user,
                item=item,
                defaults={'quantity': quantity}
            )
            
            if not created:
                cart_item.quantity += quantity
                cart_item.save()
            
            cart_count = Cart.objects.filter(user=request.user).count()
            
            return JsonResponse({
                'success': True,
                'message': f'{item.Item_name} added to cart',
                'cart_count': cart_count
            })
        except Items.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Item not found'}, status=404)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def get_cart_items(request):
    """Get cart items via AJAX"""
    cart_items = Cart.objects.filter(user=request.user).select_related('item')
    
    items = [{
        'id': item.id,
        'name': item.item.Item_name,
        'price': float(item.item.Price),
        'quantity': item.quantity,
        'total': float(item.get_total_price()),
        'image': item.item.Image.url if item.item.Image else ''
    } for item in cart_items]
    
    total = sum(item['total'] for item in items)
    
    return JsonResponse({
        'items': items,
        'total': total,
        'count': len(items)
    })


@login_required
def CartView(request):
    """Cart page view"""
    cart_items = Cart.objects.filter(user=request.user).select_related('item')
    
    total = sum(item.get_total_price() for item in cart_items)
    
    for item in cart_items:
        item.item_total = item.get_total_price()
    
    context = {
        'cart_items': cart_items,
        'total': total
    }
    return render(request, 'cart.html', context)


@login_required
def update_cart_quantity(request):
    """Update cart item quantity via AJAX"""
    if request.method == 'POST':
        cart_id = request.POST.get('cart_id')
        change = int(request.POST.get('change', 0))
        
        try:
            cart_item = Cart.objects.get(id=cart_id, user=request.user)
            new_quantity = cart_item.quantity + change
            
            if new_quantity > 0:
                cart_item.quantity = new_quantity
                cart_item.save()
                
                return JsonResponse({
                    'success': True,
                    'new_quantity': new_quantity,
                    'item_total': float(cart_item.get_total_price())
                })
            else:
                return JsonResponse({'success': False, 'error': 'Quantity must be at least 1'})
        except Cart.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Cart item not found'}, status=404)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def remove_from_cart(request, cart_id):
    """Remove item from cart"""
    if request.method == 'POST':
        try:
            cart_item = Cart.objects.get(id=cart_id, user=request.user)
            cart_item.delete()
            return JsonResponse({'success': True, 'message': 'Item removed from cart'})
        except Cart.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Cart item not found'}, status=404)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def checkout(request):
    """Checkout page view"""
    cart_items = Cart.objects.filter(user=request.user).select_related('item')
    
    if not cart_items:
        return redirect('cart')
    
    subtotal = sum(item.get_total_price() for item in cart_items)
    delivery_fee = Decimal('50.00')
    tax = subtotal * Decimal('0.10')
    total = subtotal + delivery_fee + tax
    
    for item in cart_items:
        item.item_total = item.get_total_price()
    
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'tax': tax,
        'total': total
    }
    return render(request, 'checkout.html', context)


@login_required
def place_order(request):
    """Place order from checkout"""
    if request.method == 'POST':
        cart_items = Cart.objects.filter(user=request.user).select_related('item')
        
        if not cart_items:
            return redirect('cart')
        
        subtotal = sum(item.get_total_price() for item in cart_items)
        delivery_fee = Decimal('50.00')
        tax = subtotal * Decimal('0.10')
        total = subtotal + delivery_fee + tax
        
        order = Order.objects.create(
            user=request.user,
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            email=request.POST.get('email'),
            phone=request.POST.get('phone'),
            address=request.POST.get('address'),
            address2=request.POST.get('address2', ''),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
            zip_code=request.POST.get('zip_code'),
            country=request.POST.get('country', 'Philippines'),
            notes=request.POST.get('notes', ''),
            payment_method=request.POST.get('payment_method'),
            subtotal=subtotal,
            delivery_fee=delivery_fee,
            tax=tax,
            total=total,
            status='Pending'
        )
        
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                item=cart_item.item,
                quantity=cart_item.quantity,
                price=cart_item.item.Price,
                total=cart_item.get_total_price()
            )
        
        cart_items.delete()
        
        # Return HTML directly without using templates
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Order Success</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }}
        .success-card {{
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.15);
            max-width: 700px;
            width: 100%;
            padding: 50px 40px;
            text-align: center;
            animation: slideUp 0.6s ease;
        }}
        @keyframes slideUp {{
            from {{ opacity: 0; transform: translateY(30px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .success-icon {{
            width: 120px;
            height: 120px;
            margin: 0 auto 30px;
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            animation: scaleIn 0.8s ease;
            box-shadow: 0 10px 30px rgba(34, 197, 94, 0.3);
        }}
        @keyframes scaleIn {{
            0% {{ transform: scale(0); }}
            50% {{ transform: scale(1.1); }}
            100% {{ transform: scale(1); }}
        }}
        .success-icon i {{ font-size: 60px; color: white; }}
        .success-title {{ font-size: 32px; font-weight: bold; color: #1f2937; margin-bottom: 15px; }}
        .success-message {{ font-size: 16px; color: #6b7280; margin-bottom: 30px; line-height: 1.6; }}
        .order-status-tracker {{ background: #f9fafb; border-radius: 12px; padding: 30px; margin: 30px 0; }}
        .status-title {{ font-size: 18px; font-weight: bold; color: #1f2937; margin-bottom: 25px; text-align: left; }}
        .status-steps {{ display: flex; justify-content: space-between; position: relative; margin-bottom: 30px; }}
        .status-steps::before {{
            content: '';
            position: absolute;
            top: 20px;
            left: 0;
            right: 0;
            height: 3px;
            background: #e5e7eb;
            z-index: 0;
        }}
        .status-step {{ flex: 1; display: flex; flex-direction: column; align-items: center; position: relative; z-index: 1; }}
        .step-icon {{
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: #e5e7eb;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #9ca3af;
            font-size: 18px;
            margin-bottom: 10px;
            transition: all 0.3s;
        }}
        .status-step.active .step-icon {{
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(34, 197, 94, 0.4);
            animation: pulse 2s infinite;
        }}
        @keyframes pulse {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.1); }} }}
        .step-label {{ font-size: 12px; color: #6b7280; font-weight: 600; text-align: center; }}
        .status-step.active .step-label {{ color: #22c55e; }}
        .estimated-time {{
            background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
            border-radius: 10px;
            padding: 15px 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
        }}
        .estimated-time i {{ font-size: 24px; color: #f59e0b; }}
        .estimated-time-text {{ font-weight: 700; color: #92400e; font-size: 16px; }}
        .order-info {{ background: #fff; border: 2px solid #e5e7eb; border-radius: 12px; padding: 25px; margin: 30px 0; text-align: left; }}
        .order-info-row {{ display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #e5e7eb; }}
        .order-info-row:last-child {{ border-bottom: none; }}
        .order-info-label {{ font-weight: 600; color: #4b5563; }}
        .order-info-value {{ font-weight: 700; color: #1f2937; }}
        .order-total {{ font-size: 20px; color: #22c55e; }}
        .contact-support {{ margin-top: 25px; padding: 15px; background: #eff6ff; border-radius: 10px; font-size: 14px; color: #1e40af; }}
        .btn-group {{ display: flex; gap: 15px; margin-top: 30px; }}
        .btn {{
            flex: 1;
            padding: 15px 30px;
            border-radius: 12px;
            font-weight: 600;
            font-size: 16px;
            text-decoration: none;
            transition: all 0.3s;
            border: none;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }}
        .btn-primary {{
            background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
        }}
        .btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4); }}
        .btn-secondary {{ background: #f3f4f6; color: #374151; }}
        .btn-secondary:hover {{ background: #e5e7eb; }}
        @media (max-width: 576px) {{
            .success-card {{ padding: 40px 25px; }}
            .btn-group {{ flex-direction: column; }}
        }}
    </style>
</head>
<body>
    <div class="success-card">
        <div class="success-icon">
            <i class="fas fa-check"></i>
        </div>
        
        <h1 class="success-title">Order Placed Successfully!</h1>
        <p class="success-message">
            Thank you for your order! We've received your request and our kitchen is already preparing your delicious food.
        </p>
        
        <div class="order-status-tracker">
            <h3 class="status-title"><i class="fas fa-shipping-fast"></i> Your Order is On The Way</h3>
            
            <div class="status-steps">
                <div class="status-step active">
                    <div class="step-icon"><i class="fas fa-check"></i></div>
                    <span class="step-label">Order Placed</span>
                </div>
                <div class="status-step active">
                    <div class="step-icon"><i class="fas fa-utensils"></i></div>
                    <span class="step-label">Preparing</span>
                </div>
                <div class="status-step" id="step-delivery">
                    <div class="step-icon"><i class="fas fa-motorcycle"></i></div>
                    <span class="step-label">On The Way</span>
                </div>
                <div class="status-step" id="step-delivered">
                    <div class="step-icon"><i class="fas fa-home"></i></div>
                    <span class="step-label">Delivered</span>
                </div>
            </div>
            
            <div class="estimated-time">
                <i class="fas fa-clock"></i>
                <span class="estimated-time-text">Estimated Delivery: 30-45 minutes</span>
            </div>
        </div>
        
        <div class="order-info">
            <div class="order-info-row">
                <span class="order-info-label">Order Number:</span>
                <span class="order-info-value">#ORD-{order.id:06d}</span>
            </div>
            <div class="order-info-row">
                <span class="order-info-label">Customer Name:</span>
                <span class="order-info-value">{order.get_full_name()}</span>
            </div>
            <div class="order-info-row">
                <span class="order-info-label">Delivery Address:</span>
                <span class="order-info-value">{order.address}, {order.city}</span>
            </div>
            <div class="order-info-row">
                <span class="order-info-label">Payment Method:</span>
                <span class="order-info-value">{order.payment_method.upper()}</span>
            </div>
            <div class="order-info-row">
                <span class="order-info-label">Order Total:</span>
                <span class="order-info-value order-total">₱{order.total:.2f}</span>
            </div>
        </div>
        
        <div class="contact-support">
            <i class="fas fa-headset"></i>
            Need help? Contact us at <strong>support@restaurant.com</strong> or call <strong>0917-123-4567</strong>
        </div>
        
        <div class="btn-group">
            <a href="/" class="btn btn-secondary">
                <i class="fas fa-home"></i>Back to Home
            </a>
            <a href="/menu/" class="btn btn-primary">
                <i class="fas fa-utensils"></i>Order More
            </a>
        </div>
    </div>
    
    <script>
        setTimeout(function() {{
            document.getElementById('step-delivery').classList.add('active');
        }}, 2000);
    </script>
</body>
</html>"""
        
        return HttpResponse(html_content)
    
    return redirect('checkout')


# ============================================
# ADMIN HELPER FUNCTIONS
# ============================================

def is_staff_user(user):
    """Check if user is staff"""
    return user.is_staff or user.is_superuser


def get_date_range(range_type):
    """Get date range based on type"""
    now = timezone.now()
    
    if range_type == 'day':
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif range_type == 'week':
        start_date = now - timedelta(days=now.weekday())
        start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
    elif range_type == 'month':
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    elif range_type == 'year':
        start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        start_date = now - timedelta(days=7)
    
    return start_date, now


# ============================================
# ADMIN DASHBOARD VIEWS
# ============================================

@login_required
@user_passes_test(is_staff_user)
def admin_dashboard(request):
    """Main admin dashboard page"""
    return render(request, 'admin_dashboard.html')


@login_required
@user_passes_test(is_staff_user)
def admin_statistics(request):
    """Get dashboard statistics"""
    range_type = request.GET.get('range', 'week')
    start_date, end_date = get_date_range(range_type)
    
    orders = Order.objects.filter(created_at__range=[start_date, end_date])
    
    overview = {
        'total_orders': orders.count(),
        'total_revenue': float(orders.aggregate(Sum('total'))['total__sum'] or 0),
        'total_customers': User.objects.filter(is_staff=False).count(),
        'total_products': Items.objects.count()
    }
    
    category_data = []
    for category in ItemList.objects.all():
        item_count = category.items.count()
        if item_count > 0:
            category_data.append({
                'name': category.Category_name,
                'value': item_count
            })
    
    sales_labels = []
    sales_values = []
    
    if range_type == 'week':
        for i in range(7):
            day = start_date + timedelta(days=i)
            day_orders = orders.filter(created_at__date=day.date())
            sales_labels.append(day.strftime('%a'))
            sales_values.append(float(day_orders.aggregate(Sum('total'))['total__sum'] or 0))
    elif range_type == 'month':
        for week in range(4):
            week_start = start_date + timedelta(weeks=week)
            week_end = week_start + timedelta(days=7)
            week_orders = orders.filter(created_at__range=[week_start, week_end])
            sales_labels.append(f'Week {week + 1}')
            sales_values.append(float(week_orders.aggregate(Sum('total'))['total__sum'] or 0))
    else:
        sales_labels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        sales_values = [45, 59, 80, 81, 56, 95, 88]
    
    return JsonResponse({
        'overview': overview,
        'category_data': category_data,
        'sales_data': {
            'labels': sales_labels,
            'values': sales_values
        }
    })


@login_required
@user_passes_test(is_staff_user)
def admin_recent_orders(request):
    """Get recent orders"""
    orders = Order.objects.select_related('user').prefetch_related('items').order_by('-created_at')[:10]
    
    orders_data = []
    for order in orders:
       orders_data.append({
    'id': order.id,
    'order_number': f'ORD-{order.id:06d}',
    'customer': {
        'name': order.get_full_name(),
        'email': order.email,
        'profile_picture': order.user.profile.get_profile_picture_url()  # ADD THIS LINE
    },
    'items_count': order.items.count(),
    'total': float(order.total),
    'status': order.status,
    'created_at': order.created_at.isoformat()
})
    
    return JsonResponse({'orders': orders_data})


@login_required
@user_passes_test(is_staff_user)
def admin_all_orders(request):
    """Get all orders with filtering"""
    status_filter = request.GET.get('status', 'all')
    
    orders = Order.objects.select_related('user').prefetch_related('items').order_by('-created_at')
    
    if status_filter != 'all':
        orders = orders.filter(status__iexact=status_filter)
    
    orders_data = []
    for order in orders:
        orders_data.append({
            'id': order.id,
            'order_number': f'ORD-{order.id:06d}',
            'customer': {
                'name': order.get_full_name(),
                'email': order.email
            },
            'items_count': order.items.count(),
            'total': float(order.total),
            'status': order.status,
            'created_at': order.created_at.isoformat()
        })
    
    return JsonResponse({'orders': orders_data})
    

@login_required
@login_required
@user_passes_test(is_staff_user)
def admin_order_details(request, order_id):
    """Get detailed order information for admin"""
    try:
        order = Order.objects.select_related('user__profile').prefetch_related(
            'items__item__Category'
        ).get(id=order_id)
        
        # Get order items with full details
        items = []
        for order_item in order.items.all():
            # Get proper image URL or use default
            if order_item.item.Image:
                try:
                    image_url = request.build_absolute_uri(order_item.item.Image.url)
                except:
                    image_url = None
            else:
                image_url = None
            
            items.append({
                'id': order_item.id,
                'name': order_item.item.Item_name,
                'quantity': order_item.quantity,
                'price': float(order_item.price),
                'total': float(order_item.total),
                'image': image_url
            })
        
        # Create order timeline based on status
        timeline = [
            {
                'status': 'Order Placed',
                'timestamp': order.created_at.isoformat()
            }
        ]
        
        # Add timeline events based on order status
        if order.status in ['Processing', 'Shipped', 'Delivered']:
            timeline.append({
                'status': 'Order Confirmed',
                'timestamp': (order.created_at + timedelta(minutes=5)).isoformat()
            })
        
        if order.status in ['Processing', 'Shipped', 'Delivered']:
            timeline.append({
                'status': 'Preparing',
                'timestamp': (order.created_at + timedelta(minutes=10)).isoformat()
            })
        
        if order.status in ['Shipped', 'Delivered']:
            timeline.append({
                'status': 'Out for Delivery',
                'timestamp': (order.created_at + timedelta(minutes=30)).isoformat()
            })
        
        if order.status == 'Delivered':
            timeline.append({
                'status': 'Delivered',
                'timestamp': order.updated_at.isoformat()
            })
        
        # Prepare order data
        order_data = {
            'order_number': f'ORD-{order.id:06d}',
            'created_at': order.created_at.isoformat(),
            'status': order.status,
            'total': float(order.total),
            'subtotal': float(order.subtotal),
            'delivery_fee': float(order.delivery_fee),
            'tax': float(order.tax),
            'payment_method': order.payment_method,
            'notes': order.notes if order.notes else '',  # FIXED: Include notes, handle empty case
            'customer': {
                'name': order.get_full_name(),
                'email': order.email,
                'phone': order.phone,
                'profile_picture': order.user.profile.get_profile_picture_url()
            },
            'delivery_address': order.get_full_address(),
            'items': items,
            'timeline': timeline
        }
        
        return JsonResponse({
            'success': True,
            'order': order_data
        })
        
    except Order.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Order not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@user_passes_test(is_staff_user)
def admin_top_items(request):
    """Get top selling items"""
    top_items = OrderItem.objects.values('item__Item_name', 'item__Image').annotate(
        total_sold=Sum('quantity'),
        revenue=Sum('total')
    ).order_by('-total_sold')[:10]
    
    items_data = []
    for item in top_items:
        items_data.append({
            'name': item['item__Item_name'],
            'sold': item['total_sold'],
            'revenue': float(item['revenue']),
            'image': item['item__Image'] if item['item__Image'] else ''
        })
    
    return JsonResponse({'items': items_data})


@login_required
@user_passes_test(is_staff_user)
def admin_customers(request):
    """Get customer statistics"""
    customers = User.objects.filter(is_staff=False).annotate(
        order_count=Count('orders'),
        total_spent=Sum('orders__total')
    ).order_by('-order_count')
    
    customers_data = []
    for customer in customers:
        last_order = customer.orders.order_by('-created_at').first()
        
        customers_data.append({
    'id': customer.id,
    'name': customer.get_full_name() or customer.username,
    'username': customer.username,
    'email': customer.email,
    'order_count': customer.order_count or 0,
    'total_spent': float(customer.total_spent or 0),
    'last_order': last_order.created_at.isoformat() if last_order else None,
    'joined': customer.date_joined.isoformat(),
    'profile_picture': customer.profile.get_profile_picture_url()  # ADD THIS LINE
})
    
    return JsonResponse({
        'customers': customers_data,
        'total': customers.count()
    })


@login_required
@user_passes_test(is_staff_user)
def admin_users(request):
    """Get users/customers with online status"""
    status_filter = request.GET.get('status', 'all')
    
    users = User.objects.filter(is_staff=False).annotate(
        order_count=Count('orders'),
        total_spent=Sum('orders__total')
    )
    
    users_data = []
    online_count = 0
    
    for user in users:
        is_online = user.last_login and (timezone.now() - user.last_login) < timedelta(minutes=5)
        if is_online:
            online_count += 1
        
        if status_filter == 'online' and not is_online:
            continue
        elif status_filter == 'offline' and is_online:
            continue
        
        last_active = 'Just now' if is_online else (
            user.last_login.strftime('%b %d, %Y') if user.last_login else 'Never'
        )
        
        users_data.append({
            'id': user.id,
            'name': user.get_full_name() or user.username,
            'username': user.username,
            'email': user.email,
            'is_online': is_online,
            'last_active': last_active,
            'order_count': user.order_count or 0,
            'total_spent': float(user.total_spent or 0)
        })
    
    return JsonResponse({
        'users': users_data,
        'total_users': users.count(),
        'online_users': online_count
    })


@login_required
@user_passes_test(is_staff_user)
def admin_inventory(request):
    """Get inventory/products"""
    category_filter = request.GET.get('category', 'all')
    
    items = Items.objects.select_related('Category')
    
    if category_filter != 'all':
        items = items.filter(Category__Category_name=category_filter)
    
    items_data = []
    for item in items:
        items_data.append({
            'id': item.id,
            'name': item.Item_name,
            'description': item.description,
            'price': float(item.Price),
            'category': item.Category.Category_name,
            'image': item.Image.url if item.Image else '',
            'stock': 50
        })
    
    categories = list(ItemList.objects.values_list('Category_name', flat=True))
    
    return JsonResponse({
        'items': items_data,
        'categories': categories
    })


@login_required
@user_passes_test(is_staff_user)
def admin_feedback(request):
    """Get customer feedback/reviews"""
    rating_filter = request.GET.get('rating', 'all')
    
    feedbacks = Feedback.objects.all().order_by('-id')
    
    if rating_filter != 'all':
        feedbacks = feedbacks.filter(Rating=int(rating_filter))
    
    feedbacks_data = []
    for feedback in feedbacks:
        feedbacks_data.append({
            'id': feedback.id,
            'name': feedback.User_name,
            'description': feedback.Description,
            'rating': feedback.Rating,
            'image': feedback.Image.url if feedback.Image else '',
            'date': timezone.now().isoformat()
        })
    
    return JsonResponse({'feedback': feedbacks_data})


@login_required
@user_passes_test(is_staff_user)
def admin_add_item(request):
    """Add new menu item"""
    if request.method == 'POST':
        try:
            category = ItemList.objects.get(id=request.POST.get('category_id'))
            
            item = Items.objects.create(
                Item_name=request.POST.get('name'),
                description=request.POST.get('description'),
                Price=request.POST.get('price'),
                Category=category,
                Image=request.FILES.get('image')
            )
            
            return JsonResponse({
                'success': True,
                'message': 'Item added successfully',
                'item_id': item.id
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
@user_passes_test(is_staff_user)
def admin_update_order_status(request):
    """Update order status"""
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        
        try:
            order = Order.objects.get(id=order_id)
            order.status = new_status
            order.save()
            
            return JsonResponse({
                'success': True,
                'message': f'Order status updated to {new_status}'
            })
        except Order.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Order not found'}, status=404)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
@user_passes_test(is_staff_user)
def admin_delete_order(request):
    """Delete an order"""
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        
        try:
            order = Order.objects.get(id=order_id)
            order_number = f'ORD-{order.id:06d}'
            
            order.delete()
            
            return JsonResponse({
                'success': True,
                'message': f'Order {order_number} has been deleted successfully!'
            })
        except Order.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Order not found'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    
    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)


@login_required
@user_passes_test(is_staff_user)
def admin_delete_item(request):
    """Delete menu item"""
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        
        try:
            item = Items.objects.get(id=item_id)
            item.delete()
            
            return JsonResponse({
                'success': True,
                'message': 'Item deleted successfully'
            })
        except Items.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Item not found'}, status=404)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def order_history(request):
    """Display user's order history"""
    orders = Order.objects.filter(user=request.user).prefetch_related('items__item').order_by('-created_at')
    
    # Return HTML directly
    orders_html = ""
    for order in orders:
        # Get order items
        order_items_html = ""
        for order_item in order.items.all():
            order_items_html += f"""
                <div class="order-item-detail">
                    <span>{order_item.item.Item_name}</span>
                    <span>x{order_item.quantity}</span>
                    <span>₱{order_item.total:.2f}</span>
                </div>
            """
        
        # Status badge color
        status_colors = {
            'Pending': '#f59e0b',
            'Preparing': '#3b82f6',
            'On The Way': '#8b5cf6',
            'Delivered': '#22c55e',
            'Cancelled': '#ef4444'
        }

@login_required
@user_passes_test(is_staff_user)
def admin_menu_management(request):
    """Menu management page - GET items and categories"""
    categories = ItemList.objects.all()
    items = Items.objects.select_related('Category').all()
    
    items_data = []
    for item in items:
        items_data.append({
            'id': item.id,
            'name': item.Item_name,
            'description': item.description,
            'price': float(item.Price),
            'category': item.Category.Category_name,
            'category_id': item.Category.id,
            'image_url': item.Image.url if item.Image else '',
        })
    
    categories_data = [{'id': cat.id, 'name': cat.Category_name} for cat in categories]
    
    return JsonResponse({
        'items': items_data,
        'categories': categories_data
    })


@login_required
@user_passes_test(is_staff_user)
def admin_add_menu_item(request):
    """Add new menu item"""
    if request.method == 'POST':
        try:
            name = request.POST.get('name')
            description = request.POST.get('description')
            price = request.POST.get('price')
            category_id = request.POST.get('category_id')
            image = request.FILES.get('image')
            
            # Validate inputs
            if not all([name, description, price, category_id]):
                return JsonResponse({
                    'success': False,
                    'error': 'All fields are required'
                }, status=400)
            
            category = ItemList.objects.get(id=category_id)
            
            item = Items.objects.create(
                Item_name=name,
                description=description,
                Price=int(price),
                Category=category,
                Image=image if image else None
            )
            
            return JsonResponse({
                'success': True,
                'message': f'{name} has been added successfully!',
                'item': {
                    'id': item.id,
                    'name': item.Item_name,
                    'description': item.description,
                    'price': float(item.Price),
                    'category': item.Category.Category_name,
                    'category_id': item.Category.id,
                    'image_url': item.Image.url if item.Image else ''
                }
            })
            
        except ItemList.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Category not found'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)


@login_required
@user_passes_test(is_staff_user)
def admin_update_menu_item(request):
    """Update existing menu item"""
    if request.method == 'POST':
        try:
            item_id = request.POST.get('item_id')
            name = request.POST.get('name')
            description = request.POST.get('description')
            price = request.POST.get('price')
            category_id = request.POST.get('category_id')
            image = request.FILES.get('image')
            
            item = Items.objects.get(id=item_id)
            
            if name:
                item.Item_name = name
            if description:
                item.description = description
            if price:
                item.Price = int(price)
            if category_id:
                category = ItemList.objects.get(id=category_id)
                item.Category = category
            if image:
                item.Image = image
            
            item.save()
            
            return JsonResponse({
                'success': True,
                'message': f'{item.Item_name} has been updated successfully!',
                'item': {
                    'id': item.id,
                    'name': item.Item_name,
                    'description': item.description,
                    'price': float(item.Price),
                    'category': item.Category.Category_name,
                    'category_id': item.Category.id,
                    'image_url': item.Image.url if item.Image else ''
                }
            })
            
        except Items.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Item not found'
            }, status=404)
        except ItemList.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Category not found'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)


@login_required
@user_passes_test(is_staff_user)
def admin_delete_menu_item(request):
    """Delete menu item"""
    if request.method == 'POST':
        try:
            item_id = request.POST.get('item_id')
            item = Items.objects.get(id=item_id)
            item_name = item.Item_name
            
            # Delete the item
            item.delete()
            
            return JsonResponse({
                'success': True,
                'message': f'{item_name} has been deleted successfully!'
            })
            
        except Items.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Item not found'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)


@login_required
@user_passes_test(is_staff_user)
def admin_add_category(request):
    """Add new category"""
    if request.method == 'POST':
        try:
            category_name = request.POST.get('category_name')
            
            if not category_name:
                return JsonResponse({
                    'success': False,
                    'error': 'Category name is required'
                }, status=400)
            
            # Check if category already exists
            if ItemList.objects.filter(Category_name=category_name).exists():
                return JsonResponse({
                    'success': False,
                    'error': 'Category already exists'
                }, status=400)
            
            category = ItemList.objects.create(Category_name=category_name)
            
            return JsonResponse({
                'success': True,
                'message': f'Category "{category_name}" has been added successfully!',
                'category': {
                    'id': category.id,
                    'name': category.Category_name
                }
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)
# ============================================
# USER SETTINGS & PROFILE VIEWS
# ============================================

@login_required
def user_settings(request):
    """User settings page"""
    return render(request, 'settings.html')


@login_required
def update_user_profile(request):
    """Update user profile information"""
    if request.method == 'POST':
        try:
            user = request.user
            
            # Update basic user info
            user.first_name = request.POST.get('first_name', '')
            user.last_name = request.POST.get('last_name', '')
            user.email = request.POST.get('email', '')
            user.save()
            
            # Update profile info
            profile = user.profile
            profile.phone = request.POST.get('phone', '')
            profile.address = request.POST.get('address', '')
            profile.city = request.POST.get('city', '')
            profile.bio = request.POST.get('bio', '')
            profile.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Profile updated successfully!'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def update_user_password(request):
    """Update user password"""
    if request.method == 'POST':
        try:
            user = request.user
            current_password = request.POST.get('current_password')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            
            # Verify current password
            if not user.check_password(current_password):
                return JsonResponse({
                    'success': False,
                    'error': 'Current password is incorrect'
                }, status=400)
            
            # Check if new passwords match
            if new_password != confirm_password:
                return JsonResponse({
                    'success': False,
                    'error': 'New passwords do not match'
                }, status=400)
            
            # Update password
            user.set_password(new_password)
            user.save()
            
            # Keep user logged in after password change
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)
            
            return JsonResponse({
                'success': True,
                'message': 'Password updated successfully!'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def upload_profile_picture(request):
    """Upload user profile picture"""
    if request.method == 'POST':
        try:
            profile = request.user.profile
            
            if 'profile_picture' in request.FILES:
                profile.profile_picture = request.FILES['profile_picture']
                profile.save()
                
                return JsonResponse({
                    'success': True,
                    'message': 'Profile picture updated successfully!',
                    'picture_url': profile.get_profile_picture_url()
                })
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'No image file provided'
                }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def delete_profile_picture(request):
    """Delete user profile picture"""
    if request.method == 'POST':
        try:
            profile = request.user.profile
            
            if profile.profile_picture:
                profile.profile_picture.delete()
                profile.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Profile picture deleted successfully!',
                'picture_url': profile.get_profile_picture_url()
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def get_user_data(request):
    """Get current user data"""
    try:
        user = request.user
        profile = user.profile
        
        return JsonResponse({
            'success': True,
            'user': {
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': profile.phone,
                'address': profile.address,
                'city': profile.city,
                'bio': profile.bio,
                'profile_picture': profile.get_profile_picture_url(),
                'date_joined': user.date_joined.isoformat()
            }
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@login_required
@user_passes_test(is_staff_user)
def admin_analytics_data(request):
    """Get detailed analytics data"""
    try:
        # Date range - last 30 days
        end_date = timezone.now()
        start_date = end_date - timedelta(days=30)
        
        # Get orders in date range
        orders = Order.objects.filter(created_at__range=[start_date, end_date])
        
        # Total sales and metrics
        total_sales = float(orders.aggregate(Sum('total'))['total__sum'] or 0)
        total_orders = orders.count()
        avg_order_value = total_sales / total_orders if total_orders > 0 else 0
        
        # New customers in last 30 days
        new_customers = User.objects.filter(
            is_staff=False,
            date_joined__gte=start_date
        ).count()
        
        # Order status breakdown
        status_breakdown = {}
        for status in ['Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled']:
            count = orders.filter(status=status).count()
            status_breakdown[status] = count
        
        # Daily revenue for last 30 days
        daily_revenue = orders.annotate(
            date=TruncDate('created_at')
        ).values('date').annotate(
            revenue=Sum('total')
        ).order_by('date')
        
        revenue_labels = []
        revenue_values = []
        
        if daily_revenue.exists():
            for item in daily_revenue:
                revenue_labels.append(item['date'].strftime('%b %d'))
                revenue_values.append(float(item['revenue']))
        else:
            # Generate sample data for last 7 days if no orders exist
            for i in range(7):
                date = (end_date - timedelta(days=6-i)).date()
                revenue_labels.append(date.strftime('%b %d'))
                revenue_values.append(0)
        
        # Category performance (by revenue from actual orders)
        category_performance = OrderItem.objects.select_related('item__Category').values(
            'item__Category__Category_name'
        ).annotate(
            total_revenue=Sum('total'),
            total_sold=Sum('quantity')
        ).order_by('-total_revenue')[:5]
        
        categories = []
        if category_performance.exists():
            for cat in category_performance:
                if cat['item__Category__Category_name']:
                    categories.append({
                        'name': cat['item__Category__Category_name'],
                        'revenue': float(cat['total_revenue'] or 0),
                        'sold': cat['total_sold'] or 0
                    })
        
        # If no category data, use sample data
        if not categories:
            sample_categories = ItemList.objects.all()[:5]
            for idx, cat in enumerate(sample_categories):
                categories.append({
                    'name': cat.Category_name,
                    'revenue': 0,
                    'sold': 0
                })
        
        # Peak hours (orders by hour of day)
        hourly_orders = orders.annotate(
            hour=ExtractHour('created_at')
        ).values('hour').annotate(
            count=Count('id')
        ).order_by('hour')
        
        peak_hours = {}
        if hourly_orders.exists():
            for item in hourly_orders:
                peak_hours[item['hour']] = item['count']
        else:
            # Sample data if no orders
            for hour in [8, 12, 13, 18, 19, 20]:
                peak_hours[hour] = 0
        
        # Best selling items from actual orders
        best_sellers = OrderItem.objects.select_related('item').values(
            'item__Item_name',
            'item__Image'
        ).annotate(
            total_sold=Sum('quantity'),
            total_revenue=Sum('total')
        ).order_by('-total_sold')[:10]
        
        best_selling_items = []
        if best_sellers.exists():
            for item in best_sellers:
                image_url = ''
                if item['item__Image']:
                    image_url = item['item__Image']
                
                best_selling_items.append({
                    'name': item['item__Item_name'],
                    'sold': item['total_sold'],
                    'revenue': float(item['total_revenue']),
                    'image': image_url
                })
        else:
            # Sample data if no order items
            sample_items = Items.objects.all()[:5]
            for item in sample_items:
                best_selling_items.append({
                    'name': item.Item_name,
                    'sold': 0,
                    'revenue': 0,
                    'image': item.Image.url if item.Image else ''
                })
        
        # Customer insights
        total_customers = User.objects.filter(is_staff=False).count()
        customers_with_orders = User.objects.filter(
            is_staff=False,
            orders__isnull=False
        ).distinct().count()
        
        repeat_rate = (customers_with_orders / total_customers * 100) if total_customers > 0 else 0
        
        # Average rating from feedback
        avg_rating_result = Feedback.objects.aggregate(Avg('Rating'))
        avg_rating = float(avg_rating_result['Rating__avg'] or 0)
        
        return JsonResponse({
            'success': True,
            'metrics': {
                'total_sales': total_sales,
                'total_orders': total_orders,
                'avg_order_value': avg_order_value,
                'new_customers': new_customers
            },
            'status_breakdown': status_breakdown,
            'revenue_trend': {
                'labels': revenue_labels,
                'values': revenue_values
            },
            'category_performance': categories,
            'peak_hours': peak_hours,
            'best_selling_items': best_selling_items,
            'customer_insights': {
                'repeat_rate': repeat_rate,
                'avg_rating': avg_rating,
                'total_customers': total_customers
            }
        })
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

def FeedbackView(request):
    """Customer feedback view"""
    if request.method == 'POST':
        user_name = request.POST.get('User_name', '').strip()
        description = request.POST.get('Description', '').strip()
        rating = request.POST.get('Rating', '5')
        image = request.FILES.get('Image')
        
        if not user_name:
            return render(request, 'feedback.html', {'error': 'Please enter your name'})
        
        if not description:
            return render(request, 'feedback.html', {'error': 'Please enter your feedback'})
        
        if not rating:
            return render(request, 'feedback.html', {'error': 'Please select a rating'})
        
        try:
            Feedback.objects.create(
                User_name=user_name,
                Description=description,
                Rating=int(rating),
                Image=image
            )
            return render(request, 'feedback.html', {'success': 'Thank you for your feedback! We appreciate your input.'})
        except Exception as e:
            return render(request, 'feedback.html', {'error': f'An error occurred: {str(e)}'})
    
    return render(request, 'feedback.html')            


    
@login_required(login_url='login')
def order_history(request):
    """
    Display all orders for the logged-in user
    """
    orders = Order.objects.filter(user=request.user).prefetch_related('items__item')
    
    context = {
        'orders': orders,
    }
    return render(request, 'order_history.html', context)


@login_required(login_url='login')
def reorder(request, order_id):
    """
    Add all items from a previous order to the cart
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=405)
    
    try:
        # Get the order
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Check if order is delivered
        if order.status != 'Delivered':
            return JsonResponse({
                'success': False, 
                'message': 'Only delivered orders can be reordered'
            }, status=400)
        
        # Add all order items to cart
        items_added = 0
        items_updated = 0
        
        with transaction.atomic():
            for order_item in order.items.all():
                # Check if item already exists in cart
                cart_item, created = Cart.objects.get_or_create(
                    user=request.user,
                    item=order_item.item,
                    defaults={'quantity': order_item.quantity}
                )
                
                if created:
                    items_added += 1
                else:
                    # Update quantity (add to existing)
                    new_quantity = cart_item.quantity + order_item.quantity
                    if new_quantity > 99:  # Max quantity validation
                        cart_item.quantity = 99
                    else:
                        cart_item.quantity = new_quantity
                    cart_item.save()
                    items_updated += 1
        
        # Prepare success message
        message_parts = []
        if items_added > 0:
            message_parts.append(f'{items_added} new item(s) added')
        if items_updated > 0:
            message_parts.append(f'{items_updated} item(s) quantity updated')
        
        return JsonResponse({
            'success': True,
            'message': ' and '.join(message_parts) + ' to your cart!',
            'items_added': items_added,
            'items_updated': items_updated
        })
        
    except Order.DoesNotExist:
        return JsonResponse({
            'success': False, 
            'message': 'Order not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'An error occurred: {str(e)}'
        }, status=500)


@login_required(login_url='login')
def order_detail(request, order_id):
    """
    Display detailed view of a specific order
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = order.items.select_related('item').all()
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'order_detail.html', context)


@login_required(login_url='login')
def cancel_order(request, order_id):
    """
    Cancel an order (only if status is Pending or Processing)
    """
    if request.method != 'POST':
        messages.error(request, 'Invalid request method')
        return redirect('order_history')
    
    try:
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Check if order can be cancelled
        if order.status in ['Pending', 'Processing']:
            order.status = 'Cancelled'
            order.save()
            messages.success(request, f'Order #{order.id} has been cancelled successfully.')
        else:
            messages.error(request, f'Order #{order.id} cannot be cancelled. Current status: {order.status}')
    
    except Order.DoesNotExist:
        messages.error(request, 'Order not found')
    except Exception as e:
        messages.error(request, f'An error occurred: {str(e)}')
    
    return redirect('order_history')