from django.contrib import admin
from .models import UserProfile, WorkerProfile, ServiceCategory, Service, Booking, Review


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display  = ('name', 'icon', 'description')
    search_fields = ('name',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display  = ('user', 'phone', 'city')
    search_fields = ('user__username', 'city')


@admin.register(WorkerProfile)
class WorkerProfileAdmin(admin.ModelAdmin):
    list_display   = ('user', 'city', 'status', 'rating', 'is_available', 'hourly_rate')
    list_filter    = ('status', 'is_available', 'city')
    search_fields  = ('user__username', 'user__email', 'city')
    list_editable  = ('status', 'is_available')  # admin can approve workers inline
    filter_horizontal = ('skills',)

    actions = ['approve_workers', 'reject_workers']

    @admin.action(description='✅ Approve selected workers')
    def approve_workers(self, request, queryset):
        queryset.update(status='approved')

    @admin.action(description='❌ Reject selected workers')
    def reject_workers(self, request, queryset):
        queryset.update(status='rejected')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display  = ('title', 'worker', 'category', 'price', 'duration', 'is_active')
    list_filter   = ('category', 'is_active')
    search_fields = ('title', 'worker__user__username')
    list_editable = ('is_active',)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display  = ('id', 'customer', 'service', 'worker', 'booking_date', 'status', 'payment_status', 'total_amount')
    list_filter   = ('status', 'payment_status', 'booking_date')
    search_fields = ('customer__username', 'service__title')
    list_editable = ('status', 'payment_status')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ('customer', 'worker', 'rating', 'created_at')
    list_filter   = ('rating',)
    search_fields = ('customer__username', 'worker__user__username')
