from django.db.models import Count

from apps.deals import selectors as deal_selectors
from apps.deals.models import DealStatus
from apps.leads import selectors as lead_selectors
from apps.leads.models import LeadStatus
from apps.skeletons.reporting.models import ReportType, SavedReport
from apps.users.models import User


def create_report(*, name: str, report_type: str, actor: User) -> SavedReport:
    return SavedReport.objects.create(name=name, report_type=report_type, owner=actor, created_by=actor)


def run_report(report: SavedReport, user: User) -> dict:
    if report.report_type == ReportType.LEAD_FUNNEL:
        status_labels = dict(LeadStatus.choices)
        rows = lead_selectors.get_leads_for_user(user).values("status").annotate(count=Count("id"))
        return {
            "labels": [status_labels.get(r["status"], r["status"]) for r in rows],
            "data": [r["count"] for r in rows],
        }

    if report.report_type == ReportType.PIPELINE_FORECAST:
        rows = list(deal_selectors.forecast_open_amount_by_stage(user))
        return {
            "labels": [r["stage__name"] for r in rows],
            "data": [float(r["total_amount"] or 0) for r in rows],
        }

    if report.report_type == ReportType.DEAL_VELOCITY:
        won = deal_selectors.get_deals_for_user(user, status=DealStatus.WON).exclude(actual_close_date=None)
        durations = [
            (d.actual_close_date - d.created_at.date()).days for d in won
        ]
        avg_days = round(sum(durations) / len(durations), 1) if durations else 0
        return {"labels": ["Average days to close"], "data": [avg_days]}

    return {"labels": [], "data": []}
