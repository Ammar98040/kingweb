"""
لوحة الإدارة المخصصة داخل المشروع — واجهات تفاعلية بدل Django Admin.
مسارها: /panel/
"""

from django.contrib import messages
from django.db.models import Count, Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import ClientAdminForm, DistributionLineAdminForm, ProductAdminForm
from .models import Client, DailyReport, DistributionLine, Product


class PanelHomeView(TemplateView):
    """صفحة رئيسية للوحة الإدارة مع ملخصات وروابط سريعة."""

    template_name = 'panel/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                'products_count': Product.objects.count(),
                'products_active': Product.objects.filter(is_active=True).count(),
                'lines_count': DistributionLine.objects.count(),
                'lines_active': DistributionLine.objects.filter(is_active=True).count(),
                'clients_count': Client.objects.count(),
                'clients_credit': Client.objects.filter(is_credit_client=True).count(),
                'reports_count': DailyReport.objects.count(),
                'recent_reports': DailyReport.objects.select_related('line').order_by(
                    '-date', '-id'
                )[:8],
                'lines_with_stats': DistributionLine.objects.annotate(
                    clients_n=Count('clients', filter=Q(clients__is_active=True)),
                    reports_n=Count('reports'),
                ).order_by('code'),
            }
        )
        return ctx


# ── الأصناف ──────────────────────────────────────────────────────────────────


class ProductListView(ListView):
    model = Product
    template_name = 'panel/products/list.html'
    context_object_name = 'products'
    paginate_by = 40

    def get_queryset(self):
        qs = Product.objects.all().order_by('sort_order', 'name')
        q = self.request.GET.get('q', '').strip()
        status = self.request.GET.get('status', '')
        if q:
            qs = qs.filter(name__icontains=q)
        if status == 'active':
            qs = qs.filter(is_active=True)
        elif status == 'inactive':
            qs = qs.filter(is_active=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '')
        ctx['status'] = self.request.GET.get('status', '')
        return ctx


class ProductCreateView(CreateView):
    model = Product
    form_class = ProductAdminForm
    template_name = 'panel/products/form.html'
    success_url = reverse_lazy('distribution_sales:panel_products')

    def form_valid(self, form):
        messages.success(self.request, 'تم إضافة الصنف بنجاح.')
        return super().form_valid(form)


class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductAdminForm
    template_name = 'panel/products/form.html'
    success_url = reverse_lazy('distribution_sales:panel_products')

    def form_valid(self, form):
        messages.success(self.request, 'تم تحديث الصنف بنجاح.')
        return super().form_valid(form)


class ProductDeleteView(DeleteView):
    model = Product
    template_name = 'panel/products/confirm_delete.html'
    success_url = reverse_lazy('distribution_sales:panel_products')

    def form_valid(self, form):
        messages.success(self.request, 'تم حذف الصنف.')
        return super().form_valid(form)


# ── خطوط التوزيع ─────────────────────────────────────────────────────────────


class LineListView(ListView):
    model = DistributionLine
    template_name = 'panel/lines/list.html'
    context_object_name = 'lines'

    def get_queryset(self):
        return DistributionLine.objects.annotate(
            clients_n=Count('clients'),
            reports_n=Count('reports'),
        ).order_by('code')


class LineCreateView(CreateView):
    model = DistributionLine
    form_class = DistributionLineAdminForm
    template_name = 'panel/lines/form.html'
    success_url = reverse_lazy('distribution_sales:panel_lines')

    def form_valid(self, form):
        messages.success(self.request, 'تم إضافة خط التوزيع بنجاح.')
        return super().form_valid(form)


class LineUpdateView(UpdateView):
    model = DistributionLine
    form_class = DistributionLineAdminForm
    template_name = 'panel/lines/form.html'
    success_url = reverse_lazy('distribution_sales:panel_lines')

    def form_valid(self, form):
        messages.success(self.request, 'تم تحديث خط التوزيع بنجاح.')
        return super().form_valid(form)


class LineDeleteView(DeleteView):
    model = DistributionLine
    template_name = 'panel/lines/confirm_delete.html'
    success_url = reverse_lazy('distribution_sales:panel_lines')

    def form_valid(self, form):
        messages.success(self.request, 'تم حذف خط التوزيع.')
        return super().form_valid(form)


# ── العملاء ──────────────────────────────────────────────────────────────────


class ClientListView(ListView):
    model = Client
    template_name = 'panel/clients/list.html'
    context_object_name = 'clients'
    paginate_by = 40

    def get_queryset(self):
        qs = Client.objects.select_related('line').order_by('line__code', 'name')
        q = self.request.GET.get('q', '').strip()
        line_id = self.request.GET.get('line', '')
        if q:
            qs = qs.filter(name__icontains=q)
        if line_id:
            qs = qs.filter(line_id=line_id)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '')
        ctx['line_id'] = self.request.GET.get('line', '')
        ctx['lines'] = DistributionLine.objects.filter(is_active=True).order_by('code')
        return ctx


class ClientCreateView(CreateView):
    model = Client
    form_class = ClientAdminForm
    template_name = 'panel/clients/form.html'
    success_url = reverse_lazy('distribution_sales:panel_clients')

    def get_initial(self):
        initial = super().get_initial()
        line_id = self.request.GET.get('line')
        if line_id:
            initial['line'] = line_id
        return initial

    def form_valid(self, form):
        messages.success(self.request, 'تم إضافة العميل بنجاح.')
        return super().form_valid(form)


class ClientUpdateView(UpdateView):
    model = Client
    form_class = ClientAdminForm
    template_name = 'panel/clients/form.html'
    success_url = reverse_lazy('distribution_sales:panel_clients')

    def form_valid(self, form):
        messages.success(self.request, 'تم تحديث العميل بنجاح.')
        return super().form_valid(form)


class ClientDeleteView(DeleteView):
    model = Client
    template_name = 'panel/clients/confirm_delete.html'
    success_url = reverse_lazy('distribution_sales:panel_clients')

    def form_valid(self, form):
        messages.success(self.request, 'تم حذف العميل.')
        return super().form_valid(form)
