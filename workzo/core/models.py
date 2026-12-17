from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


# ─────────────────────────────────────────────
# 1. USER PROFILE  (extends Django's built-in User)
# ─────────────────────────────────────────────
class UserProfile(models.Model):
    """
    Extra info for a regular customer.
    One-to-one means each Django User has exactly one UserProfile.
    """
    user    = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone   = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    city    = models.CharField(max_length=100, blank=True)
    avatar  = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


# ─────────────────────────────────────────────
# 2. SERVICE CATEGORY  (Plumbing, Electrical, Cleaning…)
# ─────────────────────────────────────────────
class ServiceCategory(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    icon        = models.CharField(max_length=50, default='🔧')   # emoji icon
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'Service Categories'

    def __str__(self):
        return self.name


# ─────────────────────────────────────────────
# 3. WORKER PROFILE
# ─────────────────────────────────────────────
class WorkerProfile(models.Model):
    STATUS_CHOICES = [
        ('pending',  'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user          = models.OneToOneField(User, on_delete=models.CASCADE, related_name='worker_profile')
    phone         = models.CharField(max_length=15)
    city          = models.CharField(max_length=100)
    address       = models.TextField(blank=True)
    skills        = models.ManyToManyField(ServiceCategory, blank=True)
    experience    = models.PositiveIntegerField(default=0, help_text='Years of experience')
    hourly_rate   = models.DecimalField(max_digits=8, decimal_places=2, default=200.00)
    bio           = models.TextField(blank=True)
    avatar        = models.ImageField(upload_to='workers/', blank=True, null=True)
    is_available  = models.BooleanField(default=True)
    status        = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    rating        = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.PositiveIntegerField(default=0)
    created_at    = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.status})"

    def update_rating(self):
        """Recalculate average rating from all reviews."""
        reviews = self.reviews.all()
        if reviews.exists():
            total = sum(r.rating for r in reviews)
            self.rating = round(total / reviews.count(), 2)
            self.total_reviews = reviews.count()
            self.save()


# ─────────────────────────────────────────────
# 4. SERVICE  (a specific offering by a worker)
# ─────────────────────────────────────────────
class Service(models.Model):
    worker      = models.ForeignKey(WorkerProfile, on_delete=models.CASCADE, related_name='services')
    category    = models.ForeignKey(ServiceCategory, on_delete=models.SET_NULL, null=True)
    title       = models.CharField(max_length=200)
    description = models.TextField()
    price       = models.DecimalField(max_digits=8, decimal_places=2)
    duration    = models.PositiveIntegerField(help_text='Estimated duration in minutes', default=60)
    image       = models.ImageField(upload_to='services/', blank=True, null=True)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} by {self.worker}"


# ─────────────────────────────────────────────
# 5. BOOKING
# ─────────────────────────────────────────────
class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending',    'Pending'),
        ('accepted',   'Accepted'),
        ('rejected',   'Rejected'),
        ('completed',  'Completed'),
        ('cancelled',  'Cancelled'),
    ]

    PAYMENT_CHOICES = [
        ('pending', 'Payment Pending'),
        ('paid',    'Paid (Simulated)'),
    ]

    customer        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    service         = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='bookings')
    worker          = models.ForeignKey(WorkerProfile, on_delete=models.CASCADE, related_name='bookings')
    booking_date    = models.DateField()
    booking_time    = models.TimeField()
    address         = models.TextField()
    notes           = models.TextField(blank=True)
    status          = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    payment_status  = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='pending')
    total_amount    = models.DecimalField(max_digits=10, decimal_places=2)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Booking #{self.pk} – {self.customer.username} → {self.service.title}"


# ─────────────────────────────────────────────
# 6. REVIEW
# ─────────────────────────────────────────────
class Review(models.Model):
    booking  = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    worker   = models.ForeignKey(WorkerProfile, on_delete=models.CASCADE, related_name='reviews')
    rating   = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment    = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rating}⭐ by {self.customer.username} for {self.worker}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.worker.update_rating()   # auto-update worker rating on every review save
