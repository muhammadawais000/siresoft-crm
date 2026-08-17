from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView

from apps.skeletons.notifications import selectors, services


class NotificationListView(LoginRequiredMixin, TemplateView):
    template_name = "webui/notifications/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["notifications"] = selectors.get_notifications_for_user(self.request.user)
        return ctx


class NotificationMarkReadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        notification = get_object_or_404(selectors.get_notifications_for_user(request.user), pk=pk)
        services.mark_read(notification)
        return redirect(notification.url or "webui:notification_list")


class NotificationMarkAllReadView(LoginRequiredMixin, View):
    def post(self, request):
        services.mark_all_read(request.user)
        return redirect("webui:notification_list")
