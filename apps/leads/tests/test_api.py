from django.contrib.auth.models import Group
from django_tenants.test.cases import TenantTestCase
from rest_framework.test import APIClient

from apps.leads.factories import LeadFactory
from apps.rbac.services import seed_default_roles
from apps.users.factories import UserFactory


class LeadRbacScopingTests(TenantTestCase):
    """Proves the RBAC row-level scoping (apps.rbac.scoping) actually holds
    through the full API stack: a Sales Rep sees only their own leads, a
    Sales Manager (granted `view_all_lead`) sees everyone's."""

    def setUp(self):
        seed_default_roles()
        self.rep = UserFactory(username="rep")
        self.rep.groups.add(Group.objects.get(name="Sales Rep"))
        self.manager = UserFactory(username="manager")
        self.manager.groups.add(Group.objects.get(name="Sales Manager"))

        self.own_lead = LeadFactory(owner=self.rep, created_by=self.rep)
        self.other_lead = LeadFactory(owner=self.manager, created_by=self.manager)

    def _client_for(self, user):
        # SERVER_NAME must match a real Domain for the current tenant, or
        # TenantMainMiddleware can't resolve a schema for the request — and
        # critically, its failure path leaves connection.schema_name wrong
        # for every test that runs afterward (that Python-level attribute
        # isn't part of the per-test transaction rollback). TenantTestCase
        # registers get_test_tenant_domain() as an allowed Domain for the
        # test tenant in setUpClass specifically so tests can use it here.
        client = APIClient(SERVER_NAME=self.get_test_tenant_domain())
        client.force_authenticate(user=user)
        return client

    def test_rep_sees_only_own_leads(self):
        resp = self._client_for(self.rep).get("/api/v1/leads/")
        ids = {row["id"] for row in resp.data["results"]}

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ids, {self.own_lead.id})

    def test_manager_sees_all_leads(self):
        resp = self._client_for(self.manager).get("/api/v1/leads/")
        ids = {row["id"] for row in resp.data["results"]}

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ids, {self.own_lead.id, self.other_lead.id})

    def test_rep_cannot_delete_lead(self):
        resp = self._client_for(self.rep).delete(f"/api/v1/leads/{self.own_lead.id}/")

        self.assertEqual(resp.status_code, 403)
