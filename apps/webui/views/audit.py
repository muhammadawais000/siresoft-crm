from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.views.generic import DetailView, TemplateView

from apps.skeletons.audit_log import selectors


class AuditLogListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/audit/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = selectors.get_all_entries()
        event_name = self.request.GET.get("event")
        if event_name:
            qs = qs.filter(event_name=event_name)
        paginator = Paginator(qs, 50)
        page_obj = paginator.get_page(self.request.GET.get("page"))
        ctx["page_obj"] = page_obj
        ctx["entries"] = page_obj.object_list
        ctx["current_event"] = event_name or ""
        return ctx


class AuditLogDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/audit/detail.html"
    context_object_name = "entry"
    queryset = selectors.get_all_entries()
