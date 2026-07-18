"""django-filter sets for the four analytical dashboards."""

import django_filters
from django import forms

from .models import Client, ClientTransaction, DailyRouteReport, Route


class RouteSummaryFilter(django_filters.FilterSet):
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
    route = django_filters.ModelChoiceFilter(
        queryset=Route.objects.filter(is_active=True),
        label='خط التوزيع',
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )

    class Meta:
        model = DailyRouteReport
        fields = ['date_from', 'date_to', 'route']


class ClientTxFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(
        field_name='daily_report__date',
        lookup_expr='gte',
        label='من تاريخ',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}),
    )
    date_to = django_filters.DateFilter(
        field_name='daily_report__date',
        lookup_expr='lte',
        label='إلى تاريخ',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-sm'}),
    )
    route = django_filters.ModelChoiceFilter(
        field_name='daily_report__route',
        queryset=Route.objects.filter(is_active=True),
        label='خط التوزيع',
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )
    client = django_filters.ModelChoiceFilter(
        queryset=Client.objects.filter(is_active=True),
        label='العميل',
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )

    class Meta:
        model = ClientTransaction
        fields = ['date_from', 'date_to', 'route', 'client']
