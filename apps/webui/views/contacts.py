from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.accounts_contacts import selectors, services
from apps.webui.forms import ContactForm


class ContactListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/contacts/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_contacts_for_user(self.request.user)
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(first_name__icontains=q) | qs.filter(last_name__icontains=q)
        paginator = Paginator(qs, 25)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["contacts"] = page_obj.object_list
        ctx["current_q"] = q or ""
        return ctx


class ContactDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/contacts/detail.html"
    context_object_name = "contact"

    def get_queryset(self):
        return selectors.get_contacts_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["parent_type"] = "contact"
        return ctx


class ContactCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/contacts/form.html"
    form_class = ContactForm

    def form_valid(self, form):
        contact = services.create_contact(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Contact “{contact.full_name}” created.")
        self.object = contact
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:contact_detail", args=[self.object.pk])


class ContactUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/contacts/form.html"
    form_class = ContactForm

    def get_queryset(self):
        return selectors.get_contacts_for_user(self.request.user)

    def get_success_url(self):
        return reverse("webui:contact_detail", args=[self.object.pk])


class ContactSetPrimaryView(LoginRequiredMixin, View):
    def post(self, request, pk):
        contact = get_object_or_404(selectors.get_contacts_for_user(request.user), pk=pk)
        services.set_primary_contact(contact, actor=request.user)
        messages.success(request, f"{contact.full_name} set as primary contact.")
        return redirect("webui:contact_detail", pk=pk)
