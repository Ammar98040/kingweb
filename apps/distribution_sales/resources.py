"""موارد django-import-export لاستيراد/تصدير البيانات من Excel/CSV."""

from import_export import fields, resources
from import_export.widgets import ForeignKeyWidget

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


class ProductResource(resources.ModelResource):
    class Meta:
        model = Product
        import_id_fields = ('name', 'unit_type', 'pack_size')
        fields = (
            'id',
            'name',
            'unit_type',
            'pack_size',
            'default_price',
            'is_active',
            'sort_order',
        )


class DistributionLineResource(resources.ModelResource):
    class Meta:
        model = DistributionLine
        import_id_fields = ('code',)
        fields = ('id', 'code', 'name', 'distributor_name', 'area', 'is_active')


class ClientResource(resources.ModelResource):
    line = fields.Field(
        column_name='line',
        attribute='line',
        widget=ForeignKeyWidget(DistributionLine, 'code'),
    )

    class Meta:
        model = Client
        fields = ('id', 'name', 'line', 'is_credit_client', 'is_free', 'is_active')


class DailyReportResource(resources.ModelResource):
    line = fields.Field(
        column_name='line',
        attribute='line',
        widget=ForeignKeyWidget(DistributionLine, 'code'),
    )

    class Meta:
        model = DailyReport
        import_id_fields = ('line', 'date')
        fields = (
            'id',
            'line',
            'date',
            'previous_balance',
            'required_today',
            'received',
            'remaining_today',
            'total_remaining',
            'credit_sales_amount',
            'free_amount',
            'total_sales',
            'total_returns',
            'diff_today',
            'diff_total',
            'notes',
        )


class WithdrawalItemResource(resources.ModelResource):
    class Meta:
        model = WithdrawalItem


class SaleItemResource(resources.ModelResource):
    class Meta:
        model = SaleItem


class ReturnItemResource(resources.ModelResource):
    class Meta:
        model = ReturnItem


class CreditIssueResource(resources.ModelResource):
    class Meta:
        model = CreditIssue
