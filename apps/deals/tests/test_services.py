from django_tenants.test.cases import TenantTestCase

from apps.deals import services
from apps.deals.factories import default_pipeline_with_stages
from apps.deals.models import DealStatus, PipelineStage
from apps.users.factories import UserFactory


class MoveDealStageTests(TenantTestCase):
    def setUp(self):
        self.actor = UserFactory()
        self.pipeline = default_pipeline_with_stages()
        from apps.accounts_contacts.factories import AccountFactory

        self.account = AccountFactory(owner=self.actor, created_by=self.actor)
        self.deal = services.create_deal(
            name="Test Deal", account=self.account, actor=self.actor, pipeline=self.pipeline
        )

    def test_move_to_won_stage_sets_status_and_close_date(self):
        won_stage = PipelineStage.objects.get(pipeline=self.pipeline, name="Won")

        services.move_deal_stage(self.deal, won_stage, actor=self.actor, notes="Closed it")
        self.deal.refresh_from_db()

        self.assertEqual(self.deal.status, DealStatus.WON)
        self.assertIsNotNone(self.deal.actual_close_date)
        self.assertEqual(self.deal.stage_history.count(), 1)
        history = self.deal.stage_history.first()
        self.assertEqual(history.to_stage, won_stage)
        self.assertEqual(history.notes, "Closed it")
