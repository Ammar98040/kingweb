"""
نماذج قسم التوزيع والمبيعات — مطابقة لتقارير PDF اليومية.
كل الأقسام (مسحوبات، مبيعات، مردود، عملاء آجل، نقدية)
مرتبطة بتقرير يومي واحد DailyReport.
"""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _


class UnitType(models.TextChoices):
    BAG = 'كيس', 'كيس'
    PIECE = 'حبة', 'حبة'
    PLATE = 'صحن', 'صحن'
    TRAY = 'طبق', 'طبق'
    KILO = 'كيلو', 'كيلو'
    CARTON = 'كرتون', 'كرتون'
    GRAM = 'جرام', 'جرام'
    ORDER = 'طلبية', 'طلبية'


class Product(models.Model):
    """الصنف — قائمة المنتجات المشتركة بين خطوط التوزيع."""

    name = models.CharField('اسم الصنف', max_length=150)
    unit_type = models.CharField(
        'الوحدة',
        max_length=20,
        choices=UnitType.choices,
        default=UnitType.PIECE,
    )
    pack_size = models.PositiveSmallIntegerField(
        'حجم العبوة (*8 / *6 / *4)',
        null=True,
        blank=True,
        help_text='مثل 8 لرغيف*8، اتركه فارغاً إن لم ينطبق',
    )
    default_price = models.DecimalField(
        'السعر الافتراضي',
        max_digits=12,
        decimal_places=2,
        default=Decimal('0'),
    )
    is_active = models.BooleanField('نشط', default=True)
    sort_order = models.PositiveIntegerField('ترتيب العرض', default=0)

    class Meta:
        verbose_name = 'صنف'
        verbose_name_plural = 'الأصناف'
        ordering = ['sort_order', 'name']

    def __str__(self):
        if self.pack_size:
            return f'{self.name}*{self.pack_size} ({self.unit_type})'
        return f'{self.name} ({self.unit_type})'


class DistributionLine(models.Model):
    """خط التوزيع — مثل خط المنصورة، خط بير أحمد."""

    code = models.PositiveSmallIntegerField('رمز الخط', unique=True)
    name = models.CharField('اسم الخط', max_length=100)
    distributor_name = models.CharField('اسم الموزع', max_length=100)
    area = models.CharField('المنطقة', max_length=100, blank=True)
    is_active = models.BooleanField('نشط', default=True)

    class Meta:
        verbose_name = 'خط توزيع'
        verbose_name_plural = 'خطوط التوزيع'
        ordering = ['code']

    def __str__(self):
        return f'{self.name} — {self.distributor_name}'


class Client(models.Model):
    """العميل — غالباً عملاء آجل مرتبطون بخط توزيع."""

    name = models.CharField('اسم العميل', max_length=150)
    line = models.ForeignKey(
        DistributionLine,
        on_delete=models.CASCADE,
        related_name='clients',
        verbose_name='خط التوزيع',
        null=True,
        blank=True,
    )
    is_credit_client = models.BooleanField('عميل آجل', default=True)
    is_free = models.BooleanField('مجان', default=False)
    is_active = models.BooleanField('نشط', default=True)

    class Meta:
        verbose_name = 'عميل'
        verbose_name_plural = 'العملاء'
        ordering = ['name']

    def __str__(self):
        label = self.name
        if self.is_free:
            label = f'{label} (مجان)'
        return label


class DailyReport(models.Model):
    """
    التقرير اليومي لخط توزيع.
    يربط صفحات المسحوبات والمبيعات والمردود والعملاء الآجل والنقدية.
    """

    line = models.ForeignKey(
        DistributionLine,
        on_delete=models.PROTECT,
        related_name='reports',
        verbose_name='خط التوزيع',
    )
    date = models.DateField('التاريخ')

    # كتلة النقدية
    previous_balance = models.DecimalField(
        'السابق', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    required_today = models.DecimalField(
        'المطلوب اليوم', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    received = models.DecimalField(
        'الواصل', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    remaining_today = models.DecimalField(
        'الباقي اليوم', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    total_remaining = models.DecimalField(
        'الباقي الكلي', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    credit_sales_amount = models.DecimalField(
        'مبيعات آجل', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    free_amount = models.DecimalField(
        'مجان', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    total_sales = models.DecimalField(
        'اجمالي المبيعات', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    total_returns = models.DecimalField(
        'اجمالي المردود', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    diff_today = models.DecimalField(
        'فارق اليوم', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    diff_total = models.DecimalField(
        'الفارق الكلي', max_digits=14, decimal_places=2, default=Decimal('0')
    )
    notes = models.TextField('ملاحظات', blank=True)

    created_at = models.DateTimeField('تاريخ الإنشاء', auto_now_add=True)
    updated_at = models.DateTimeField('آخر تحديث', auto_now=True)

    class Meta:
        verbose_name = 'تقرير يومي'
        verbose_name_plural = 'التقارير اليومية'
        ordering = ['-date', 'line__code']
        constraints = [
            models.UniqueConstraint(
                fields=['line', 'date'],
                name='unique_report_per_line_date',
            )
        ]

    def __str__(self):
        return f'{self.line.name} — {self.date}'

    def recalculate_cash_fields(self, save=True):
        """حساب الباقي اليوم والكلي من الحقول المدخلة."""
        self.remaining_today = self.required_today - self.received
        self.total_remaining = self.previous_balance + self.remaining_today
        if save:
            self.save(
                update_fields=[
                    'remaining_today',
                    'total_remaining',
                    'updated_at',
                ]
            )

    def recalculate_totals_from_items(self, save=True):
        """تجميع اجمالي المبيعات والمردود من الأسطر المرتبطة."""
        sales = self.sale_items.aggregate(t=Sum('total_amount'))['t'] or Decimal('0')
        returns = self.return_items.aggregate(t=Sum('total_amount'))['t'] or Decimal('0')
        self.total_sales = sales
        self.total_returns = returns
        self.recalculate_cash_fields(save=False)
        if save:
            self.save(
                update_fields=[
                    'total_sales',
                    'total_returns',
                    'remaining_today',
                    'total_remaining',
                    'updated_at',
                ]
            )


class WithdrawalItem(models.Model):
    """عنصر المسحوبات — صفحة 1 من التقرير."""

    report = models.ForeignKey(
        DailyReport,
        on_delete=models.CASCADE,
        related_name='withdrawal_items',
        verbose_name='التقرير',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='withdrawal_items',
        verbose_name='الصنف',
    )
    quantity = models.DecimalField(
        'الكمية المسحوبة', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    returned_hot = models.DecimalField(
        'راجع حامي', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    issued_to_credit = models.DecimalField(
        'المنصرفة للعملاء الآجل',
        max_digits=12,
        decimal_places=2,
        default=Decimal('0'),
    )
    net_sales = models.DecimalField(
        'الصافي للبيع', max_digits=12, decimal_places=2, default=Decimal('0')
    )

    class Meta:
        verbose_name = 'كمية مسحوبة'
        verbose_name_plural = 'الكميات المسحوبة'
        ordering = ['id']

    def __str__(self):
        return f'{self.product} — {self.quantity}'

    def calculate_net(self):
        self.net_sales = self.quantity - self.returned_hot - self.issued_to_credit
        return self.net_sales

    def save(self, *args, **kwargs):
        self.calculate_net()
        super().save(*args, **kwargs)


class SaleItem(models.Model):
    """سطر مبيعات — صفحة 2 (الجانب الأيمن)."""

    report = models.ForeignKey(
        DailyReport,
        on_delete=models.CASCADE,
        related_name='sale_items',
        verbose_name='التقرير',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='sale_items',
        verbose_name='الصنف',
    )
    quantity = models.DecimalField(
        'الكمية', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    price = models.DecimalField(
        'السعر', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    total_amount = models.DecimalField(
        'الإجمالي', max_digits=14, decimal_places=2, default=Decimal('0')
    )

    class Meta:
        verbose_name = 'سطر مبيعات'
        verbose_name_plural = 'أسطر المبيعات'
        ordering = ['id']

    def __str__(self):
        return f'مبيعات: {self.product} × {self.quantity}'

    def calculate_total(self):
        self.total_amount = self.quantity * self.price
        return self.total_amount

    def save(self, *args, **kwargs):
        self.calculate_total()
        super().save(*args, **kwargs)


class ReturnItem(models.Model):
    """سطر مردود مبيعات — صفحة 2 (الجانب الأيسر)."""

    report = models.ForeignKey(
        DailyReport,
        on_delete=models.CASCADE,
        related_name='return_items',
        verbose_name='التقرير',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='return_items',
        verbose_name='الصنف',
    )
    quantity = models.DecimalField(
        'الكمية', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    price = models.DecimalField(
        'السعر', max_digits=12, decimal_places=2, default=Decimal('0')
    )
    total_amount = models.DecimalField(
        'الإجمالي', max_digits=14, decimal_places=2, default=Decimal('0')
    )

    class Meta:
        verbose_name = 'سطر مردود'
        verbose_name_plural = 'أسطر المردود'
        ordering = ['id']

    def __str__(self):
        return f'مردود: {self.product} × {self.quantity}'

    def calculate_total(self):
        self.total_amount = self.quantity * self.price
        return self.total_amount

    def save(self, *args, **kwargs):
        self.calculate_total()
        super().save(*args, **kwargs)


class CreditIssue(models.Model):
    """صرف آجل — خلية في مصفوفة العملاء الآجل (صفحة 3)."""

    report = models.ForeignKey(
        DailyReport,
        on_delete=models.CASCADE,
        related_name='credit_issues',
        verbose_name='التقرير',
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name='credit_issues',
        verbose_name='العميل',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='credit_issues',
        verbose_name='الصنف',
    )
    quantity = models.DecimalField(
        'الكمية', max_digits=12, decimal_places=2, default=Decimal('0')
    )

    class Meta:
        verbose_name = 'صرف آجل'
        verbose_name_plural = 'صروف الآجل'
        ordering = ['client__name', 'product__name']
        constraints = [
            models.UniqueConstraint(
                fields=['report', 'client', 'product'],
                name='unique_credit_issue_cell',
            )
        ]

    def __str__(self):
        return f'{self.client} ← {self.product}: {self.quantity}'

    def clean(self):
        if self.client_id and self.report_id:
            if self.client.line_id and self.client.line_id != self.report.line_id:
                raise ValidationError(
                    {'client': _('العميل لا ينتمي لنفس خط التوزيع في التقرير.')}
                )
