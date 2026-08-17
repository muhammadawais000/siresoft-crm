from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.leads import selectors, services
from apps.leads.models import LeadStatus
from apps.users.models import User
from apps.webui.forms import LeadForm


class LeadListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/leads/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_leads_for_user(self.request.user)

        status = self.request.GET.get("status")
        if status:
            qs = qs.filter(status=status)
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(first_name__icontains=q) | qs.filter(last_name__icontains=q) | qs.filter(
                company_name__icontains=q
            )

        paginator = Paginator(qs, 25)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["leads"] = page_obj.object_list
        ctx["status_choices"] = LeadStatus.choices
        ctx["current_status"] = status or ""
        ctx["current_q"] = q or ""
        return ctx


class LeadDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/leads/detail.html"
    context_object_name = "lead"

    def get_queryset(self):
        return selectors.get_leads_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["parent_type"] = "lead"
        return ctx


class LeadCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/leads/form.html"
    form_class = LeadForm

    def form_valid(self, form):
        lead = services.create_lead(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Lead “{lead.full_name or lead.email}” created.")
        self.object = lead
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:lead_detail", args=[self.object.pk])


class LeadUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/leads/form.html"
    form_class = LeadForm

    def get_queryset(self):
        return selectors.get_leads_for_user(self.request.user)

    def get_success_url(self):
        return reverse("webui:lead_detail", args=[self.object.pk])


class LeadConvertView(LoginRequiredMixin, View):
    def post(self, request, pk):
        lead = get_object_or_404(selectors.get_leads_for_user(request.user), pk=pk)
        try:
            result = services.convert_lead(lead, actor=request.user)
        except services.LeadAlreadyConverted:
            messages.error(request, "This lead was already converted.")
            return redirect("webui:lead_detail", pk=pk)

        messages.success(request, f"Lead converted — Account “{result.account.name}” created.")
        if result.deal:
            return redirect("webui:deal_detail", pk=result.deal.pk)
        return redirect("webui:account_detail", pk=result.account.pk)


class LeadAssignView(LoginRequiredMixin, View):
    def post(self, request, pk):
        lead = get_object_or_404(selectors.get_leads_for_user(request.user), pk=pk)
        new_owner = get_object_or_404(User, pk=request.POST.get("owner_id"))
        services.assign_owner(lead, new_owner=new_owner, actor=request.user)
        messages.success(request, f"Lead assigned to {new_owner}.")
        return redirect("webui:lead_detail", pk=pk)
