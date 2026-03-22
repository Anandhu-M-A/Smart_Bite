from django.contrib import admin
from .models import UserProfile, Category, FoodItem, Order, OrderItem, Cart, CartItem, Notification

admin.site.register(UserProfile)
admin.site.register(Category)
admin.site.register(FoodItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Notification)
