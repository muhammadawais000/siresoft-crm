from datetime import timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from django.views.generic import TemplateView

from apps.accounts_contacts import selectors as account_selectors
from apps.activities import selectors as activity_selectors
from apps.activities.models import TaskStatus
from apps.deals import selectors as deal_selectors
from apps.deals.models import DealStatus
from apps.leads import selectors as lead_selectors
from apps.leads.models import LeadStatus


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "webui/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        today = timezone.localdate()

        leads_qs = lead_selectors.get_leads_for_user(user)
        deals_qs = deal_selectors.get_deals_for_user(user)
        open_deals_qs = deals_qs.filter(status=DealStatus.OPEN)
        tasks_qs = activity_selectors.get_tasks_for_user(user, status=TaskStatus.OPEN)

        open_pipeline_value = open_deals_qs.aggregate(total=Sum("amount"))["total"] or 0

        ctx["kpis"] = {
            "total_leads": leads_qs.count(),
            "total_accounts": account_selectors.get_accounts_for_user(user).count(),
            "open_deal_count": open_deals_qs.count(),
            "open_pipeline_value": open_pipeline_value,
            "tasks_due_today": tasks_qs.filter(due_date=today).count(),
            "tasks_overdue": tasks_qs.filter(due_date__lt=today).count(),
        }

        # Chart 1: lead status breakdown (donut)
        status_labels = dict(LeadStatus.choices)
        status_rows = leads_qs.values("status").annotate(count=Count("id")).order_by("status")
        lead_status_chart = {
            "labels": [status_labels.get(r["status"], r["status"]) for r in status_rows],
            "data": [r["count"] for r in status_rows],
        }

        # Chart 2: open pipeline value by stage (bar) — reuses the existing selector as-is
        stage_rows = list(deal_selectors.forecast_open_amount_by_stage(user))
        pipeline_chart = {
            "labels": [r["stage__name"] for r in stage_rows],
            "data": [float(r["total_amount"] or 0) for r in stage_rows],
        }

        # Chart 3: leads created per day, last 14 days (line) — fill gaps with 0
        window_start = today - timedelta(days=13)
        day_rows = (
            leads_qs.filter(created_at__date__gte=window_start)
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(count=Count("id"))
        )
        counts_by_day = {r["day"]: r["count"] for r in day_rows}
        days = [window_start + timedelta(days=i) for i in range(14)]
        leads_trend_chart = {
            "labels": [d.strftime("%b %d") for d in days],
            "data": [counts_by_day.get(d, 0) for d in days],
        }

        # Chart 4: deals won vs lost, last 30 days (bar)
        deal_window_start = today - timedelta(days=30)
        closed_rows = (
            deals_qs.filter(actual_close_date__gte=deal_window_start)
            .values("status")
            .annotate(count=Count("id"))
        )
        closed_by_status = {r["status"]: r["count"] for r in closed_rows}
        deals_outcome_chart = {
            "labels": ["Won", "Lost"],
            "data": [closed_by_status.get(DealStatus.WON, 0), closed_by_status.get(DealStatus.LOST, 0)],
        }

        # Passed as a dict, not a pre-dumped string: the `json_script` filter
        # in the template runs it through DjangoJSONEncoder itself (which
        # already handles Decimal), so double-encoding here would leave the
        # chart script reading an escaped JSON string instead of an object.
        ctx["chart_data"] = {
            "leadStatus": lead_status_chart,
            "pipelineByStage": pipeline_chart,
            "leadsTrend": leads_trend_chart,
            "dealsOutcome": deals_outcome_chart,
        }
        return ctx
