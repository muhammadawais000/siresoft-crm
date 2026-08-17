from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import CreateView, DetailView, TemplateView

from apps.skeletons.import_export import selectors, services
from apps.webui.forms import ImportJobForm


class ImportJobListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/data_tools/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["jobs"] = selectors.get_import_jobs_for_user(self.request.user)
        return ctx


class ImportJobDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/data_tools/detail.html"
    context_object_name = "job"

    def get_queryset(self):
        return selectors.get_import_jobs_for_user(self.request.user)


class ImportJobCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/data_tools/form.html"
    form_class = ImportJobForm

    def form_valid(self, form):
        job = services.create_import_job(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, "Import started — refresh in a few seconds to see progress.")
        self.object = job
        return redirect("webui:import_job_detail", pk=job.pk)
