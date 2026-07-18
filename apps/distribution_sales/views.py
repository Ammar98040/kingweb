"""
واجهات قسم التوزيع والمبيعات — Class-Based Views.
التقرير اليومي يربط المسحوبات والمبيعات والمردود والعملاء الآجل والنقدية.
"""

import json
from datetime import datetime
from decimal import Decimal

from django.db import transaction
from django.db.models import Prefetch, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView, View

from .filters import DailyReportFilter
from .forms import (
    CreditFormSet,
    DailyReportForm,
    ReturnFormSet,
    SaleFormSet,
    WithdrawalFormSet,
)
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


class DashboardView(TemplateView):
    """لوحة الملخصات الكاملة حسب التاريخ والخطوط."""

    template_name = 'distribution_sales/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        selected = self.request.GET.get('date')
        if selected:
            try:
                report_date = datetime.strptime(selected, '%Y-%m-%d').date()
            except ValueError:
                report_date = timezone.localdate()
        else:
            report_date = timezone.localdate()

        reports = (
            DailyReport.objects.filter(date=report_date)
            .select_related('line')
            .order_by('line__code')
        )
        aggregates = reports.aggregate(
            sales=Sum('total_sales'),
            returns=Sum('total_returns'),
            cash=Sum('received'),
            remaining=Sum('total_remaining'),
            required=Sum('required_today'),
            credit=Sum('credit_sales_amount'),
        )

        lines = DistributionLine.objects.filter(is_active=True).order_by('code')
        reports_by_line = {r.line_id: r for r in reports}
        line_cards = [{'line': line, 'report': reports_by_line.get(line.id)} for line in lines]

        ctx.update(
            {
                'report_date': report_date,
                'reports': reports,
                'aggregates': aggregates,
                'line_cards': line_cards,
                'recent_reports': DailyReport.objects.select_related('line').order_by(
                    '-date', '-id'
                )[:10],
                'total_lines': lines.count(),
                'reports_count': reports.count(),
            }
        )
        return ctx


class DailyReportListView(ListView):
    model = DailyReport
    template_name = 'distribution_sales/report_list.html'
    context_object_name = 'reports'
    paginate_by = 50

    def get_queryset(self):
        qs = DailyReport.objects.select_related('line').order_by('-date', 'line__code')
        self.filterset = DailyReportFilter(self.request.GET, queryset=qs)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['filter'] = self.filterset
        return ctx


class DailyReportDetailView(DetailView):
    model = DailyReport
    template_name = 'distribution_sales/report_detail.html'
    context_object_name = 'report'

    def get_queryset(self):
        return DailyReport.objects.select_related('line').prefetch_related(
            Prefetch(
                'withdrawal_items',
                queryset=WithdrawalItem.objects.select_related('product'),
            ),
            Prefetch(
                'sale_items',
                queryset=SaleItem.objects.select_related('product'),
            ),
            Prefetch(
                'return_items',
                queryset=ReturnItem.objects.select_related('product'),
            ),
            Prefetch(
                'credit_issues',
                queryset=CreditIssue.objects.select_related('client', 'product'),
            ),
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        report = self.object
        clients = list(
            Client.objects.filter(
                line=report.line, is_credit_client=True, is_active=True
            )
        )
        product_ids = list(
            report.credit_issues.values_list('product_id', flat=True).distinct()
        )
        products = list(
            Product.objects.filter(id__in=product_ids).order_by('sort_order', 'name')
        )
        matrix = {}
        for issue in report.credit_issues.all():
            matrix.setdefault(issue.product_id, {})[issue.client_id] = issue.quantity

        credit_matrix_rows = []
        for product in products:
            row_map = matrix.get(product.id, {})
            credit_matrix_rows.append(
                {
                    'product': product,
                    'quantities': [row_map.get(c.id) for c in clients],
                }
            )
        ctx.update(
            {
                'credit_clients': clients,
                'credit_matrix_rows': credit_matrix_rows,
            }
        )
        return ctx


class ReportFormMixin:
    """منطق مشترك لحفظ التقرير مع كل الـ formsets المرتبطة."""

    model = DailyReport
    form_class = DailyReportForm
    template_name = 'distribution_sales/report_form.html'

    def get_success_url(self):
        return reverse('distribution_sales:report_detail', kwargs={'pk': self.object.pk})

    def _build_formsets(self, data=None, instance=None):
        prefixes = {
            'withdrawal_formset': ('withdrawal', WithdrawalFormSet),
            'sale_formset': ('sale', SaleFormSet),
            'return_formset': ('return', ReturnFormSet),
            'credit_formset': ('credit', CreditFormSet),
        }
        result = {}
        for key, (prefix, fs_class) in prefixes.items():
            if data is not None:
                result[key] = fs_class(data, instance=instance, prefix=prefix)
            else:
                result[key] = fs_class(instance=instance, prefix=prefix)
        return result

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        instance = getattr(self, 'object', None)
        for key in (
            'withdrawal_formset',
            'sale_formset',
            'return_formset',
            'credit_formset',
        ):
            if key not in ctx:
                ctx.update(self._build_formsets(instance=instance))
                break

        ctx['products_json'] = json.dumps(
            [
                {
                    'id': p.id,
                    'name': str(p),
                    'price': str(p.default_price),
                    'unit': p.unit_type,
                }
                for p in Product.objects.filter(is_active=True).order_by(
                    'sort_order', 'name'
                )
            ],
            ensure_ascii=False,
        )
        ctx['clients_by_line_json'] = json.dumps(
            {
                str(line.id): [
                    {'id': c.id, 'name': str(c)}
                    for c in line.clients.filter(is_active=True, is_credit_client=True)
                ]
                for line in DistributionLine.objects.prefetch_related('clients')
            },
            ensure_ascii=False,
        )
        return ctx

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save(commit=False)
        prev = self.object.previous_balance or Decimal('0')
        required = self.object.required_today or Decimal('0')
        received = self.object.received or Decimal('0')
        self.object.remaining_today = required - received
        self.object.total_remaining = prev + self.object.remaining_today
        self.object.save()

        formsets = self._build_formsets(data=self.request.POST, instance=self.object)
        if not all(fs.is_valid() for fs in formsets.values()):
            return self.render_to_response(
                self.get_context_data(form=form, **formsets)
            )

        for fs in formsets.values():
            fs.save()

        self.object.recalculate_totals_from_items(save=True)
        return super().form_valid(form)

    def form_invalid(self, form):
        instance = getattr(self, 'object', None)
        formsets = self._build_formsets(data=self.request.POST, instance=instance)
        return self.render_to_response(self.get_context_data(form=form, **formsets))


class DailyReportCreateView(ReportFormMixin, CreateView):
    def get_initial(self):
        initial = super().get_initial()
        initial['date'] = timezone.localdate()
        line_id = self.request.GET.get('line')
        if line_id:
            initial['line'] = line_id
        return initial


class DailyReportUpdateView(ReportFormMixin, UpdateView):
    def get_queryset(self):
        return DailyReport.objects.select_related('line')


class LineMetaJsonView(View):
    """بيانات الخط عند الاختيار: الموزع + العملاء."""

    def get(self, request, line_id):
        line = get_object_or_404(DistributionLine, pk=line_id)
        clients = list(
            line.clients.filter(is_active=True, is_credit_client=True).values(
                'id', 'name', 'is_free'
            )
        )
        return JsonResponse(
            {
                'id': line.id,
                'name': line.name,
                'distributor': line.distributor_name,
                'clients': clients,
            }
        )
