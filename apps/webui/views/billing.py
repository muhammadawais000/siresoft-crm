from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.skeletons.catalog_billing import selectors, services
from apps.webui.forms import QuickLineItemForm, QuoteForm


class QuoteListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/billing/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_quotes_for_user(self.request.user)
        paginator = Paginator(qs, 25)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["quotes"] = page_obj.object_list
        return ctx


class QuoteDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/billing/detail.html"
    context_object_name = "quote"

    def get_queryset(self):
        return selectors.get_quotes_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["line_item_form"] = QuickLineItemForm()
        return ctx


class QuoteCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/billing/form.html"
    form_class = QuoteForm

    def form_valid(self, form):
        quote = services.create_quote(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Quote #{quote.pk} created.")
        self.object = quote
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:quote_detail", args=[self.object.pk])


class QuoteUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/billing/form.html"
    form_class = QuoteForm

    def get_queryset(self):
        return selectors.get_quotes_for_user(self.request.user)

    def get_success_url(self):
        return reverse("webui:quote_detail", args=[self.object.pk])


class QuoteAddLineItemView(LoginRequiredMixin, View):
    def post(self, request, pk):
        quote = get_object_or_404(selectors.get_quotes_for_user(request.user), pk=pk)
        form = QuickLineItemForm(request.POST)
        if form.is_valid():
            services.add_line_item(quote, form.cleaned_data["product"], form.cleaned_data["quantity"])
            messages.success(request, "Line item added.")
        return redirect("webui:quote_detail", pk=pk)


class QuoteSendView(LoginRequiredMixin, View):
    def post(self, request, pk):
        quote = get_object_or_404(selectors.get_quotes_for_user(request.user), pk=pk)
        services.send_quote(quote)
        messages.success(request, "Quote sent.")
        return redirect("webui:quote_detail", pk=pk)


class QuoteAcceptView(LoginRequiredMixin, View):
    def post(self, request, pk):
        quote = get_object_or_404(selectors.get_quotes_for_user(request.user), pk=pk)
        services.accept_quote(quote)
        messages.success(request, "Quote accepted.")
        return redirect("webui:quote_detail", pk=pk)


class QuoteRejectView(LoginRequiredMixin, View):
    def post(self, request, pk):
        quote = get_object_or_404(selectors.get_quotes_for_user(request.user), pk=pk)
        services.reject_quote(quote)
        messages.success(request, "Quote rejected.")
        return redirect("webui:quote_detail", pk=pk)
