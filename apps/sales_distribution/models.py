"""
Sales & Distribution analytical module.
Daily route entry feeds four interconnected dashboards via ORM aggregates.
"""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _


class ClientType(models.TextChoices):
    CASH = 'cash', 'نقدي'
    CREDIT = 'credit', 'آجل'


class TransactionType(models.TextChoices):
    SALE = 'sale', 'مبيعات'
    RETURN = 'return', 'مردود'


class ProductCategory(models.Model):
    """المجموعة — e.g. الرغيف، الروتي، المخبوزات."""

    code = models.CharField('رقم المجموعة', max_length=20, blank=True)
    name = models.CharField('اسم المجموعة', max_length=120)
    is_active = models.BooleanField('نشط', default=True)
    sort_order = models.PositiveIntegerField('الترتيب', default=0)

    class Meta:
        verbose_name = 'مجموعة أصناف'
        verbose_name_plural = 'مجموعات الأصناف'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name


class Product(models.Model):
    """الصنف."""

    name = models.CharField('اسم الصنف', max_length=150)
    category = models.ForeignKey(
        ProductCategory,
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name='المجموعة',
    )
    unit = models.CharField('الوحدة', max_length=40, default='حبة')
    default_price = models.DecimalField(
        'السعر الافتراضي', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    is_active = models.BooleanField('نشط', default=True)

    class Meta:
        verbose_name = 'صنف'
        verbose_name_plural = 'الأصناف'
        ordering = ['category__sort_order', 'name']

    def __str__(self):
        return f'{self.name} ({self.category.name})'


class Client(models.Model):
    """العميل — نقدي أو آجل (يشمل حسابات مبيعات الخطوط)."""

    code = models.CharField('رقم العميل', max_length=20, blank=True)
    name = models.CharField('اسم العميل', max_length=200)
    client_type = models.CharField(
        'نوع العميل',
        max_length=10,
        choices=ClientType.choices,
        default=ClientType.CASH,
    )
    is_active = models.BooleanField('نشط', default=True)

    class Meta:
        verbose_name = 'عميل'
        verbose_name_plural = 'العملاء'
        ordering = ['name']

    def __str__(self):
        return self.name


class Route(models.Model):
    """خط التوزيع."""

    code = models.PositiveSmallIntegerField('رمز الخط', unique=True)
    route_name = models.CharField('اسم الخط', max_length=120)
    distributor_name = models.CharField('الموزع', max_length=120, blank=True)
    is_active = models.BooleanField('نشط', default=True)

    class Meta:
        verbose_name = 'خط توزيع'
        verbose_name_plural = 'خطوط التوزيع'
        ordering = ['code']

    def __str__(self):
        return self.route_name


class DailyRouteReport(models.Model):
    """التقرير اليومي للخط — يغذي اللوحات الأربع."""

    route = models.ForeignKey(
        Route,
        on_delete=models.PROTECT,
        related_name='daily_reports',
        verbose_name='خط التوزيع',
    )
    date = models.DateField('التاريخ')
    total_sales = models.DecimalField(
        'اجمالي المبيعات', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    total_returns = models.DecimalField(
        'اجمالي المردود', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    cash_collected = models.DecimalField(
        'التحصيل', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    remaining_balance = models.DecimalField(
        'الباقي', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    notes = models.TextField('ملاحظة', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'تقرير يومي للخط'
        verbose_name_plural = 'التقارير اليومية للخطوط'
        ordering = ['-date', 'route__code']
        constraints = [
            models.UniqueConstraint(
                fields=['route', 'date'],
                name='unique_daily_route_report',
            )
        ]

    def __str__(self):
        return f'{self.route.route_name} — {self.date}'

    def recalculate_totals(self, save=True):
        """Derive header totals from related item and client transactions."""
        from django.db.models import DecimalField, ExpressionWrapper, F

        item_sales = self.item_transactions.aggregate(
            t=Sum('total_amount')
        )['t'] or Decimal('0')

        item_return_expr = ExpressionWrapper(
            F('returned_qty') * F('unit_price'),
            output_field=DecimalField(max_digits=14, decimal_places=2),
        )
        item_returns = self.item_transactions.aggregate(
            t=Sum(item_return_expr)
        )['t'] or Decimal('0')

        client_sales = self.client_transactions.filter(
            transaction_type=TransactionType.SALE
        ).aggregate(t=Sum('total_value'))['t'] or Decimal('0')

        client_returns = self.client_transactions.filter(
            transaction_type=TransactionType.RETURN
        ).aggregate(t=Sum('total_value'))['t'] or Decimal('0')

        # Header sales: prefer client sales aggregate when present, else items.
        self.total_sales = client_sales if client_sales else item_sales
        self.total_returns = client_returns if client_returns else item_returns
        self.remaining_balance = (
            self.total_sales - self.total_returns - self.cash_collected
        )
        if save:
            self.save(
                update_fields=[
                    'total_sales',
                    'total_returns',
                    'remaining_balance',
                    'updated_at',
                ]
            )


class RouteItemTransaction(models.Model):
    """تفاصيل حركة الصنف للخط."""

    daily_report = models.ForeignKey(
        DailyRouteReport,
        on_delete=models.CASCADE,
        related_name='item_transactions',
        verbose_name='التقرير اليومي',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='route_item_transactions',
        verbose_name='الصنف',
    )
    previous_balance = models.DecimalField(
        'السابق', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    requested_qty = models.DecimalField(
        'المطلوب', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    received_qty = models.DecimalField(
        'الواصل', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    returned_qty = models.DecimalField(
        'الراجع', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    net_qty = models.DecimalField(
        'الصافي', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    unit_price = models.DecimalField(
        'السعر', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    total_amount = models.DecimalField(
        'الإجمالي', max_digits=14, decimal_places=2, default=Decimal('0')
    )

    class Meta:
        verbose_name = 'حركة صنف للخط'
        verbose_name_plural = 'حركات الأصناف للخطوط'
        ordering = ['id']

    def __str__(self):
        return f'{self.product} @ {self.daily_report}'

    def calculate(self):
        self.net_qty = (
            self.previous_balance
            + self.requested_qty
            + self.received_qty
            - self.returned_qty
        )
        self.total_amount = self.net_qty * self.unit_price
        return self.net_qty, self.total_amount

    def save(self, *args, **kwargs):
        self.calculate()
        super().save(*args, **kwargs)


class ClientTransaction(models.Model):
    """حركات العملاء — مبيعات أو مردود."""

    daily_report = models.ForeignKey(
        DailyRouteReport,
        on_delete=models.CASCADE,
        related_name='client_transactions',
        verbose_name='التقرير اليومي',
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name='العميل',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='client_transactions',
        verbose_name='الصنف',
        null=True,
        blank=True,
    )
    qty_sold = models.DecimalField(
        'كمية المبيعات', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    qty_returned = models.DecimalField(
        'كمية المردود', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    total_value = models.DecimalField(
        'القيمة', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    transaction_type = models.CharField(
        'نوع الحركة',
        max_length=10,
        choices=TransactionType.choices,
        default=TransactionType.SALE,
    )

    class Meta:
        verbose_name = 'حركة عميل'
        verbose_name_plural = 'حركات العملاء'
        ordering = ['id']

    def __str__(self):
        return f'{self.client} — {self.get_transaction_type_display()}'

    def clean(self):
        if self.transaction_type == TransactionType.SALE and self.qty_returned and not self.qty_sold:
            raise ValidationError({'qty_sold': _('حركة مبيعات تحتاج كمية مبيعات.')})
        if self.transaction_type == TransactionType.RETURN and self.qty_sold and not self.qty_returned:
            raise ValidationError({'qty_returned': _('حركة مردود تحتاج كمية مردود.')})
