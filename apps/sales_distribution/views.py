"""
Class-based views: daily entry + four ORM-driven analytical dashboards.
"""

import json
from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Sum
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView,
    ListView,
    TemplateView,
    UpdateView,
)

from .filters import ClientTxFilter, RouteSummaryFilter
from .forms import (
    ClientForm,
    ClientTxFormSet,
    DailyRouteReportForm,
    ProductCategoryForm,
    ProductForm,
    RouteForm,
    RouteItemFormSet,
)
from .models import (
    Client,
    ClientTransaction,
    DailyRouteReport,
    Product,
    ProductCategory,
    Route,
    TransactionType,
)


class AnalyticsHubView(TemplateView):
    """Landing page linking entry and the four dashboards."""

    template_name = 'sales_distribution/hub.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        today = timezone.localdate()
        today_qs = DailyRouteReport.objects.filter(date=today)
        agg = today_qs.aggregate(
            sales=Sum('total_sales'),
            returns=Sum('total_returns'),
            cash=Sum('cash_collected'),
            remaining=Sum('remaining_balance'),
        )
        ctx.update(
            {
                'today': today,
                'aggregates': agg,
                'reports_today': today_qs.count(),
                'routes_count': Route.objects.filter(is_active=True).count(),
                'recent': DailyRouteReport.objects.select_related('route').order_by(
                    '-date', '-id'
                )[:8],
            }
        )
        return ctx


# ── Data entry ───────────────────────────────────────────────────────────────


class ReportEntryMixin:
    model = DailyRouteReport
    form_class = DailyRouteReportForm
    template_name = 'sales_distribution/entry_form.html'

    def get_success_url(self):
        return reverse('sales_distribution:hub')

    def _formsets(self, data=None, instance=None):
        if data is not None:
            return {
                'item_formset': RouteItemFormSet(data, instance=instance, prefix='items'),
                'client_formset': ClientTxFormSet(data, instance=instance, prefix='clients'),
            }
        return {
            'item_formset': RouteItemFormSet(instance=instance, prefix='items'),
            'client_formset': ClientTxFormSet(instance=instance, prefix='clients'),
        }

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        instance = getattr(self, 'object', None)
        if 'item_formset' not in ctx:
            ctx.update(self._formsets(instance=instance))
        ctx['products_json'] = json.dumps(
            [
                {'id': p.id, 'name': str(p), 'price': str(p.default_price)}
                for p in Product.objects.filter(is_active=True).select_related('category')
            ],
            ensure_ascii=False,
        )
        return ctx

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save(commit=False)
        cash = self.object.cash_collected or Decimal('0')
        self.object.cash_collected = cash
        self.object.save()

        formsets = self._formsets(data=self.request.POST, instance=self.object)
        if not all(fs.is_valid() for fs in formsets.values()):
            return self.render_to_response(self.get_context_data(form=form, **formsets))

        for fs in formsets.values():
            fs.save()

        self.object.recalculate_totals(save=True)
        messages.success(self.request, 'تم حفظ التقرير اليومي وتحديث اللوحات التحليلية.')
        return super().form_valid(form)

    def form_invalid(self, form):
        formsets = self._formsets(data=self.request.POST, instance=getattr(self, 'object', None))
        return self.render_to_response(self.get_context_data(form=form, **formsets))


class DailyReportCreateView(ReportEntryMixin, CreateView):
    def get_initial(self):
        initial = super().get_initial()
        initial['date'] = timezone.localdate()
        return initial


class DailyReportUpdateView(ReportEntryMixin, UpdateView):
    pass


class DailyReportListView(ListView):
    model = DailyRouteReport
    template_name = 'sales_distribution/report_list.html'
    context_object_name = 'reports'
    paginate_by = 40

    def get_queryset(self):
        return DailyRouteReport.objects.select_related('route').order_by('-date', 'route__code')


# ── Report 1: Route summaries ────────────────────────────────────────────────


class RouteSummaryDashboard(TemplateView):
    """تفاصيل إيرادات وراجع الخطوط."""

    template_name = 'sales_distribution/report_routes.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = DailyRouteReport.objects.select_related('route').order_by('-date', 'route__code')
        filterset = RouteSummaryFilter(self.request.GET, queryset=qs)
        rows = filterset.qs
        totals = rows.aggregate(
            sales=Sum('total_sales'),
            returns=Sum('total_returns'),
            cash=Sum('cash_collected'),
            remaining=Sum('remaining_balance'),
        )
        ctx.update({'filter': filterset, 'rows': rows, 'totals': totals})
        return ctx


# ── Report 2: Sales by client ────────────────────────────────────────────────


class SalesByClientDashboard(TemplateView):
    """مبيعات حسب العميل."""

    template_name = 'sales_distribution/report_client_sales.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        base = ClientTransaction.objects.filter(
            transaction_type=TransactionType.SALE
        ).select_related('client', 'daily_report', 'daily_report__route')
        filterset = ClientTxFilter(self.request.GET, queryset=base)
        rows = (
            filterset.qs.values('client_id', 'client__name', 'client__code')
            .annotate(
                total_net=Sum('total_value'),
                tx_count=Count('id'),
            )
            .order_by('-total_net')
        )
        grand = filterset.qs.aggregate(total=Sum('total_value'))
        ctx.update({'filter': filterset, 'rows': rows, 'grand_total': grand['total']})
        return ctx


# ── Report 3: Returns by client ──────────────────────────────────────────────


class ReturnsByClientDashboard(TemplateView):
    """مردود مبيعات حسب العميل."""

    template_name = 'sales_distribution/report_client_returns.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        base = ClientTransaction.objects.filter(
            transaction_type=TransactionType.RETURN
        ).select_related('client', 'daily_report')
        filterset = ClientTxFilter(self.request.GET, queryset=base)
        rows = (
            filterset.qs.values('client_id', 'client__name', 'client__code')
            .annotate(
                total_returned=Sum('total_value'),
                tx_count=Count('id'),
            )
            .order_by('-total_returned')
        )
        grand = filterset.qs.aggregate(total=Sum('total_value'))
        ctx.update({'filter': filterset, 'rows': rows, 'grand_total': grand['total']})
        return ctx


# ── Report 4: Sales & returns by category ────────────────────────────────────


class CategoryDashboard(TemplateView):
    """المبيعات والمرتجعات حسب المجموعة."""

    template_name = 'sales_distribution/report_categories.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        route_id = self.request.GET.get('route')

        from .models import RouteItemTransaction

        item_qs = RouteItemTransaction.objects.select_related(
            'product__category', 'daily_report'
        )
        client_qs = ClientTransaction.objects.select_related(
            'product__category', 'daily_report'
        )

        if date_from:
            item_qs = item_qs.filter(daily_report__date__gte=date_from)
            client_qs = client_qs.filter(daily_report__date__gte=date_from)
        if date_to:
            item_qs = item_qs.filter(daily_report__date__lte=date_to)
            client_qs = client_qs.filter(daily_report__date__lte=date_to)
        if route_id:
            item_qs = item_qs.filter(daily_report__route_id=route_id)
            client_qs = client_qs.filter(daily_report__route_id=route_id)

        # Sales from items (total_amount) and client sales by category
        from django.db.models import DecimalField, ExpressionWrapper, F

        item_sales = (
            item_qs.values('product__category_id', 'product__category__name', 'product__category__code')
            .annotate(sales_amount=Sum('total_amount'))
        )
        return_expr = ExpressionWrapper(
            F('returned_qty') * F('unit_price'),
            output_field=DecimalField(max_digits=14, decimal_places=2),
        )
        item_returns = (
            item_qs.values('product__category_id', 'product__category__name', 'product__category__code')
            .annotate(return_amount=Sum(return_expr))
        )

        client_sales = (
            client_qs.filter(transaction_type=TransactionType.SALE, product__isnull=False)
            .values('product__category_id', 'product__category__name', 'product__category__code')
            .annotate(sales_amount=Sum('total_value'))
        )
        client_returns = (
            client_qs.filter(transaction_type=TransactionType.RETURN, product__isnull=False)
            .values('product__category_id', 'product__category__name', 'product__category__code')
            .annotate(return_amount=Sum('total_value'))
        )

        merged = {}
        for row in list(item_sales) + list(client_sales):
            key = row['product__category_id']
            if key is None:
                continue
            bucket = merged.setdefault(
                key,
                {
                    'code': row['product__category__code'] or '',
                    'name': row['product__category__name'] or 'بدون مجموعة',
                    'sales': Decimal('0'),
                    'returns': Decimal('0'),
                },
            )
            bucket['sales'] += row.get('sales_amount') or Decimal('0')

        for row in list(item_returns) + list(client_returns):
            key = row['product__category_id']
            if key is None:
                continue
            bucket = merged.setdefault(
                key,
                {
                    'code': row['product__category__code'] or '',
                    'name': row['product__category__name'] or 'بدون مجموعة',
                    'sales': Decimal('0'),
                    'returns': Decimal('0'),
                },
            )
            bucket['returns'] += row.get('return_amount') or Decimal('0')

        rows = sorted(merged.values(), key=lambda r: r['name'])
        totals = {
            'sales': sum((r['sales'] for r in rows), Decimal('0')),
            'returns': sum((r['returns'] for r in rows), Decimal('0')),
        }
        ctx.update(
            {
                'rows': rows,
                'totals': totals,
                'routes': Route.objects.filter(is_active=True),
                'date_from': date_from or '',
                'date_to': date_to or '',
                'route_id': route_id or '',
            }
        )
        return ctx


# ── Master data (panel) ──────────────────────────────────────────────────────


class CategoryListView(ListView):
    model = ProductCategory
    template_name = 'sales_distribution/master/categories.html'
    context_object_name = 'categories'


class CategoryCreateView(CreateView):
    model = ProductCategory
    form_class = ProductCategoryForm
    template_name = 'sales_distribution/master/category_form.html'
    success_url = reverse_lazy('sales_distribution:categories')

    def form_valid(self, form):
        messages.success(self.request, 'تم حفظ المجموعة.')
        return super().form_valid(form)


class CategoryUpdateView(UpdateView):
    model = ProductCategory
    form_class = ProductCategoryForm
    template_name = 'sales_distribution/master/category_form.html'
    success_url = reverse_lazy('sales_distribution:categories')


class SDProductListView(ListView):
    model = Product
    template_name = 'sales_distribution/master/products.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.select_related('category').order_by(
            'category__sort_order', 'name'
        )


class SDProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'sales_distribution/master/product_form.html'
    success_url = reverse_lazy('sales_distribution:products')

    def form_valid(self, form):
        messages.success(self.request, 'تم حفظ الصنف.')
        return super().form_valid(form)


class SDProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'sales_distribution/master/product_form.html'
    success_url = reverse_lazy('sales_distribution:products')


class SDClientListView(ListView):
    model = Client
    template_name = 'sales_distribution/master/clients.html'
    context_object_name = 'clients'


class SDClientCreateView(CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'sales_distribution/master/client_form.html'
    success_url = reverse_lazy('sales_distribution:clients')

    def form_valid(self, form):
        messages.success(self.request, 'تم حفظ العميل.')
        return super().form_valid(form)


class SDClientUpdateView(UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'sales_distribution/master/client_form.html'
    success_url = reverse_lazy('sales_distribution:clients')


class SDRouteListView(ListView):
    model = Route
    template_name = 'sales_distribution/master/routes.html'
    context_object_name = 'routes'


class SDRouteCreateView(CreateView):
    model = Route
    form_class = RouteForm
    template_name = 'sales_distribution/master/route_form.html'
    success_url = reverse_lazy('sales_distribution:routes')

    def form_valid(self, form):
        messages.success(self.request, 'تم حفظ الخط.')
        return super().form_valid(form)


class SDRouteUpdateView(UpdateView):
    model = Route
    form_class = RouteForm
    template_name = 'sales_distribution/master/route_form.html'
    success_url = reverse_lazy('sales_distribution:routes')
