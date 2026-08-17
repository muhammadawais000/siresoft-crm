import factory

from apps.leads.models import Lead, LeadSource
from apps.users.factories import UserFactory


class LeadFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Lead

    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    email = factory.LazyAttribute(lambda o: f"{o.first_name}.{o.last_name}@example.com".lower())
    company_name = factory.Faker("company")
    source = LeadSource.WEB
    owner = factory.SubFactory(UserFactory)
    created_by = factory.SelfAttribute("owner")
