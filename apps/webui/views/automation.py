from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.skeletons.workflow_engine import selectors, services
from apps.webui.forms import WorkflowRuleForm


class WorkflowRuleListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/automation/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["rules"] = selectors.get_all_rules()
        return ctx


class WorkflowRuleDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/automation/detail.html"
    context_object_name = "rule"
    queryset = selectors.get_all_rules()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["run_logs"] = self.object.run_logs.all()[:50]
        return ctx


class WorkflowRuleCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/automation/form.html"
    form_class = WorkflowRuleForm

    def form_valid(self, form):
        rule = services.create_rule(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Rule “{rule.name}” created.")
        self.object = rule
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:workflow_rule_detail", args=[self.object.pk])


class WorkflowRuleUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/automation/form.html"
    form_class = WorkflowRuleForm
    queryset = selectors.get_all_rules()

    def get_success_url(self):
        return reverse("webui:workflow_rule_detail", args=[self.object.pk])


class WorkflowRuleToggleView(LoginRequiredMixin, View):
    def post(self, request, pk):
        rule = get_object_or_404(selectors.get_all_rules(), pk=pk)
        services.toggle_rule(rule)
        messages.success(request, f"Rule “{rule.name}” is now {'active' if rule.is_active else 'inactive'}.")
        return redirect("webui:workflow_rule_detail", pk=pk)
