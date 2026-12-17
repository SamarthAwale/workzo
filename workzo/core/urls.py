from django.urls import path
from . import views

urlpatterns = [
    # ── Public ──────────────────────────────────────
    path('',                         views.home,               name='home'),
    path('services/',                views.services_list,      name='services_list'),
    path('services/<int:pk>/',       views.service_detail,     name='service_detail'),
    path('worker/<int:pk>/',         views.worker_profile_view, name='worker_public'),

    # ── Auth ────────────────────────────────────────
    path('register/',                views.register_user,      name='register_user'),
    path('register/worker/',         views.register_worker,    name='register_worker'),
    path('login/',                   views.login_view,         name='login'),
    path('logout/',                  views.logout_view,        name='logout'),

    # ── User Dashboard ──────────────────────────────
    path('dashboard/',               views.user_dashboard,     name='user_dashboard'),
    path('profile/',                 views.user_profile,       name='user_profile'),

    # ── Booking ─────────────────────────────────────
    path('book/<int:service_pk>/',   views.book_service,       name='book_service'),
    path('booking/<int:pk>/cancel/', views.cancel_booking,     name='cancel_booking'),
    path('booking/<int:pk>/pay/',    views.simulate_payment,   name='simulate_payment'),
    path('booking/<int:booking_pk>/review/', views.leave_review, name='leave_review'),

    # ── Worker Dashboard ─────────────────────────────
    path('worker/dashboard/',        views.worker_dashboard,   name='worker_dashboard'),
    path('worker/profile/edit/',     views.worker_profile_edit, name='worker_profile_edit'),
    path('worker/service/add/',      views.add_service,        name='add_service'),
    path('worker/service/<int:pk>/edit/',   views.edit_service,   name='edit_service'),
    path('worker/service/<int:pk>/delete/', views.delete_service, name='delete_service'),
    path('worker/booking/<int:pk>/<str:action>/', views.respond_booking, name='respond_booking'),
]
