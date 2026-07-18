"""
URL configuration for config project.
"""

from django.contrib import admin
from django.urls import include, path

from django.conf import settings

admin.site.site_header = getattr(settings, 'ADMIN_SITE_HEADER', 'الإدارة')
admin.site.site_title = getattr(settings, 'ADMIN_SITE_TITLE', 'الإدارة')
admin.site.index_title = getattr(settings, 'ADMIN_INDEX_TITLE', 'لوحة التحكم')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.distribution_sales.urls')),
    path('sales/', include('apps.sales_distribution.urls')),
]
