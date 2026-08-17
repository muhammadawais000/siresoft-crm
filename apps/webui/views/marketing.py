from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.skeletons.marketing import selectors, services
from apps.webui.forms import CampaignForm


class CampaignListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/marketing/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_campaigns_for_user(self.request.user)
        paginator = Paginator(qs, 25)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["campaigns"] = page_obj.object_list
        return ctx


class CampaignDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/marketing/detail.html"
    context_object_name = "campaign"

    def get_queryset(self):
        return selectors.get_campaigns_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["members"] = self.object.members.select_related("lead")
        return ctx


class CampaignCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/marketing/form.html"
    form_class = CampaignForm

    def form_valid(self, form):
        campaign = services.create_campaign(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Campaign “{campaign.name}” created.")
        self.object = campaign
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:campaign_detail", args=[self.object.pk])


class CampaignUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/marketing/form.html"
    form_class = CampaignForm

    def get_queryset(self):
        return selectors.get_campaigns_for_user(self.request.user)

    def get_success_url(self):
        return reverse("webui:campaign_detail", args=[self.object.pk])
