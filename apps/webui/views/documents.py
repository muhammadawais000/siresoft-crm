from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, TemplateView

from apps.skeletons.documents import selectors, services
from apps.webui.forms import DocumentForm


class DocumentListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/documents/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_documents_for_user(self.request.user).select_related(
            "lead", "contact", "account", "deal", "uploaded_by"
        )
        paginator = Paginator(qs, 25)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["documents"] = page_obj.object_list
        return ctx


class DocumentUploadView(LoginRequiredMixin, CreateView):
    template_name = "webui/documents/form.html"
    form_class = DocumentForm

    def form_valid(self, form):
        document = services.upload_document(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"“{document.name}” uploaded.")
        self.object = document
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:document_list")


class DocumentDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        document = get_object_or_404(selectors.get_documents_for_user(request.user), pk=pk)
        document.file.delete(save=False)
        document.delete()
        messages.success(request, "Document deleted.")
        return redirect("webui:document_list")
