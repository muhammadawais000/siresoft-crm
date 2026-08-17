from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.skeletons.ticketing import selectors, services
from apps.skeletons.ticketing.models import TicketStatus
from apps.webui.forms import TicketForm


class TicketListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/support/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_tickets_for_user(self.request.user)
        status = self.request.GET.get("status")
        if status:
            qs = qs.filter(status=status)
        paginator = Paginator(qs, 25)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["tickets"] = page_obj.object_list
        ctx["status_choices"] = TicketStatus.choices
        ctx["current_status"] = status or ""
        return ctx


class TicketDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/support/detail.html"
    context_object_name = "ticket"

    def get_queryset(self):
        return selectors.get_tickets_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["comments"] = self.object.comments.select_related("author")
        return ctx


class TicketCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/support/form.html"
    form_class = TicketForm

    def form_valid(self, form):
        ticket = services.create_ticket(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Ticket “{ticket.subject}” created.")
        self.object = ticket
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:ticket_detail", args=[self.object.pk])


class TicketUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/support/form.html"
    form_class = TicketForm

    def get_queryset(self):
        return selectors.get_tickets_for_user(self.request.user)

    def get_success_url(self):
        return reverse("webui:ticket_detail", args=[self.object.pk])


class TicketResolveView(LoginRequiredMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(selectors.get_tickets_for_user(request.user), pk=pk)
        services.resolve_ticket(ticket, actor=request.user)
        messages.success(request, f"Ticket “{ticket.subject}” resolved.")
        return redirect("webui:ticket_detail", pk=pk)


class TicketCloseView(LoginRequiredMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(selectors.get_tickets_for_user(request.user), pk=pk)
        services.close_ticket(ticket, actor=request.user)
        messages.success(request, f"Ticket “{ticket.subject}” closed.")
        return redirect("webui:ticket_detail", pk=pk)


class TicketAddCommentView(LoginRequiredMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(selectors.get_tickets_for_user(request.user), pk=pk)
        body = request.POST.get("body", "").strip()
        if body:
            services.add_comment(ticket, author=request.user, body=body)
            messages.success(request, "Comment added.")
        return redirect("webui:ticket_detail", pk=pk)
