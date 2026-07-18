"""فلاتر التقارير اليومية حسب التاريخ والخط والموزع."""

import django_filters
from django import forms

from .models import DailyReport, DistributionLine


class DailyReportFilter(django_filters.FilterSet):
    date = django_filters.DateFilter(
        field_name='date',
        label='التاريخ',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}),
    )
    date_from = django_filters.DateFilter(
        field_name='date',
        lookup_expr='gte',
        label='من تاريخ',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}),
    )
    date_to = django_filters.DateFilter(
        field_name='date',
        lookup_expr='lte',
        label='إلى تاريخ',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}),
    )
    line = django_filters.ModelChoiceFilter(
        queryset=DistributionLine.objects.filter(is_active=True),
        label='خط التوزيع',
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )
    distributor = django_filters.CharFilter(
        field_name='line__distributor_name',
        lookup_expr='icontains',
        label='الموزع',
        widget=forms.TextInput(
            attrs={'class': 'form-control form-control-sm', 'placeholder': 'اسم الموزع'}
        ),
    )

    class Meta:
        model = DailyReport
        fields = ['date', 'date_from', 'date_to', 'line', 'distributor']
