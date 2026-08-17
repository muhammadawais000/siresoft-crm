from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, DetailView, TemplateView

from apps.skeletons.reporting import selectors, services
from apps.webui.forms import SavedReportForm


class SavedReportListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/reports/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["reports"] = selectors.get_reports_for_user(self.request.user)
        return ctx


class SavedReportDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/reports/detail.html"
    context_object_name = "report"

    def get_queryset(self):
        return selectors.get_reports_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["chart_data"] = services.run_report(self.object, self.request.user)
        return ctx


class SavedReportCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/reports/form.html"
    form_class = SavedReportForm

    def form_valid(self, form):
        report = services.create_report(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Report “{report.name}” created.")
        self.object = report
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:report_detail", args=[self.object.pk])
