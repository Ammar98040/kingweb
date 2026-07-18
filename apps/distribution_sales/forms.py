"""
نماذج الإدخال — محسّنة لسرعة تعبئة التقرير اليومي.
"""

from django import forms
from django.forms import inlineformset_factory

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


class NumberInput(forms.NumberInput):
    """حقل رقمي مضغوط لإدخال سريع."""

    def __init__(self, attrs=None):
        default = {
            'class': 'form-control form-control-sm calc-input',
            'step': 'any',
            'inputmode': 'decimal',
        }
        if attrs:
            default.update(attrs)
        super().__init__(attrs=default)


class SelectInput(forms.Select):
    def __init__(self, attrs=None):
        default = {'class': 'form-select form-select-sm'}
        if attrs:
            default.update(attrs)
        super().__init__(attrs=default)


class DailyReportForm(forms.ModelForm):
    """رأس التقرير + كتلة النقدية."""

    class Meta:
        model = DailyReport
        fields = [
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
        ]
        widgets = {
            'line': SelectInput(),
            'date': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control form-control-sm'},
                format='%Y-%m-%d',
            ),
            'previous_balance': NumberInput(attrs={'data-cash': 'previous'}),
            'required_today': NumberInput(attrs={'data-cash': 'required'}),
            'received': NumberInput(attrs={'data-cash': 'received'}),
            'remaining_today': NumberInput(
                attrs={'data-cash': 'remaining-today', 'readonly': True}
            ),
            'total_remaining': NumberInput(
                attrs={'data-cash': 'total-remaining', 'readonly': True}
            ),
            'credit_sales_amount': NumberInput(),
            'free_amount': NumberInput(),
            'total_sales': NumberInput(
                attrs={'data-cash': 'total-sales', 'readonly': True}
            ),
            'total_returns': NumberInput(
                attrs={'data-cash': 'total-returns', 'readonly': True}
            ),
            'diff_today': NumberInput(),
            'diff_total': NumberInput(),
            'notes': forms.Textarea(
                attrs={'class': 'form-control form-control-sm', 'rows': 2}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date'].input_formats = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']
        for name in (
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
        ):
            self.fields[name].required = False


class WithdrawalItemForm(forms.ModelForm):
    class Meta:
        model = WithdrawalItem
        fields = [
            'product',
            'quantity',
            'returned_hot',
            'issued_to_credit',
            'net_sales',
        ]
        widgets = {
            'product': SelectInput(attrs={'class': 'form-select form-select-sm product-select'}),
            'quantity': NumberInput(attrs={'data-role': 'qty'}),
            'returned_hot': NumberInput(attrs={'data-role': 'returned'}),
            'issued_to_credit': NumberInput(attrs={'data-role': 'credit-qty'}),
            'net_sales': NumberInput(attrs={'data-role': 'net', 'readonly': True}),
        }


class SaleItemForm(forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = ['product', 'quantity', 'price', 'total_amount']
        widgets = {
            'product': SelectInput(attrs={'class': 'form-select form-select-sm product-select'}),
            'quantity': NumberInput(attrs={'data-role': 'qty'}),
            'price': NumberInput(attrs={'data-role': 'price'}),
            'total_amount': NumberInput(attrs={'data-role': 'total', 'readonly': True}),
        }


class ReturnItemForm(forms.ModelForm):
    class Meta:
        model = ReturnItem
        fields = ['product', 'quantity', 'price', 'total_amount']
        widgets = {
            'product': SelectInput(attrs={'class': 'form-select form-select-sm product-select'}),
            'quantity': NumberInput(attrs={'data-role': 'qty'}),
            'price': NumberInput(attrs={'data-role': 'price'}),
            'total_amount': NumberInput(attrs={'data-role': 'total', 'readonly': True}),
        }


class CreditIssueForm(forms.ModelForm):
    class Meta:
        model = CreditIssue
        fields = ['client', 'product', 'quantity']
        widgets = {
            'client': SelectInput(attrs={'class': 'form-select form-select-sm client-select'}),
            'product': SelectInput(attrs={'class': 'form-select form-select-sm product-select'}),
            'quantity': NumberInput(attrs={'data-role': 'qty'}),
        }


WithdrawalFormSet = inlineformset_factory(
    DailyReport,
    WithdrawalItem,
    form=WithdrawalItemForm,
    extra=5,
    can_delete=True,
)

SaleFormSet = inlineformset_factory(
    DailyReport,
    SaleItem,
    form=SaleItemForm,
    extra=5,
    can_delete=True,
)

ReturnFormSet = inlineformset_factory(
    DailyReport,
    ReturnItem,
    form=ReturnItemForm,
    extra=5,
    can_delete=True,
)

CreditFormSet = inlineformset_factory(
    DailyReport,
    CreditIssue,
    form=CreditIssueForm,
    extra=5,
    can_delete=True,
)


# ── نماذج لوحة الإدارة المخصصة ──────────────────────────────────────────────


class TextInput(forms.TextInput):
    def __init__(self, attrs=None):
        default = {'class': 'form-control'}
        if attrs:
            default.update(attrs)
        super().__init__(attrs=default)


class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name',
            'unit_type',
            'pack_size',
            'default_price',
            'sort_order',
            'is_active',
        ]
        widgets = {
            'name': TextInput(attrs={'placeholder': 'مثال: رغيف أبيض كبير'}),
            'unit_type': SelectInput(attrs={'class': 'form-select'}),
            'pack_size': NumberInput(attrs={'class': 'form-control', 'placeholder': '8 أو 6 أو 4'}),
            'default_price': NumberInput(attrs={'class': 'form-control'}),
            'sort_order': NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class DistributionLineAdminForm(forms.ModelForm):
    class Meta:
        model = DistributionLine
        fields = ['code', 'name', 'distributor_name', 'area', 'is_active']
        widgets = {
            'code': NumberInput(attrs={'class': 'form-control'}),
            'name': TextInput(attrs={'placeholder': 'مثال: خط المنصورة'}),
            'distributor_name': TextInput(attrs={'placeholder': 'اسم الموزع'}),
            'area': TextInput(attrs={'placeholder': 'المنطقة (اختياري)'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ClientAdminForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            'name',
            'line',
            'is_credit_client',
            'is_free',
            'is_active',
        ]
        widgets = {
            'name': TextInput(attrs={'placeholder': 'اسم العميل'}),
            'line': SelectInput(attrs={'class': 'form-select'}),
            'is_credit_client': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_free': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
