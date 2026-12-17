from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Customize admin site branding
admin.site.site_header  = '⚡ Workzo Admin'
admin.site.site_title   = 'Workzo Admin'
admin.site.index_title  = 'Dashboard'
