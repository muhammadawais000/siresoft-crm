from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, TemplateView

from apps.skeletons.communication_hub import selectors, services
from apps.webui.forms import CommunicationLogForm


class CommunicationLogListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/inbox/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_communications_for_user(self.request.user).select_related(
            "lead", "contact", "account", "deal", "logged_by"
        )
        paginator = Paginator(qs, 25)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["logs"] = page_obj.object_list
        return ctx


class CommunicationLogCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/inbox/form.html"
    form_class = CommunicationLogForm

    def form_valid(self, form):
        log = services.log_communication(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, "Communication logged.")
        self.object = log
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:communication_list")
