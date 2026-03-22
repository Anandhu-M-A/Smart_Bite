from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Sum, Count, Q
from django.utils import timezone
from django.conf import settings
from datetime import timedelta, date
import json

from .models import (
    UserProfile, Category, FoodItem, Order, OrderItem,
    Cart, CartItem, Notification
)


def is_staff_user(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


# ─── Public Views ─────────────────────────────────────────────────────────────

def home(request):
    categories = Category.objects.all()
    featured = FoodItem.objects.filter(is_available=True, stock__gt=0)[:6]
    return render(request, 'canteen/home.html', {
        'categories': categories,
        'featured': featured,
    })


def menu(request):
    categories = Category.objects.all()
    category_id = request.GET.get('category')
    search = request.GET.get('search', '')

    items = FoodItem.objects.filter(is_available=True)
    if category_id:
        items = items.filter(category_id=category_id)
    if search:
        items = items.filter(name__icontains=search)

    cart_items = {}
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        for ci in cart.cart_items.all():
            cart_items[ci.food_item_id] = ci.quantity

    return render(request, 'canteen/menu.html', {
        'items': items,
        'categories': categories,
        'selected_category': category_id,
        'search': search,
        'cart_items': cart_items,
    })


def food_nutrition(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    data = {
        'name': item.name,
        'serving_size': item.serving_size,
        'calories': item.calories,
        'protein': float(item.protein),
        'carbohydrates': float(item.carbohydrates),
        'fat': float(item.fat),
        'fiber': float(item.fiber),
    }
    return JsonResponse(data)


# ─── Auth Views ───────────────────────────────────────────────────────────────

def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            if user.is_staff:
                messages.error(request, 'Please use the Staff Login portal.')
                return redirect('admin_login')
            login(request, user)
            return redirect('user_dashboard')
        messages.error(request, 'Invalid credentials.')
    return render(request, 'canteen/login.html')


def admin_login(request):
    if request.user.is_authenticated and is_staff_user(request.user):
        return redirect('staff_dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        secret = request.POST.get('secret_key')
        if secret != settings.CANTEEN_ADMIN_SECRET:
            messages.error(request, 'Invalid staff secret key.')
            return render(request, 'canteen/admin_login.html')
        user = authenticate(request, username=username, password=password)
        if user and user.is_staff:
            login(request, user)
            return redirect('staff_dashboard')
        messages.error(request, 'Invalid credentials or insufficient permissions.')
    return render(request, 'canteen/admin_login.html')


def user_logout(request):
    logout(request)
    return redirect('home')


def signup(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        user_type = request.POST.get('user_type')
        phone = request.POST.get('phone', '')
        department = request.POST.get('department', '')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'canteen/signup.html')

        user = User.objects.create_user(
            username=username, email=email, password=password,
            first_name=first_name, last_name=last_name
        )
        UserProfile.objects.create(
            user=user, user_type=user_type, phone=phone, department=department
        )
        login(request, user)
        messages.success(request, f'Welcome, {first_name}! Your account has been created.')
        return redirect('user_dashboard')
    return render(request, 'canteen/signup.html')


# ─── User Views ───────────────────────────────────────────────────────────────

@login_required
def user_dashboard(request):
    if is_staff_user(request.user):
        return redirect('staff_dashboard')
    orders = Order.objects.filter(user=request.user)[:5]
    notifications = Notification.objects.filter(user=request.user, is_read=False)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return render(request, 'canteen/user_dashboard.html', {
        'orders': orders,
        'notifications': notifications,
        'cart': cart,
    })


@login_required
def cart_view(request):
    if is_staff_user(request.user):
        return redirect('staff_dashboard')
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return render(request, 'canteen/cart.html', {'cart': cart})


@login_required
def add_to_cart(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    if not item.in_stock:
        return JsonResponse({'success': False, 'message': 'Item out of stock'})
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, food_item=item)
    if not created:
        if cart_item.quantity < item.stock:
            cart_item.quantity += 1
            cart_item.save()
    return JsonResponse({
        'success': True,
        'quantity': cart_item.quantity,
        'cart_total': float(cart.total),
        'cart_count': cart.item_count,
    })


@login_required
def update_cart(request, item_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        quantity = int(data.get('quantity', 0))
        cart = get_object_or_404(Cart, user=request.user)
        item = get_object_or_404(FoodItem, id=item_id)
        cart_item = get_object_or_404(CartItem, cart=cart, food_item=item)
        if quantity <= 0:
            cart_item.delete()
        else:
            cart_item.quantity = min(quantity, item.stock)
            cart_item.save()
        return JsonResponse({
            'success': True,
            'subtotal': float(cart_item.subtotal) if quantity > 0 else 0,
            'cart_total': float(cart.total),
            'cart_count': cart.item_count,
        })


@login_required
def remove_from_cart(request, item_id):
    cart = get_object_or_404(Cart, user=request.user)
    CartItem.objects.filter(cart=cart, food_item_id=item_id).delete()
    return JsonResponse({
        'success': True,
        'cart_total': float(cart.total),
        'cart_count': cart.item_count,
    })


@login_required
def checkout(request):
    if is_staff_user(request.user):
        return redirect('staff_dashboard')
    cart, _ = Cart.objects.get_or_create(user=request.user)
    if not cart.cart_items.exists():
        return redirect('cart')
    return render(request, 'canteen/checkout.html', {'cart': cart})


@login_required
def place_order(request):
    if request.method != 'POST':
        return redirect('checkout')
    cart, _ = Cart.objects.get_or_create(user=request.user)
    if not cart.cart_items.exists():
        return redirect('cart')

    payment_method = request.POST.get('payment_method', 'cash')
    is_preorder = request.POST.get('is_preorder') == 'on'
    preorder_time = request.POST.get('preorder_time')
    notes = request.POST.get('notes', '')

    order = Order.objects.create(
        user=request.user,
        payment_method=payment_method,
        is_preorder=is_preorder,
        notes=notes,
        status='confirmed',
    )

    if is_preorder and preorder_time:
        from datetime import datetime
        try:
            order.preorder_time = datetime.fromisoformat(preorder_time)
            order.save()
        except ValueError:
            pass

    for cart_item in cart.cart_items.all():
        OrderItem.objects.create(
            order=order,
            food_item=cart_item.food_item,
            quantity=cart_item.quantity,
            price=cart_item.food_item.price,
        )

    order.calculate_total()
    cart.cart_items.all().delete()

    Notification.objects.create(
        user=request.user,
        order=order,
        message=f'Your order #{order.token} has been placed successfully! Total: ₹{order.total_amount}'
    )

    messages.success(request, f'Order placed! Your token is #{order.token}')
    return redirect('order_detail', order_id=order.id)


@login_required
def my_orders(request):
    if is_staff_user(request.user):
        return redirect('staff_dashboard')
    orders = Order.objects.filter(user=request.user)
    return render(request, 'canteen/my_orders.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'canteen/order_detail.html', {'order': order})


@login_required
def order_bill(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.payment_status != 'paid':
        messages.error(request, 'Bill is available only after payment is confirmed.')
        return redirect('order_detail', order_id=order.id)
    return render(request, 'canteen/bill.html', {'order': order})


@login_required
def notifications(request):
    notifs = Notification.objects.filter(user=request.user)
    notifs.filter(is_read=False).update(is_read=True)
    return render(request, 'canteen/notifications.html', {'notifications': notifs})


@login_required
def mark_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return JsonResponse({'success': True})


# ─── Staff Views ──────────────────────────────────────────────────────────────

def staff_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not is_staff_user(request.user):
            return redirect('admin_login')
        return view_func(request, *args, **kwargs)
    return wrapper


@staff_required
def staff_dashboard(request):
    today = timezone.now().date()
    today_orders = Order.objects.filter(created_at__date=today)
    today_revenue = today_orders.filter(payment_status='paid').aggregate(
        total=Sum('total_amount'))['total'] or 0
    pending_orders = Order.objects.filter(status__in=['confirmed', 'preparing']).count()
    total_items = FoodItem.objects.count()
    low_stock = FoodItem.objects.filter(stock__lt=5, stock__gt=0).count()

    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]

    return render(request, 'canteen/staff/dashboard.html', {
        'today_revenue': today_revenue,
        'today_orders': today_orders.count(),
        'pending_orders': pending_orders,
        'total_items': total_items,
        'low_stock': low_stock,
        'recent_orders': recent_orders,
    })


@staff_required
def staff_menu(request):
    categories = Category.objects.all()
    items = FoodItem.objects.select_related('category').all()
    return render(request, 'canteen/staff/menu.html', {
        'items': items,
        'categories': categories,
    })


@staff_required
def add_food(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        description = request.POST.get('description', '')
        price = request.POST.get('price')
        stock = request.POST.get('stock', 0)
        image = request.FILES.get('image')

        calories = request.POST.get('calories', 0)
        protein = request.POST.get('protein', 0)
        carbs = request.POST.get('carbohydrates', 0)
        fat = request.POST.get('fat', 0)
        fiber = request.POST.get('fiber', 0)
        serving_size = request.POST.get('serving_size', '1 serving')

        category = None
        if category_id:
            category_name = request.POST.get('new_category', '')
            if category_id == 'new' and category_name:
                category, _ = Category.objects.get_or_create(name=category_name)
            else:
                category = get_object_or_404(Category, id=category_id)

        item = FoodItem.objects.create(
            name=name, category=category, description=description,
            price=price, stock=stock, image=image,
            calories=calories, protein=protein, carbohydrates=carbs,
            fat=fat, fiber=fiber, serving_size=serving_size,
        )
        messages.success(request, f'"{item.name}" added successfully!')
        return redirect('staff_menu')
    return render(request, 'canteen/staff/food_form.html', {'categories': categories, 'action': 'Add'})


@staff_required
def edit_food(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    categories = Category.objects.all()
    if request.method == 'POST':
        item.name = request.POST.get('name')
        item.description = request.POST.get('description', '')
        item.price = request.POST.get('price')
        item.stock = request.POST.get('stock', 0)
        item.is_available = request.POST.get('is_available') == 'on'
        item.calories = request.POST.get('calories', 0)
        item.protein = request.POST.get('protein', 0)
        item.carbohydrates = request.POST.get('carbohydrates', 0)
        item.fat = request.POST.get('fat', 0)
        item.fiber = request.POST.get('fiber', 0)
        item.serving_size = request.POST.get('serving_size', '1 serving')
        cat_id = request.POST.get('category')
        if cat_id:
            item.category = get_object_or_404(Category, id=cat_id)
        if request.FILES.get('image'):
            item.image = request.FILES.get('image')
        item.save()
        messages.success(request, f'"{item.name}" updated successfully!')
        return redirect('staff_menu')
    return render(request, 'canteen/staff/food_form.html', {
        'item': item, 'categories': categories, 'action': 'Edit'
    })


@staff_required
def delete_food(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    if request.method == 'POST':
        name = item.name
        item.delete()
        messages.success(request, f'"{name}" deleted.')
        return redirect('staff_menu')
    return render(request, 'canteen/staff/confirm_delete.html', {'item': item})


@staff_required
def update_stock(request, item_id):
    if request.method == 'POST':
        item = get_object_or_404(FoodItem, id=item_id)
        data = json.loads(request.body)
        action = data.get('action')
        amount = int(data.get('amount', 1))
        if action == 'add':
            item.stock += amount
        elif action == 'set':
            item.stock = amount
        item.save()
        return JsonResponse({'success': True, 'stock': item.stock})


@staff_required
def staff_orders(request):
    status_filter = request.GET.get('status', '')
    orders = Order.objects.select_related('user').prefetch_related('items__food_item')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'canteen/staff/orders.html', {
        'orders': orders,
        'status_filter': status_filter,
    })


@staff_required
def update_order_status(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        data = json.loads(request.body)
        new_status = data.get('status')
        valid = ['pending', 'confirmed', 'preparing', 'cooked', 'delivered', 'cancelled']
        if new_status in valid:
            order.status = new_status
            order.save()

            # Deduct stock when delivered
            if new_status == 'delivered':
                for item in order.items.all():
                    fi = item.food_item
                    fi.stock = max(0, fi.stock - item.quantity)
                    fi.save()

            # Notify user when cooked
            if new_status == 'cooked' and not order.notification_sent:
                Notification.objects.create(
                    user=order.user,
                    order=order,
                    message=f'🍽️ Your order #{order.token} is ready for pickup!'
                )
                order.notification_sent = True
                order.save()

        return JsonResponse({'success': True, 'status': order.get_status_display()})


@staff_required
def update_payment_status(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        data = json.loads(request.body)
        payment_status = data.get('payment_status')
        if payment_status in ['pending', 'paid', 'failed']:
            order.payment_status = payment_status
            order.save()
            if payment_status == 'paid':
                Notification.objects.create(
                    user=order.user,
                    order=order,
                    message=f'✅ Payment confirmed for order #{order.token}. Amount: ₹{order.total_amount}'
                )
        return JsonResponse({'success': True})


@staff_required
def staff_preorders(request):
    preorders = Order.objects.filter(is_preorder=True).select_related('user').order_by('preorder_time')
    return render(request, 'canteen/staff/preorders.html', {'preorders': preorders})


@staff_required
def staff_reports(request):
    return render(request, 'canteen/staff/reports.html')


@staff_required
def reports_data(request):
    period = request.GET.get('period', 'daily')
    today = timezone.now().date()

    if period == 'daily':
        start = today
    elif period == 'weekly':
        start = today - timedelta(days=7)
    else:
        start = today - timedelta(days=30)

    orders = Order.objects.filter(created_at__date__gte=start, payment_status='paid')
    total_revenue = orders.aggregate(total=Sum('total_amount'))['total'] or 0
    total_orders = orders.count()

    # Top items
    top_items = (
        OrderItem.objects
        .filter(order__in=orders)
        .values('food_item__name')
        .annotate(total_qty=Sum('quantity'), total_rev=Sum('price'))
        .order_by('-total_qty')[:5]
    )

    # Daily breakdown (last 7 or 30 days)
    days = 7 if period != 'monthly' else 30
    daily_data = []
    for i in range(days - 1, -1, -1):
        day = today - timedelta(days=i)
        rev = Order.objects.filter(
            created_at__date=day, payment_status='paid'
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        daily_data.append({'date': str(day), 'revenue': float(rev)})

    return JsonResponse({
        'total_revenue': float(total_revenue),
        'total_orders': total_orders,
        'top_items': list(top_items),
        'daily_data': daily_data,
    })
