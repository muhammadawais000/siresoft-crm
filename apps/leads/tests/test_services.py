from django_tenants.test.cases import TenantTestCase

from apps.deals.factories import default_pipeline_with_stages
from apps.leads import services
from apps.leads.factories import LeadFactory
from apps.leads.models import LeadStatus
from apps.users.factories import UserFactory


class ConvertLeadTests(TenantTestCase):
    """Uses TenantTestCase (not plain pytest.mark.django_db) — it creates a
    real, isolated test schema per test class, which every tenant-scoped
    model test in this project must use."""

    def setUp(self):
        self.actor = UserFactory()
        default_pipeline_with_stages()

    def test_convert_lead_creates_account_contact_and_deal(self):
        lead = LeadFactory(owner=self.actor, created_by=self.actor, company_name="Acme Rockets")

        result = services.convert_lead(lead, actor=self.actor)
        lead.refresh_from_db()

        self.assertEqual(lead.status, LeadStatus.CONVERTED)
        self.assertIsNotNone(lead.converted_at)
        self.assertEqual(lead.converted_account, result.account)
        self.assertEqual(lead.converted_contact, result.contact)
        self.assertEqual(lead.converted_deal, result.deal)
        self.assertEqual(result.account.name, "Acme Rockets")
        self.assertEqual(result.contact.email, lead.email)

    def test_convert_lead_without_deal(self):
        lead = LeadFactory(owner=self.actor, created_by=self.actor)

        result = services.convert_lead(lead, actor=self.actor, create_deal=False)

        self.assertIsNone(result.deal)

    def test_convert_already_converted_lead_raises(self):
        lead = LeadFactory(owner=self.actor, created_by=self.actor)
        services.convert_lead(lead, actor=self.actor)
        lead.refresh_from_db()

        with self.assertRaises(services.LeadAlreadyConverted):
            services.convert_lead(lead, actor=self.actor)


class RecalculateScoreTests(TenantTestCase):
    def test_score_increases_with_more_signals(self):
        sparse_lead = LeadFactory.build(email="", phone="", company_name="", job_title="")
        rich_lead = LeadFactory.build(
            email="a@b.com", phone="555", company_name="Acme", job_title="CTO", source="referral"
        )

        self.assertLess(services.recalculate_score(sparse_lead), services.recalculate_score(rich_lead))
