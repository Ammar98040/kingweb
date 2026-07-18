from django.urls import path

from . import panel_views, views

app_name = 'distribution_sales'

urlpatterns = [
    # التشغيل اليومي
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('reports/', views.DailyReportListView.as_view(), name='report_list'),
    path('reports/new/', views.DailyReportCreateView.as_view(), name='report_create'),
    path('reports/<int:pk>/', views.DailyReportDetailView.as_view(), name='report_detail'),
    path('reports/<int:pk>/edit/', views.DailyReportUpdateView.as_view(), name='report_edit'),
    path('api/lines/<int:line_id>/', views.LineMetaJsonView.as_view(), name='line_meta'),
    # لوحة الإدارة المخصصة
    path('panel/', panel_views.PanelHomeView.as_view(), name='panel_home'),
    path('panel/products/', panel_views.ProductListView.as_view(), name='panel_products'),
    path('panel/products/new/', panel_views.ProductCreateView.as_view(), name='panel_product_create'),
    path(
        'panel/products/<int:pk>/edit/',
        panel_views.ProductUpdateView.as_view(),
        name='panel_product_edit',
    ),
    path(
        'panel/products/<int:pk>/delete/',
        panel_views.ProductDeleteView.as_view(),
        name='panel_product_delete',
    ),
    path('panel/lines/', panel_views.LineListView.as_view(), name='panel_lines'),
    path('panel/lines/new/', panel_views.LineCreateView.as_view(), name='panel_line_create'),
    path(
        'panel/lines/<int:pk>/edit/',
        panel_views.LineUpdateView.as_view(),
        name='panel_line_edit',
    ),
    path(
        'panel/lines/<int:pk>/delete/',
        panel_views.LineDeleteView.as_view(),
        name='panel_line_delete',
    ),
    path('panel/clients/', panel_views.ClientListView.as_view(), name='panel_clients'),
    path('panel/clients/new/', panel_views.ClientCreateView.as_view(), name='panel_client_create'),
    path(
        'panel/clients/<int:pk>/edit/',
        panel_views.ClientUpdateView.as_view(),
        name='panel_client_edit',
    ),
    path(
        'panel/clients/<int:pk>/delete/',
        panel_views.ClientDeleteView.as_view(),
        name='panel_client_delete',
    ),
]
