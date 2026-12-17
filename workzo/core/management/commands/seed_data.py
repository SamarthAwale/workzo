"""
Management command: python3 manage.py seed_data

Seeds the database with:
  - 8 service categories
  - 1 superadmin
  - 3 approved worker accounts with services
  - 2 customer accounts
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import ServiceCategory, WorkerProfile, UserProfile, Service


CATEGORIES = [
    ('Plumbing',        '🔧'),
    ('Electrical',      '⚡'),
    ('Cleaning',        '🧹'),
    ('Carpentry',       '🪚'),
    ('Painting',        '🎨'),
    ('AC Repair',       '❄️'),
    ('Appliance Repair','🔌'),
    ('Gardening',       '🌿'),
]

WORKERS = [
    {
        'username': 'ramesh_plumber', 'first_name': 'Ramesh', 'last_name': 'Kumar',
        'email': 'ramesh@workzo.com', 'phone': '9876543210', 'city': 'Mumbai',
        'experience': 8, 'hourly_rate': 350, 'bio': 'Expert plumber with 8 years of experience in pipe repair, fitting, and bathroom installations.',
        'skills': ['Plumbing'],
        'services': [
            {'title': 'Pipe Leak Repair', 'category': 'Plumbing', 'price': 499, 'duration': 60, 'description': 'Fast and reliable pipe leak detection and repair using quality materials.'},
            {'title': 'Bathroom Fitting', 'category': 'Plumbing', 'price': 1299, 'duration': 180, 'description': 'Complete bathroom tap, shower, and fixture installation and replacement.'},
        ]
    },
    {
        'username': 'priya_electrician', 'first_name': 'Priya', 'last_name': 'Sharma',
        'email': 'priya@workzo.com', 'phone': '9812345678', 'city': 'Delhi',
        'experience': 5, 'hourly_rate': 400, 'bio': 'Certified electrician specializing in home wiring, switchboard upgrades, and appliance installation.',
        'skills': ['Electrical', 'Appliance Repair'],
        'services': [
            {'title': 'Home Wiring & Repair', 'category': 'Electrical', 'price': 799, 'duration': 90, 'description': 'Diagnose and fix wiring issues, install switchboards, and electrical safety checks.'},
            {'title': 'Fan & Light Installation', 'category': 'Electrical', 'price': 299, 'duration': 45, 'description': 'Professional installation of ceiling fans, LED lights, and fixtures.'},
        ]
    },
    {
        'username': 'suresh_cleaner', 'first_name': 'Suresh', 'last_name': 'Patel',
        'email': 'suresh@workzo.com', 'phone': '9823456789', 'city': 'Bangalore',
        'experience': 3, 'hourly_rate': 250, 'bio': 'Professional deep cleaning service for homes and offices using eco-friendly products.',
        'skills': ['Cleaning', 'Gardening'],
        'services': [
            {'title': 'Deep Home Cleaning', 'category': 'Cleaning', 'price': 999, 'duration': 240, 'description': 'Complete home deep cleaning including kitchen, bathrooms, floors, and walls.'},
            {'title': 'Sofa & Carpet Cleaning', 'category': 'Cleaning', 'price': 599, 'duration': 120, 'description': 'Professional steam cleaning for sofas, carpets, and upholstery.'},
        ]
    },
]

CUSTOMERS = [
    {'username': 'customer1', 'first_name': 'Ananya', 'last_name': 'Singh', 'email': 'ananya@test.com', 'phone': '9900001111', 'city': 'Mumbai'},
    {'username': 'customer2', 'first_name': 'Vikram', 'last_name': 'Rao',   'email': 'vikram@test.com', 'phone': '9900002222', 'city': 'Delhi'},
]


class Command(BaseCommand):
    help = 'Seeds the Workzo database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding Workzo database...\n')

        # ── Categories ──────────────────────────────────
        self.stdout.write('  Creating categories...')
        cat_map = {}
        for name, icon in CATEGORIES:
            cat, created = ServiceCategory.objects.get_or_create(
                name=name, defaults={'icon': icon, 'description': f'{name} services by skilled professionals'}
            )
            cat_map[name] = cat
            if created:
                self.stdout.write(f'    ✅ {icon} {name}')

        # ── Superuser ────────────────────────────────────
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@workzo.com', 'admin123')
            self.stdout.write('  ✅ Superuser: admin / admin123')

        # ── Workers ──────────────────────────────────────
        self.stdout.write('  Creating workers...')
        for w in WORKERS:
            if User.objects.filter(username=w['username']).exists():
                user = User.objects.get(username=w['username'])
            else:
                user = User.objects.create_user(
                    username=w['username'], password='worker123',
                    first_name=w['first_name'], last_name=w['last_name'],
                    email=w['email']
                )

            wp, _ = WorkerProfile.objects.get_or_create(
                user=user,
                defaults={
                    'phone': w['phone'], 'city': w['city'],
                    'experience': w['experience'], 'hourly_rate': w['hourly_rate'],
                    'bio': w['bio'], 'status': 'approved', 'is_available': True,
                }
            )
            for skill_name in w['skills']:
                if skill_name in cat_map:
                    wp.skills.add(cat_map[skill_name])

            for svc_data in w['services']:
                Service.objects.get_or_create(
                    worker=wp, title=svc_data['title'],
                    defaults={
                        'category': cat_map[svc_data['category']],
                        'price': svc_data['price'],
                        'duration': svc_data['duration'],
                        'description': svc_data['description'],
                        'is_active': True,
                    }
                )
            self.stdout.write(f'    ✅ Worker: {w["username"]} / worker123')

        # ── Customers ────────────────────────────────────
        self.stdout.write('  Creating customers...')
        for c in CUSTOMERS:
            if not User.objects.filter(username=c['username']).exists():
                user = User.objects.create_user(
                    username=c['username'], password='customer123',
                    first_name=c['first_name'], last_name=c['last_name'],
                    email=c['email']
                )
                UserProfile.objects.create(
                    user=user, phone=c['phone'], city=c['city']
                )
                self.stdout.write(f'    ✅ Customer: {c["username"]} / customer123')

        self.stdout.write(self.style.SUCCESS('\n🎉 Database seeded successfully!\n'))
        self.stdout.write('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━')
        self.stdout.write('  🔑 Login Credentials:')
        self.stdout.write('  Admin:      admin / admin123      → /admin/')
        self.stdout.write('  Worker 1:   ramesh_plumber / worker123')
        self.stdout.write('  Worker 2:   priya_electrician / worker123')
        self.stdout.write('  Worker 3:   suresh_cleaner / worker123')
        self.stdout.write('  Customer 1: customer1 / customer123')
        self.stdout.write('  Customer 2: customer2 / customer123')
        self.stdout.write('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n')
