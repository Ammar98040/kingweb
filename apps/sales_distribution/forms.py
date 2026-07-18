"""Forms and formsets for daily route data entry."""

from django import forms
from django.forms import inlineformset_factory

from .models import (
    Client,
    ClientTransaction,
    DailyRouteReport,
    Product,
    ProductCategory,
    Route,
    RouteItemTransaction,
)


class CompactNumber(forms.NumberInput):
    def __init__(self, attrs=None):
        default = {
            'class': 'form-control form-control-sm calc-input',
            'step': 'any',
            'inputmode': 'decimal',
        }
        if attrs:
            default.update(attrs)
        super().__init__(attrs=default)


class CompactSelect(forms.Select):
    def __init__(self, attrs=None):
        default = {'class': 'form-select form-select-sm'}
        if attrs:
            default.update(attrs)
        super().__init__(attrs=default)


class DailyRouteReportForm(forms.ModelForm):
    class Meta:
        model = DailyRouteReport
        fields = [
            'route',
            'date',
            'total_sales',
            'total_returns',
            'cash_collected',
            'remaining_balance',
            'notes',
        ]
        widgets = {
            'route': CompactSelect(),
            'date': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control form-control-sm'},
                format='%Y-%m-%d',
            ),
            'total_sales': CompactNumber(attrs={'data-total': 'sales', 'readonly': True}),
            'total_returns': CompactNumber(attrs={'data-total': 'returns', 'readonly': True}),
            'cash_collected': CompactNumber(attrs={'data-cash': 'collected'}),
            'remaining_balance': CompactNumber(
                attrs={'data-total': 'remaining', 'readonly': True}
            ),
            'notes': forms.TextInput(attrs={'class': 'form-control form-control-sm'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date'].input_formats = ['%Y-%m-%d', '%d/%m/%Y']
        for name in ('total_sales', 'total_returns', 'cash_collected', 'remaining_balance'):
            self.fields[name].required = False


class RouteItemTransactionForm(forms.ModelForm):
    class Meta:
        model = RouteItemTransaction
        fields = [
            'product',
            'previous_balance',
            'requested_qty',
            'received_qty',
            'returned_qty',
            'net_qty',
            'unit_price',
            'total_amount',
        ]
        widgets = {
            'product': CompactSelect(attrs={'class': 'form-select form-select-sm product-select'}),
            'previous_balance': CompactNumber(attrs={'data-role': 'previous'}),
            'requested_qty': CompactNumber(attrs={'data-role': 'requested'}),
            'received_qty': CompactNumber(attrs={'data-role': 'received'}),
            'returned_qty': CompactNumber(attrs={'data-role': 'returned'}),
            'net_qty': CompactNumber(attrs={'data-role': 'net', 'readonly': True}),
            'unit_price': CompactNumber(attrs={'data-role': 'price'}),
            'total_amount': CompactNumber(attrs={'data-role': 'amount', 'readonly': True}),
        }


class ClientTransactionForm(forms.ModelForm):
    class Meta:
        model = ClientTransaction
        fields = [
            'client',
            'product',
            'qty_sold',
            'qty_returned',
            'total_value',
            'transaction_type',
        ]
        widgets = {
            'client': CompactSelect(),
            'product': CompactSelect(attrs={'class': 'form-select form-select-sm product-select'}),
            'qty_sold': CompactNumber(attrs={'data-role': 'qty-sold'}),
            'qty_returned': CompactNumber(attrs={'data-role': 'qty-returned'}),
            'total_value': CompactNumber(attrs={'data-role': 'value'}),
            'transaction_type': CompactSelect(attrs={'data-role': 'tx-type'}),
        }


RouteItemFormSet = inlineformset_factory(
    DailyRouteReport,
    RouteItemTransaction,
    form=RouteItemTransactionForm,
    extra=6,
    can_delete=True,
)

ClientTxFormSet = inlineformset_factory(
    DailyRouteReport,
    ClientTransaction,
    form=ClientTransactionForm,
    extra=4,
    can_delete=True,
)


# Master-data forms for panel
class ProductCategoryForm(forms.ModelForm):
    class Meta:
        model = ProductCategory
        fields = ['code', 'name', 'sort_order', 'is_active']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'sort_order': CompactNumber(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category', 'unit', 'default_price', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': CompactSelect(attrs={'class': 'form-select'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'default_price': CompactNumber(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['code', 'name', 'client_type', 'is_active']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'client_type': CompactSelect(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ['code', 'route_name', 'distributor_name', 'is_active']
        widgets = {
            'code': CompactNumber(attrs={'class': 'form-control'}),
            'route_name': forms.TextInput(attrs={'class': 'form-control'}),
            'distributor_name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
