"""لوحة إدارة Django مع استيراد/تصدير Excel و CSV."""

from django.contrib import admin
from import_export.admin import ImportExportModelAdmin

from .models import (
    Client,
    CreditIssue,
    DailyReport,
    DistributionLine,
    Product,
    ReturnItem,
    SaleItem,
    WithdrawalItem,
)
from .resources import (
    ClientResource,
    CreditIssueResource,
    DailyReportResource,
    DistributionLineResource,
    ProductResource,
    ReturnItemResource,
    SaleItemResource,
    WithdrawalItemResource,
)


class WithdrawalItemInline(admin.TabularInline):
    model = WithdrawalItem
    extra = 0


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0


class ReturnItemInline(admin.TabularInline):
    model = ReturnItem
    extra = 0


class CreditIssueInline(admin.TabularInline):
    model = CreditIssue
    extra = 0


@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_classes = [ProductResource]
    list_display = ('name', 'unit_type', 'pack_size', 'default_price', 'is_active', 'sort_order')
    list_filter = ('unit_type', 'is_active')
    search_fields = ('name',)
    list_editable = ('default_price', 'is_active', 'sort_order')


@admin.register(DistributionLine)
class DistributionLineAdmin(ImportExportModelAdmin):
    resource_classes = [DistributionLineResource]
    list_display = ('code', 'name', 'distributor_name', 'area', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'distributor_name')


@admin.register(Client)
class ClientAdmin(ImportExportModelAdmin):
    resource_classes = [ClientResource]
    list_display = ('name', 'line', 'is_credit_client', 'is_free', 'is_active')
    list_filter = ('line', 'is_credit_client', 'is_free', 'is_active')
    search_fields = ('name',)


@admin.register(DailyReport)
class DailyReportAdmin(ImportExportModelAdmin):
    resource_classes = [DailyReportResource]
    list_display = (
        'date',
        'line',
        'total_sales',
        'total_returns',
        'received',
        'total_remaining',
        'diff_today',
    )
    list_filter = ('date', 'line')
    search_fields = ('line__name', 'line__distributor_name', 'notes')
    date_hierarchy = 'date'
    inlines = [WithdrawalItemInline, SaleItemInline, ReturnItemInline, CreditIssueInline]


@admin.register(WithdrawalItem)
class WithdrawalItemAdmin(ImportExportModelAdmin):
    resource_classes = [WithdrawalItemResource]
    list_display = ('report', 'product', 'quantity', 'returned_hot', 'issued_to_credit', 'net_sales')
    list_filter = ('report__line', 'report__date')


@admin.register(SaleItem)
class SaleItemAdmin(ImportExportModelAdmin):
    resource_classes = [SaleItemResource]
    list_display = ('report', 'product', 'quantity', 'price', 'total_amount')


@admin.register(ReturnItem)
class ReturnItemAdmin(ImportExportModelAdmin):
    resource_classes = [ReturnItemResource]
    list_display = ('report', 'product', 'quantity', 'price', 'total_amount')


@admin.register(CreditIssue)
class CreditIssueAdmin(ImportExportModelAdmin):
    resource_classes = [CreditIssueResource]
    list_display = ('report', 'client', 'product', 'quantity')
    list_filter = ('report__line', 'client')
