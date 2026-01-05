from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Count, Q, Avg
from django.utils import timezone
from datetime import timedelta, datetime
from .models import Order, User, Item, Feedback, Category
import json

def is_admin(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Render admin dashboard page"""
    return render(request, 'admin_dashboard.html')

@login_required
@user_passes_test(is_admin)
def admin_statistics(request):
    """Get dashboard statistics based on time range"""
    time_range = request.GET.get('range', 'week')
    
    # Calculate date range
    now = timezone.now()
    if time_range == 'day':
        start_date = now - timedelta(days=1)
    elif time_range == 'week':
        start_date = now - timedelta(weeks=1)
    elif time_range == 'month':
        start_date = now - timedelta(days=30)
    elif time_range == 'year':
        start_date = now - timedelta(days=365)
    else:
        start_date = now - timedelta(weeks=1)
    
    # Get orders in range
    orders = Order.objects.filter(created_at__gte=start_date)
    
    # Calculate overview stats
    total_orders = orders.count()
    total_revenue = orders.filter(
        status__in=['Delivered', 'Completed']
    ).aggregate(Sum('total'))['total__sum'] or 0
    
    pending_orders = orders.filter(status='Pending').count()
    delivered_orders = orders.filter(status='Delivered').count()
    
    # Get category data
    category_data = []
    categories = Category.objects.all()
    for category in categories:
        item_count = Item.objects.filter(category=category).count()
        category_data.append({
            'name': category.name,
            'value': item_count
        })
    
    # Get users count
    total_users = User.objects.filter(is_staff=False).count()
    new_users = User.objects.filter(
        is_staff=False,
        date_joined__gte=start_date
    ).count()
    
    return JsonResponse({
        'overview': {
            'total_orders': total_orders,
            'total_revenue': float(total_revenue),
            'pending_orders': pending_orders,
            'delivered_orders': delivered_orders,
            'total_users': total_users,
            'new_users': new_users,
        },
        'category_data': category_data,
        'time_range': time_range
    })

@login_required
@user_passes_test(is_admin)
def admin_recent_orders(request):
    """Get recent orders"""
    orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    orders_data = []
    for order in orders:
        orders_data.append({
            'id': order.id,
            'order_number': f'ORD-{order.id:05d}',
            'customer': order.user.username if order.user else 'Guest',
            'total': float(order.total),
            'status': order.status,
            'created_at': order.created_at.strftime('%Y-%m-%d %H:%M')
        })
    
    return JsonResponse({'orders': orders_data})

@login_required
@user_passes_test(is_admin)
def admin_all_orders(request):
    """Get all orders with optional status filter"""
    status_filter = request.GET.get('status', 'all')
    
    orders = Order.objects.select_related('user').order_by('-created_at')
    
    if status_filter != 'all':
        orders = orders.filter(status__iexact=status_filter)
    
    orders_data = []
    for order in orders:
        orders_data.append({
            'id': order.id,
            'order_number': f'ORD-{order.id:05d}',
            'customer': {
                'name': order.user.username if order.user else 'Guest',
                'email': order.user.email if order.user else 'N/A'
            },
            'total': float(order.total),
            'status': order.status,
            'created_at': order.created_at.strftime('%Y-%m-%d %H:%M'),
            'items_count': order.items.count() if hasattr(order, 'items') else 0
        })
    
    return JsonResponse({'orders': orders_data})

@login_required
@user_passes_test(is_admin)
def admin_users(request):
    """Get users list with optional status filter"""
    status_filter = request.GET.get('status', 'all')
    
    users = User.objects.filter(is_staff=False)
    
    # Calculate online status (users active in last 15 minutes)
    fifteen_min_ago = timezone.now() - timedelta(minutes=15)
    
    users_data = []
    online_count = 0
    
    for user in users:
        is_online = user.last_login and user.last_login >= fifteen_min_ago
        if is_online:
            online_count += 1
        
        if status_filter == 'online' and not is_online:
            continue
        if status_filter == 'offline' and is_online:
            continue
        
        # Get user orders
        user_orders = Order.objects.filter(user=user)
        total_spent = user_orders.filter(
            status__in=['Delivered', 'Completed']
        ).aggregate(Sum('total'))['total__sum'] or 0
        
        users_data.append({
            'id': user.id,
            'name': user.get_full_name() or user.username,
            'username': user.username,
            'email': user.email,
            'is_online': is_online,
            'last_active': user.last_login.strftime('%Y-%m-%d %H:%M') if user.last_login else 'Never',
            'order_count': user_orders.count(),
            'total_spent': float(total_spent),
            'date_joined': user.date_joined.strftime('%Y-%m-%d')
        })
    
    return JsonResponse({
        'users': users_data,
        'total_users': len(users_data),
        'online_users': online_count
    })

@login_required
@user_passes_test(is_admin)
def admin_inventory(request):
    """Get inventory/food items with optional category filter"""
    category_filter = request.GET.get('category', 'all')
    
    items = Item.objects.select_related('category')
    
    if category_filter != 'all':
        items = items.filter(category__name=category_filter)
    
    items_data = []
    for item in items:
        items_data.append({
            'id': item.id,
            'name': item.name,
            'category': item.category.name if item.category else 'Uncategorized',
            'price': float(item.price),
            'stock': getattr(item, 'stock', 100),  # Default stock if not in model
            'image': item.image.url if item.image else '/static/images/placeholder.jpg',
            'description': item.description or '',
            'rating': float(getattr(item, 'rating', 0))
        })
    
    # Get all categories
    categories = Category.objects.values_list('name', flat=True)
    
    return JsonResponse({
        'items': items_data,
        'categories': list(categories)
    })

@login_required
@user_passes_test(is_admin)
def admin_feedback(request):
    """Get customer feedback/reviews with optional rating filter"""
    rating_filter = request.GET.get('rating', 'all')
    
    feedback = Feedback.objects.select_related('user').order_by('-created_at')
    
    if rating_filter != 'all':
        feedback = feedback.filter(rating=int(rating_filter))
    
    feedback_data = []
    for fb in feedback:
        feedback_data.append({
            'id': fb.id,
            'name': fb.user.username if fb.user else fb.name,
            'rating': fb.rating,
            'description': fb.description,
            'date': fb.created_at.strftime('%Y-%m-%d %H:%M'),
            'item': fb.item.name if hasattr(fb, 'item') and fb.item else 'General'
        })
    
    # Calculate average rating
    avg_rating = feedback.aggregate(Avg('rating'))['rating__avg'] or 0
    
    return JsonResponse({
        'feedback': feedback_data,
        'average_rating': round(avg_rating, 2),
        'total_reviews': feedback.count()
    })

@login_required
@user_passes_test(is_admin)
def admin_top_items(request):
    """Get top selling items"""
    time_range = request.GET.get('range', 'week')
    
    # Calculate date range
    now = timezone.now()
    if time_range == 'day':
        start_date = now - timedelta(days=1)
    elif time_range == 'week':
        start_date = now - timedelta(weeks=1)
    elif time_range == 'month':
        start_date = now - timedelta(days=30)
    else:
        start_date = now - timedelta(weeks=1)
    
    # This would need a proper OrderItem model to work correctly
    # For now, returning sample data structure
    items = Item.objects.all()[:5]
    
    items_data = [] 
    for item in items:
        items_data.append({
            'id': item.id,
            'name': item.name,
            'sales_count': 0,  # Would come from OrderItem aggregation
            'revenue': 0,      # Would come from OrderItem aggregation
            'category': item.category.name if item.category else 'Uncategorized'
        })
    
    return JsonResponse({'items': items_data})