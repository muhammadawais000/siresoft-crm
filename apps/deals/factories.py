import factory

from apps.deals.models import Pipeline, PipelineStage


class PipelineFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Pipeline

    name = "New Business"
    is_default = True


class PipelineStageFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = PipelineStage

    pipeline = factory.SubFactory(PipelineFactory)
    name = "New"
    order = 0


def default_pipeline_with_stages() -> Pipeline:
    """Convenience for tests: a pipeline with New -> Qualified -> Won stages."""
    pipeline = PipelineFactory()
    PipelineStageFactory(pipeline=pipeline, name="New", order=0)
    PipelineStageFactory(pipeline=pipeline, name="Qualified", order=1)
    PipelineStageFactory(pipeline=pipeline, name="Won", order=2, is_won=True)
    return pipeline
