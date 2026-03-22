# 🍽️ SmartBite — Smart Canteen Management System

A full-featured Django canteen management system with professional UI for campus use.

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py makemigrations
python manage.py migrate

# 3. Seed sample data (menu items + demo users)
python manage.py seed_data

# 4. Start server
python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser.

---

## 🔑 Login Credentials (after seeding)

| Role | Username | Password | Portal |
|------|----------|----------|--------|
| Admin | `admin` | `admin123` | Staff Portal |
| Staff | `staff` | `staff123` | Staff Portal |
| Student | `student1` | `student123` | User Portal |

**Staff Secret Key:** `CANTEEN2024ADMIN`  
*(Required to access the staff login portal — change in `settings.py`)*

---

## 📋 Features

### 👤 User Portal (Students / Teachers / Staff)
- ✅ Sign up / Sign in
- ✅ Browse full menu with categories & search
- ✅ View nutrition info (calories, protein, carbs, fat, fiber)
- ✅ Add to cart, adjust quantities
- ✅ Checkout with cash or online payment selection
- ✅ Pre-order (schedule food for a future time)
- ✅ Smart token generation for each order
- ✅ Real-time order status tracking
- ✅ Notification when food is ready 🔔
- ✅ View/print bill after payment

### 👨‍🍳 Staff Portal (Canteen Admin)
- ✅ Unique secret-key secured login
- ✅ Dashboard with live KPIs (revenue, orders, stock alerts)
- ✅ Add / Edit / Delete food items
- ✅ Update stock quantities (increment/decrement/set)
- ✅ Manage all orders in real time
- ✅ Status workflow: Confirmed → Preparing → Cooked → Delivered
- ✅ "Mark as Cooked" → Instantly alerts user
- ✅ Confirm payment (cash / online)
- ✅ Auto stock deduction on delivery
- ✅ View pre-orders scheduled for future times
- ✅ Daily / Weekly / Monthly revenue reports
- ✅ Top-selling items chart

---

## 🗂️ Project Structure

```
canteen_project/
├── manage.py
├── requirements.txt
├── setup.sh
├── canteen_project/
│   ├── settings.py        # Django settings
│   └── urls.py            # Root URL config
└── canteen/
    ├── models.py          # Database models
    ├── views.py           # All view logic
    ├── urls.py            # App URL patterns
    ├── admin.py           # Django admin registration
    ├── templatetags/
    │   └── canteen_tags.py  # Custom template filters
    ├── management/
    │   └── commands/
    │       └── seed_data.py  # Data seeder
    └── templates/
        └── canteen/
            ├── base.html         # Base layout
            ├── home.html         # Landing page
            ├── menu.html         # Menu browser
            ├── login.html        # User login
            ├── signup.html       # Registration
            ├── admin_login.html  # Staff login
            ├── cart.html         # Shopping cart
            ├── checkout.html     # Checkout
            ├── user_dashboard.html
            ├── my_orders.html
            ├── order_detail.html
            ├── bill.html         # Printable receipt
            ├── notifications.html
            └── staff/
                ├── base_staff.html    # Staff sidebar layout
                ├── dashboard.html     # Staff KPI dashboard
                ├── menu.html          # Menu management
                ├── food_form.html     # Add/edit food
                ├── orders.html        # Order management
                ├── preorders.html     # Pre-order view
                ├── reports.html       # Revenue analytics
                └── confirm_delete.html
```

---

## ⚙️ Configuration

### Change Staff Secret Key
In `canteen_project/settings.py`:
```python
CANTEEN_ADMIN_SECRET = 'YOUR_NEW_SECRET_KEY'
```

### Production Settings
Before going to production:
1. Change `SECRET_KEY` to a random value
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS`
4. Switch to PostgreSQL (update `DATABASES`)
5. Set up proper `STATIC_ROOT` and run `collectstatic`

---

## 📊 Database Models

- **UserProfile** — Extends User with type (student/teacher/non-teaching), phone, department
- **Category** — Food categories with icons
- **FoodItem** — Menu items with nutrition data
- **Order** — Customer orders with token, status, payment tracking
- **OrderItem** — Individual items in an order
- **Cart / CartItem** — Shopping cart
- **Notification** — In-app alerts for users

---

## 🎨 Tech Stack

- **Backend:** Python Django 4.2
- **Frontend:** Vanilla HTML/CSS/JS (no framework dependencies)
- **Fonts:** Syne (headings) + DM Sans (body) via Google Fonts
- **Icons:** Font Awesome 6
- **Charts:** Chart.js 4
- **Database:** SQLite (dev) → PostgreSQL (production)

---

Made with ❤️ for smart campus dining.
