from django import template

register = template.Library()

_PRIORITY_CLASSES = {
    "low": "bg-slate-100 text-slate-600",
    "medium": "bg-amber-100 text-amber-700",
    "high": "bg-rose-100 text-rose-700",
}


@register.filter
def priority_badge_class(priority: str) -> str:
    return _PRIORITY_CLASSES.get(priority, "bg-slate-100 text-slate-600")


_STATUS_CLASSES = {
    # Lead statuses
    "new": "bg-sky-100 text-sky-700",
    "contacted": "bg-amber-100 text-amber-700",
    "qualified": "bg-violet-100 text-violet-700",
    "unqualified": "bg-slate-100 text-slate-500",
    "converted": "bg-emerald-100 text-emerald-700",
    # Deal statuses
    "open": "bg-sky-100 text-sky-700",
    "won": "bg-emerald-100 text-emerald-700",
    "lost": "bg-rose-100 text-rose-700",
}


@register.filter
def status_badge_class(status: str) -> str:
    return _STATUS_CLASSES.get(status, "bg-slate-100 text-slate-600")
