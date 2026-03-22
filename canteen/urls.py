from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('menu/', views.menu, name='menu'),

    # Auth
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('signup/', views.signup, name='signup'),
    path('admin-login/', views.admin_login, name='admin_login'),

    # User
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('place-order/', views.place_order, name='place_order'),
    path('orders/', views.my_orders, name='my_orders'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/bill/', views.order_bill, name='order_bill'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/mark-read/', views.mark_notifications_read, name='mark_notifications_read'),
    path('food/<int:item_id>/nutrition/', views.food_nutrition, name='food_nutrition'),

    # Admin
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/menu/', views.staff_menu, name='staff_menu'),
    path('staff/food/add/', views.add_food, name='add_food'),
    path('staff/food/<int:item_id>/edit/', views.edit_food, name='edit_food'),
    path('staff/food/<int:item_id>/delete/', views.delete_food, name='delete_food'),
    path('staff/food/<int:item_id>/stock/', views.update_stock, name='update_stock'),
    path('staff/orders/', views.staff_orders, name='staff_orders'),
    path('staff/orders/<int:order_id>/status/', views.update_order_status, name='update_order_status'),
    path('staff/orders/<int:order_id>/payment/', views.update_payment_status, name='update_payment_status'),
    path('staff/reports/', views.staff_reports, name='staff_reports'),
    path('staff/preorders/', views.staff_preorders, name='staff_preorders'),
    path('staff/reports/data/', views.reports_data, name='reports_data'),
]
