from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from Base_App import views

urlpatterns = [
    path('django-admin/', admin.site.urls, name='django_admin'),

    # Authentication
    path('login/', views.LoginView, name='login'),
    path('signup/', views.SignupView, name='signup'),
    path('logout/', views.LogoutView, name='logout'),

    # User Views
    path('', views.HomeView, name='Home'),
    path('book-table/', views.BookTableView, name='Book_Table'),
    path('menu/', views.MenuView, name='Menu'),
    path('about/', views.AboutView, name='About'),
    path('feedback/', views.FeedbackView, name='Feedback_Form'),

    # Cart & Checkout
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('get-cart-items/', views.get_cart_items, name='get_cart_items'),
    path('cart/', views.CartView, name='cart'),
    path('update-cart-quantity/', views.update_cart_quantity, name='update_cart_quantity'),
    path('remove-from-cart/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('place-order/', views.place_order, name='place_order'),
    path('order-history/', views.order_history, name='order_history'),
    
    # User Settings
    path('settings/', views.user_settings, name='user_settings'),
    path('update-profile/', views.update_user_profile, name='update_profile'),
    path('update-password/', views.update_user_password, name='update_password'),
    path('upload-profile-picture/', views.upload_profile_picture, name='upload_profile_picture'),
    path('delete-profile-picture/', views.delete_profile_picture, name='delete_profile_picture'),
    path('get-user-data/', views.get_user_data, name='get_user_data'),
    
    # Admin Dashboard
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/statistics/', views.admin_statistics, name='admin_statistics'),
    path('admin/recent-orders/', views.admin_recent_orders, name='admin_recent_orders'),
    path('admin/all-orders/', views.admin_all_orders, name='admin_all_orders'),
    path('admin/order-details/<int:order_id>/', views.admin_order_details, name='admin_order_details'),  
    path('admin/update-order-status/', views.admin_update_order_status, name='admin_update_order_status'),
    path('admin/top-items/', views.admin_top_items, name='admin_top_items'),
    path('admin/customers/', views.admin_customers, name='admin_customers'),
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/inventory/', views.admin_inventory, name='admin_inventory'),
    path('admin/feedback/', views.admin_feedback, name='admin_feedback'),
    path('admin/analytics-data/', views.admin_analytics_data, name='admin_analytics_data'),
    path('admin/delete-order/', views.admin_delete_order, name='admin_delete_order'),
    
    # Admin Menu Management
    path('admin/menu-management/', views.admin_menu_management, name='admin_menu_management'),
    path('admin/add-menu-item/', views.admin_add_menu_item, name='admin_add_menu_item'),
    path('admin/update-menu-item/', views.admin_update_menu_item, name='admin_update_menu_item'),
    path('admin/delete-menu-item/', views.admin_delete_menu_item, name='admin_delete_menu_item'),
    path('admin/add-category/', views.admin_add_category, name='admin_add_category'),
    
    # Legacy routes (for compatibility)
    path('admin/add-item/', views.admin_add_item, name='admin_add_item'),
    path('admin/delete-item/', views.admin_delete_item, name='admin_delete_item'),

     # Order History URLs
    path('order-history/', views.order_history, name='order_history'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('reorder/<int:order_id>/', views.reorder, name='reorder'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)