from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.skeletons.integrations import selectors, services
from apps.webui.forms import WebhookEndpointForm


class WebhookEndpointListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/integrations/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["webhooks"] = selectors.get_all_webhooks()
        return ctx


class WebhookEndpointDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/integrations/detail.html"
    context_object_name = "webhook"
    queryset = selectors.get_all_webhooks()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["deliveries"] = self.object.deliveries.all()[:50]
        return ctx


class WebhookEndpointCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/integrations/form.html"
    form_class = WebhookEndpointForm

    def form_valid(self, form):
        endpoint = services.create_webhook(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Webhook “{endpoint.name}” created.")
        self.object = endpoint
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:webhook_detail", args=[self.object.pk])


class WebhookEndpointUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/integrations/form.html"
    form_class = WebhookEndpointForm
    queryset = selectors.get_all_webhooks()

    def get_success_url(self):
        return reverse("webui:webhook_detail", args=[self.object.pk])


class WebhookEndpointToggleView(LoginRequiredMixin, View):
    def post(self, request, pk):
        endpoint = get_object_or_404(selectors.get_all_webhooks(), pk=pk)
        services.toggle_webhook(endpoint)
        messages.success(request, f"Webhook “{endpoint.name}” is now {'active' if endpoint.is_active else 'inactive'}.")
        return redirect("webui:webhook_detail", pk=pk)
