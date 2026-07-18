from django.contrib import admin

from .models import (
    Client,
    ClientTransaction,
    DailyRouteReport,
    Product,
    ProductCategory,
    Route,
    RouteItemTransaction,
)


class RouteItemInline(admin.TabularInline):
    model = RouteItemTransaction
    extra = 0


class ClientTxInline(admin.TabularInline):
    model = ClientTransaction
    extra = 0


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'sort_order', 'is_active')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'unit', 'default_price', 'is_active')
    list_filter = ('category', 'is_active')


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'client_type', 'is_active')
    list_filter = ('client_type',)


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('code', 'route_name', 'distributor_name', 'is_active')


@admin.register(DailyRouteReport)
class DailyRouteReportAdmin(admin.ModelAdmin):
    list_display = (
        'date',
        'route',
        'total_sales',
        'total_returns',
        'cash_collected',
        'remaining_balance',
    )
    list_filter = ('date', 'route')
    inlines = [RouteItemInline, ClientTxInline]


@admin.register(RouteItemTransaction)
class RouteItemTransactionAdmin(admin.ModelAdmin):
    list_display = ('daily_report', 'product', 'net_qty', 'total_amount')


@admin.register(ClientTransaction)
class ClientTransactionAdmin(admin.ModelAdmin):
    list_display = ('daily_report', 'client', 'transaction_type', 'total_value')
    list_filter = ('transaction_type',)
