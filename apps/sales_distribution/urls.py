from django.urls import path

from . import views

app_name = 'sales_distribution'

urlpatterns = [
    path('', views.AnalyticsHubView.as_view(), name='hub'),
    path('entry/', views.DailyReportCreateView.as_view(), name='entry_create'),
    path('entry/<int:pk>/edit/', views.DailyReportUpdateView.as_view(), name='entry_edit'),
    path('entries/', views.DailyReportListView.as_view(), name='entry_list'),
    # Four dashboards
    path('reports/routes/', views.RouteSummaryDashboard.as_view(), name='report_routes'),
    path('reports/clients-sales/', views.SalesByClientDashboard.as_view(), name='report_client_sales'),
    path(
        'reports/clients-returns/',
        views.ReturnsByClientDashboard.as_view(),
        name='report_client_returns',
    ),
    path('reports/categories/', views.CategoryDashboard.as_view(), name='report_categories'),
    # Master data
    path('master/categories/', views.CategoryListView.as_view(), name='categories'),
    path('master/categories/new/', views.CategoryCreateView.as_view(), name='category_create'),
    path(
        'master/categories/<int:pk>/edit/',
        views.CategoryUpdateView.as_view(),
        name='category_edit',
    ),
    path('master/products/', views.SDProductListView.as_view(), name='products'),
    path('master/products/new/', views.SDProductCreateView.as_view(), name='product_create'),
    path(
        'master/products/<int:pk>/edit/',
        views.SDProductUpdateView.as_view(),
        name='product_edit',
    ),
    path('master/clients/', views.SDClientListView.as_view(), name='clients'),
    path('master/clients/new/', views.SDClientCreateView.as_view(), name='client_create'),
    path(
        'master/clients/<int:pk>/edit/',
        views.SDClientUpdateView.as_view(),
        name='client_edit',
    ),
    path('master/routes/', views.SDRouteListView.as_view(), name='routes'),
    path('master/routes/new/', views.SDRouteCreateView.as_view(), name='route_create'),
    path('master/routes/<int:pk>/edit/', views.SDRouteUpdateView.as_view(), name='route_edit'),
]
