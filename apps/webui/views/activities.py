from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView

from apps.accounts_contacts.models import Account, Contact
from apps.activities import selectors, services
from apps.activities.models import TaskStatus
from apps.deals.models import Deal
from apps.leads.models import Lead
from apps.webui.forms import QuickActivityForm, QuickNoteForm, QuickTaskForm

# Maps the URL's `parent_type` segment to its model + the webui detail URL
# name, so the 3 quick-add views below work identically for all 4 attachable
# parent types instead of needing 12 near-duplicate view classes.
PARENT_TYPES = {
    "lead": (Lead, "webui:lead_detail"),
    "account": (Account, "webui:account_detail"),
    "contact": (Contact, "webui:contact_detail"),
    "deal": (Deal, "webui:deal_detail"),
}


def _resolve_parent(parent_type, parent_id):
    model, detail_url_name = PARENT_TYPES[parent_type]
    parent = get_object_or_404(model, pk=parent_id)
    return parent, detail_url_name


class TaskListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/activities/task_list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        show = self.request.GET.get("show", "open")
        qs = selectors.get_tasks_for_user(self.request.user).select_related(
            "lead", "contact", "account", "deal", "assigned_to"
        )
        if show == "open":
            qs = qs.filter(status=TaskStatus.OPEN)
        ctx["tasks"] = qs
        ctx["show"] = show
        return ctx


class TaskCompleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = get_object_or_404(selectors.get_tasks_for_user(request.user), pk=pk)
        services.complete_task(task, actor=request.user)
        messages.success(request, f"“{task.title}” marked complete.")
        next_url = request.POST.get("next")
        return redirect(next_url or "webui:task_list")


class AddNoteView(LoginRequiredMixin, View):
    def post(self, request, parent_type, parent_id):
        parent, detail_url_name = _resolve_parent(parent_type, parent_id)
        form = QuickNoteForm(request.POST)
        if form.is_valid():
            services.create_note(actor=request.user, **{parent_type: parent}, **form.cleaned_data)
            messages.success(request, "Note added.")
        else:
            messages.error(request, "Could not add note — please try again.")
        return redirect(detail_url_name, pk=parent_id)


class AddTaskView(LoginRequiredMixin, View):
    def post(self, request, parent_type, parent_id):
        parent, detail_url_name = _resolve_parent(parent_type, parent_id)
        form = QuickTaskForm(request.POST)
        if form.is_valid():
            services.create_task(actor=request.user, **{parent_type: parent}, **form.cleaned_data)
            messages.success(request, "Task added.")
        else:
            messages.error(request, "Could not add task — please check the form.")
        return redirect(detail_url_name, pk=parent_id)


class AddActivityView(LoginRequiredMixin, View):
    def post(self, request, parent_type, parent_id):
        parent, detail_url_name = _resolve_parent(parent_type, parent_id)
        form = QuickActivityForm(request.POST)
        if form.is_valid():
            services.create_activity(actor=request.user, **{parent_type: parent}, **form.cleaned_data)
            messages.success(request, "Activity logged.")
        else:
            messages.error(request, "Could not log activity — please check the form.")
        return redirect(detail_url_name, pk=parent_id)
