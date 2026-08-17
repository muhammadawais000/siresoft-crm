from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.accounts_contacts import selectors, services
from apps.webui.forms import AccountForm


class AccountListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/accounts/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_accounts_for_user(self.request.user)
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(name__icontains=q)
        paginator = Paginator(qs, 25)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["accounts"] = page_obj.object_list
        ctx["current_q"] = q or ""
        return ctx


class AccountDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/accounts/detail.html"
    context_object_name = "account"

    def get_queryset(self):
        return selectors.get_accounts_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["parent_type"] = "account"
        ctx["contacts"] = self.object.contacts.all()
        ctx["deals"] = self.object.deals.all()
        return ctx


class AccountCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/accounts/form.html"
    form_class = AccountForm

    def form_valid(self, form):
        account = services.create_account(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Account “{account.name}” created.")
        self.object = account
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:account_detail", args=[self.object.pk])


class AccountUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/accounts/form.html"
    form_class = AccountForm

    def get_queryset(self):
        return selectors.get_accounts_for_user(self.request.user)

    def get_success_url(self):
        return reverse("webui:account_detail", args=[self.object.pk])
