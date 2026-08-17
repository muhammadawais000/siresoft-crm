from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from apps.deals import selectors, services
from apps.deals.models import Pipeline, PipelineStage
from apps.webui.forms import DealForm


class DealBoardView(LoginRequiredMixin, TemplateView):
    template_name = "webui/deals/board.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        pipeline_id = self.request.GET.get("pipeline")
        pipeline = (
            Pipeline.objects.filter(pk=pipeline_id).first()
            if pipeline_id
            else Pipeline.objects.filter(is_default=True).first() or Pipeline.objects.first()
        )
        ctx["pipelines"] = Pipeline.objects.all()
        ctx["pipeline"] = pipeline

        if pipeline is None:
            ctx["columns"] = []
            return ctx

        deals_qs = selectors.get_deals_for_user(self.request.user, pipeline=pipeline)
        stages = list(pipeline.stages.order_by("order"))
        deals_by_stage = {}
        for deal in deals_qs:
            deals_by_stage.setdefault(deal.stage_id, []).append(deal)

        columns = []
        for i, stage in enumerate(stages):
            columns.append({
                "stage": stage,
                "deals": deals_by_stage.get(stage.id, []),
                "next_stage": stages[i + 1] if i + 1 < len(stages) else None,
            })
        ctx["columns"] = columns
        return ctx


class DealDetailView(LoginRequiredMixin, DetailView):
    template_name = "webui/deals/detail.html"
    context_object_name = "deal"

    def get_queryset(self):
        return selectors.get_deals_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["parent_type"] = "deal"
        ctx["stage_history"] = self.object.stage_history.select_related("from_stage", "to_stage", "changed_by")
        ctx["stages"] = self.object.pipeline.stages.order_by("order")
        return ctx


class DealCreateView(LoginRequiredMixin, CreateView):
    template_name = "webui/deals/form.html"
    form_class = DealForm

    def form_valid(self, form):
        deal = services.create_deal(actor=self.request.user, **form.cleaned_data)
        messages.success(self.request, f"Deal “{deal.name}” created.")
        self.object = deal
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("webui:deal_detail", args=[self.object.pk])


class DealUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "webui/deals/form.html"
    form_class = DealForm

    def get_queryset(self):
        return selectors.get_deals_for_user(self.request.user)

    def get_success_url(self):
        return reverse("webui:deal_detail", args=[self.object.pk])


class DealMoveStageView(LoginRequiredMixin, View):
    def post(self, request, pk):
        deal = get_object_or_404(selectors.get_deals_for_user(request.user), pk=pk)
        new_stage = get_object_or_404(PipelineStage, pk=request.POST.get("stage_id"))
        services.move_deal_stage(deal, new_stage, actor=request.user, notes=request.POST.get("notes", ""))
        messages.success(request, f"“{deal.name}” moved to {new_stage.name}.")

        next_url = request.POST.get("next")
        if next_url:
            return redirect(next_url)
        return redirect("webui:deal_detail", pk=pk)
