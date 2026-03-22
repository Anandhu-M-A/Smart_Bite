from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from canteen.models import Category, FoodItem, UserProfile


class Command(BaseCommand):
    help = 'Seed initial data for the canteen system'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding data...')

        # Create superuser / canteen admin
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@smartbite.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('✅ Admin created: admin / admin123'))
        else:
            admin = User.objects.get(username='admin')
            self.stdout.write('ℹ️  Admin already exists')

        # Create a demo staff user
        if not User.objects.filter(username='staff').exists():
            staff = User.objects.create_user('staff', 'staff@smartbite.com', 'staff123')
            staff.is_staff = True
            staff.save()
            self.stdout.write(self.style.SUCCESS('✅ Staff user created: staff / staff123'))

        # Create demo regular user
        if not User.objects.filter(username='student1').exists():
            student = User.objects.create_user(
                'student1', 'student@smartbite.com', 'student123',
                first_name='Arjun', last_name='Kumar'
            )
            UserProfile.objects.create(
                user=student, user_type='student', department='Computer Science'
            )
            self.stdout.write(self.style.SUCCESS('✅ Demo student: student1 / student123'))

        # Categories
        categories_data = [
            ('Meals', '🍛'),
            ('Snacks', '🍿'),
            ('Beverages', '☕'),
            ('Desserts', '🍰'),
            ('Breakfast', '🥞'),
            ('South Indian', '🥘'),
        ]

        categories = {}
        for name, icon in categories_data:
            cat, created = Category.objects.get_or_create(name=name, defaults={'icon': icon})
            categories[name] = cat
            if created:
                self.stdout.write(f'  📂 Category: {icon} {name}')

        # Food items
        foods = [
            # Meals
            ('Chicken Biryani', 'Meals', 'Aromatic basmati rice cooked with tender chicken and spices', 65, 50, 520, 28, 62, 14, 3, '1 plate (400g)'),
            ('Veg Meals', 'Meals', 'Full veg meal with rice, sambar, rasam, and 3 curries', 35, 80, 450, 12, 78, 8, 5, '1 plate (500g)'),
            ('Egg Rice', 'Meals', 'Fried rice with scrambled eggs and vegetables', 45, 40, 480, 16, 68, 12, 2, '1 plate (350g)'),
            ('Fish Curry Rice', 'Meals', 'Kerala style fish curry with steamed rice', 75, 30, 550, 32, 65, 18, 2, '1 plate (450g)'),

            # Snacks
            ('Samosa', 'Snacks', 'Crispy fried pastry with spiced potato filling', 10, 100, 150, 3, 18, 8, 2, '1 piece (80g)'),
            ('Vada', 'Snacks', 'South Indian crispy lentil fritters', 8, 120, 120, 4, 15, 6, 1, '1 piece (60g)'),
            ('Bread Omelette', 'Snacks', 'Egg omelette stuffed between toasted bread slices', 25, 60, 320, 14, 30, 16, 1, '1 serving (180g)'),
            ('Sandwich', 'Snacks', 'Veg/egg sandwich with fresh vegetables', 30, 50, 280, 10, 38, 10, 3, '1 sandwich (160g)'),
            ('Puffs', 'Snacks', 'Flaky puff pastry with veg or egg filling', 15, 80, 220, 5, 26, 11, 1, '1 piece (90g)'),

            # Beverages
            ('Tea', 'Beverages', 'Hot masala chai with ginger and cardamom', 10, 200, 45, 1, 6, 2, 0, '1 cup (150ml)'),
            ('Coffee', 'Beverages', 'Filter coffee with frothy milk', 12, 150, 55, 2, 7, 2, 0, '1 cup (150ml)'),
            ('Lemon Juice', 'Beverages', 'Fresh squeezed lemon juice with a pinch of salt', 20, 80, 60, 0, 14, 0, 0, '1 glass (200ml)'),
            ('Lassi', 'Beverages', 'Thick chilled yogurt drink', 30, 50, 180, 6, 28, 4, 0, '1 glass (250ml)'),

            # Breakfast
            ('Idli Sambar', 'Breakfast', 'Steamed rice cakes with lentil soup and chutneys', 20, 70, 280, 8, 52, 4, 4, '2 pieces + sambar'),
            ('Dosa', 'Breakfast', 'Thin crispy rice crepe with sambar and coconut chutney', 25, 60, 320, 7, 58, 8, 3, '1 dosa'),
            ('Poha', 'Breakfast', 'Flattened rice cooked with onions, mustard seeds and peanuts', 20, 50, 250, 5, 46, 6, 3, '1 plate (200g)'),
            ('Upma', 'Breakfast', 'Savory semolina porridge with vegetables', 18, 45, 220, 6, 38, 5, 3, '1 plate (180g)'),

            # Desserts
            ('Gulab Jamun', 'Desserts', 'Soft milk-solid based dessert soaked in sugar syrup', 15, 60, 175, 3, 30, 6, 0, '2 pieces (80g)'),
            ('Halwa', 'Desserts', 'Semolina pudding made with ghee and nuts', 20, 40, 240, 3, 38, 9, 1, '1 serving (120g)'),
            ('Ice Cream', 'Desserts', 'Chilled creamy dessert in various flavors', 25, 50, 200, 4, 30, 9, 0, '1 scoop (100g)'),

            # South Indian
            ('Uttapam', 'South Indian', 'Thick rice pancake topped with onions and tomatoes', 30, 40, 350, 9, 60, 7, 4, '1 piece'),
            ('Rava Dosa', 'South Indian', 'Crispy semolina crepe with green chillies and curry leaves', 35, 35, 380, 8, 65, 10, 3, '1 dosa'),
            ('Medu Vada', 'South Indian', 'Crispy donut-shaped lentil fritters', 20, 70, 200, 7, 24, 9, 2, '2 pieces'),
        ]

        count = 0
        for name, cat_name, desc, price, stock, cal, prot, carb, fat, fiber, serving in foods:
            if not FoodItem.objects.filter(name=name).exists():
                FoodItem.objects.create(
                    name=name,
                    category=categories.get(cat_name),
                    description=desc,
                    price=price,
                    stock=stock,
                    calories=cal,
                    protein=prot,
                    carbohydrates=carb,
                    fat=fat,
                    fiber=fiber,
                    serving_size=serving,
                    is_available=True,
                )
                count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Created {count} food items'))
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('🎉 Seeding complete!'))
        self.stdout.write('')
        self.stdout.write('─' * 50)
        self.stdout.write('LOGIN CREDENTIALS:')
        self.stdout.write('  Staff Portal  → admin / admin123')
        self.stdout.write('              → staff / staff123')
        self.stdout.write('  User Portal   → student1 / student123')
        self.stdout.write('  Staff Secret  → CANTEEN2024ADMIN')
        self.stdout.write('─' * 50)
