from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse

from .models import (
    UserProfile, WorkerProfile, ServiceCategory,
    Service, Booking, Review
)
from .forms import (
    UserRegisterForm, WorkerRegisterForm,
    UserProfileForm, WorkerProfileForm,
    ServiceForm, BookingForm, ReviewForm
)


# ════════════════════════════════════════════
#  HELPERS
# ════════════════════════════════════════════
def is_worker(user):
    return hasattr(user, 'worker_profile')


# ════════════════════════════════════════════
#  PUBLIC PAGES
# ════════════════════════════════════════════

def home(request):
    """Landing page – show featured services & categories."""
    categories = ServiceCategory.objects.all()
    services   = Service.objects.filter(
        is_active=True,
        worker__status='approved',
        worker__is_available=True
    ).select_related('worker', 'category').order_by('-created_at')[:8]

    top_workers = WorkerProfile.objects.filter(
        status='approved', is_available=True
    ).order_by('-rating')[:4]

    return render(request, 'home.html', {
        'categories':  categories,
        'services':    services,
        'top_workers': top_workers,
    })


def services_list(request):
    """Browse / search / filter all services."""
    query    = request.GET.get('q', '')
    category = request.GET.get('category', '')
    city     = request.GET.get('city', '')

    services = Service.objects.filter(
        is_active=True,
        worker__status='approved'
    ).select_related('worker', 'category')

    if query:
        services = services.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )
    if category:
        services = services.filter(category__id=category)
    if city:
        services = services.filter(worker__city__icontains=city)

    categories = ServiceCategory.objects.all()
    return render(request, 'services_list.html', {
        'services':   services,
        'categories': categories,
        'query':      query,
        'sel_cat':    category,
        'sel_city':   city,
    })


def service_detail(request, pk):
    """Single service page with worker info and reviews."""
    service = get_object_or_404(Service, pk=pk, is_active=True)
    reviews = Review.objects.filter(worker=service.worker).order_by('-created_at')[:5]
    return render(request, 'service_detail.html', {
        'service': service,
        'reviews': reviews,
    })


def worker_profile_view(request, pk):
    """Public worker profile page."""
    worker  = get_object_or_404(WorkerProfile, pk=pk, status='approved')
    services = worker.services.filter(is_active=True)
    reviews  = worker.reviews.order_by('-created_at')
    return render(request, 'worker_public.html', {
        'worker':   worker,
        'services': services,
        'reviews':  reviews,
    })


# ════════════════════════════════════════════
#  AUTHENTICATION
# ════════════════════════════════════════════

def register_user(request):
    """Customer registration."""
    if request.user.is_authenticated:
        return redirect('home')
    form = UserRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Welcome, {user.first_name}! Your account is ready.')
        return redirect('home')
    return render(request, 'register_user.html', {'form': form})


def register_worker(request):
    """Worker registration (needs admin approval)."""
    if request.user.is_authenticated:
        return redirect('home')
    form = WorkerRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        messages.info(request, 'Registration submitted! Wait for admin approval before logging in.')
        return redirect('login')
    return render(request, 'register_worker.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            # Block unapproved workers from logging in
            if is_worker(user) and user.worker_profile.status != 'approved':
                messages.error(request, 'Your worker account is pending admin approval.')
                return redirect('login')
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            nxt = request.GET.get('next', '')
            return redirect(nxt if nxt else 'home')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


# ════════════════════════════════════════════
#  USER DASHBOARD
# ════════════════════════════════════════════

@login_required
def user_dashboard(request):
    bookings = Booking.objects.filter(customer=request.user).select_related('service', 'worker')
    return render(request, 'user_dashboard.html', {'bookings': bookings})


@login_required
def user_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    form = UserProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        # also update first/last name
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name  = request.POST.get('last_name', request.user.last_name)
        request.user.email      = request.POST.get('email', request.user.email)
        request.user.save()
        messages.success(request, 'Profile updated!')
        return redirect('user_profile')
    return render(request, 'user_profile.html', {'form': form})


# ════════════════════════════════════════════
#  BOOKING
# ════════════════════════════════════════════

@login_required
def book_service(request, service_pk):
    """Customer books a service."""
    if is_worker(request.user):
        messages.error(request, 'Workers cannot book services.')
        return redirect('home')

    service = get_object_or_404(Service, pk=service_pk, is_active=True)
    form    = BookingForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        booking = form.save(commit=False)
        booking.customer     = request.user
        booking.service      = service
        booking.worker       = service.worker
        booking.total_amount = service.price
        booking.status       = 'pending'
        booking.save()
        messages.success(request, 'Booking placed! The worker will confirm soon.')
        return redirect('user_dashboard')

    return render(request, 'book_service.html', {'form': form, 'service': service})


@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, customer=request.user)
    if booking.status in ('pending', 'accepted'):
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Booking cancelled.')
    else:
        messages.error(request, 'This booking cannot be cancelled.')
    return redirect('user_dashboard')


@login_required
def simulate_payment(request, pk):
    """Simulated payment – just marks booking as paid."""
    booking = get_object_or_404(Booking, pk=pk, customer=request.user)
    if booking.status == 'accepted' and booking.payment_status == 'pending':
        booking.payment_status = 'paid'
        booking.save()
        messages.success(request, '💳 Payment successful (simulated)! Booking confirmed.')
    return redirect('user_dashboard')


@login_required
def leave_review(request, booking_pk):
    """Customer leaves a review after booking is completed."""
    booking = get_object_or_404(Booking, pk=booking_pk, customer=request.user, status='completed')

    if hasattr(booking, 'review'):
        messages.info(request, 'You already reviewed this booking.')
        return redirect('user_dashboard')

    form = ReviewForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.booking  = booking
        review.customer = request.user
        review.worker   = booking.worker
        review.save()
        messages.success(request, '⭐ Thank you for your review!')
        return redirect('user_dashboard')

    return render(request, 'leave_review.html', {'form': form, 'booking': booking})


# ════════════════════════════════════════════
#  WORKER DASHBOARD
# ════════════════════════════════════════════

@login_required
def worker_dashboard(request):
    if not is_worker(request.user):
        messages.error(request, 'Worker account required.')
        return redirect('home')
    worker   = request.user.worker_profile
    bookings = Booking.objects.filter(worker=worker).select_related('customer', 'service')
    services = worker.services.all()
    return render(request, 'worker_dashboard.html', {
        'worker':   worker,
        'bookings': bookings,
        'services': services,
    })


@login_required
def worker_profile_edit(request):
    if not is_worker(request.user):
        return redirect('home')
    worker = request.user.worker_profile
    form = WorkerProfileForm(request.POST or None, request.FILES or None, instance=worker)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated!')
        return redirect('worker_dashboard')
    return render(request, 'worker_profile_edit.html', {'form': form, 'worker': worker})


@login_required
def add_service(request):
    if not is_worker(request.user):
        return redirect('home')
    form = ServiceForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        service = form.save(commit=False)
        service.worker = request.user.worker_profile
        service.save()
        messages.success(request, 'Service added!')
        return redirect('worker_dashboard')
    return render(request, 'add_service.html', {'form': form})


@login_required
def edit_service(request, pk):
    if not is_worker(request.user):
        return redirect('home')
    service = get_object_or_404(Service, pk=pk, worker=request.user.worker_profile)
    form = ServiceForm(request.POST or None, request.FILES or None, instance=service)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Service updated!')
        return redirect('worker_dashboard')
    return render(request, 'add_service.html', {'form': form, 'edit': True})


@login_required
def delete_service(request, pk):
    if not is_worker(request.user):
        return redirect('home')
    service = get_object_or_404(Service, pk=pk, worker=request.user.worker_profile)
    service.delete()
    messages.success(request, 'Service deleted.')
    return redirect('worker_dashboard')


@login_required
def respond_booking(request, pk, action):
    """Worker accepts or rejects a booking."""
    if not is_worker(request.user):
        return redirect('home')
    booking = get_object_or_404(Booking, pk=pk, worker=request.user.worker_profile)
    if action == 'accept' and booking.status == 'pending':
        booking.status = 'accepted'
        messages.success(request, 'Booking accepted!')
    elif action == 'reject' and booking.status == 'pending':
        booking.status = 'rejected'
        messages.info(request, 'Booking rejected.')
    elif action == 'complete' and booking.status == 'accepted':
        booking.status = 'completed'
        messages.success(request, 'Booking marked as completed!')
    booking.save()
    return redirect('worker_dashboard')
