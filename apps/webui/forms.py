from django import forms

from apps.accounts_contacts.models import Account, Contact
from apps.activities.models import ActivityType, TaskPriority
from apps.deals.models import Deal
from apps.leads.models import Lead
from apps.skeletons.catalog_billing.models import Product, Quote
from apps.skeletons.documents.models import Document
from apps.skeletons.marketing.models import Campaign
from apps.skeletons.ticketing.models import Ticket
from apps.skeletons.communication_hub.models import CommunicationLog
from apps.skeletons.integrations.models import WebhookEndpoint
from apps.skeletons.import_export.models import ImportJob
from apps.skeletons.reporting.models import SavedReport
from apps.skeletons.workflow_engine.models import WorkflowRule
from apps.users.models import User


class TailwindStyledFormMixin:
    """Applies the .field-input Tailwind component class (defined in
    input.css) to every widget automatically, so individual form
    definitions below never repeat CSS classes."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault(
                    "class", "h-4 w-4 rounded border-slate-300 text-brand-600 focus:ring-brand-600"
                )
            else:
                widget.attrs.setdefault("class", "field-input")
                if isinstance(widget, forms.Textarea):
                    widget.attrs.setdefault("rows", 3)


class LeadForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = Lead
        fields = [
            "first_name", "last_name", "email", "phone",
            "company_name", "job_title", "source", "notes_summary",
        ]


class AccountForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = Account
        fields = [
            "name", "industry", "website", "phone", "billing_address",
            "employee_count", "annual_revenue", "description",
        ]


class ContactForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["first_name", "last_name", "email", "phone", "title", "account", "is_primary"]


class DealForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = Deal
        fields = [
            "name", "account", "primary_contact", "pipeline",
            "amount", "currency", "expected_close_date",
        ]
        widgets = {
            "expected_close_date": forms.DateInput(attrs={"type": "date"}),
        }


class TicketForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["subject", "description", "priority", "account", "contact", "assigned_to"]


class CampaignForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = Campaign
        fields = ["name", "type", "start_date", "end_date", "budget", "description"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


class QuoteForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = Quote
        fields = ["account", "deal", "valid_until"]
        widgets = {"valid_until": forms.DateInput(attrs={"type": "date"})}


class QuickLineItemForm(TailwindStyledFormMixin, forms.Form):
    product = forms.ModelChoiceField(queryset=Product.objects.filter(is_active=True))
    quantity = forms.IntegerField(min_value=1, initial=1)


class DocumentForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = Document
        fields = ["name", "file", "description", "lead", "contact", "account", "deal"]

    def clean(self):
        cleaned = super().clean()
        attached = [cleaned.get("lead"), cleaned.get("contact"), cleaned.get("account"), cleaned.get("deal")]
        if sum(1 for a in attached if a is not None) != 1:
            raise forms.ValidationError("Attach this document to exactly one of Lead / Contact / Account / Deal.")
        return cleaned


class WorkflowRuleForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = WorkflowRule
        fields = ["name", "trigger_event", "action_type", "action_config"]
        widgets = {"action_config": forms.Textarea(attrs={"rows": 3, "placeholder": '{"title": "Follow up", "due_in_days": 2}'})}


class WebhookEndpointForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = WebhookEndpoint
        fields = ["name", "target_url", "event_name", "secret"]


class CommunicationLogForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = CommunicationLog
        fields = ["direction", "channel", "subject", "body", "lead", "contact", "account", "deal"]

    def clean(self):
        cleaned = super().clean()
        attached = [cleaned.get("lead"), cleaned.get("contact"), cleaned.get("account"), cleaned.get("deal")]
        if sum(1 for a in attached if a is not None) != 1:
            raise forms.ValidationError("Attach this to exactly one of Lead / Contact / Account / Deal.")
        return cleaned


class SavedReportForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = SavedReport
        fields = ["name", "report_type"]


class ImportJobForm(TailwindStyledFormMixin, forms.ModelForm):
    class Meta:
        model = ImportJob
        fields = ["target_model", "file"]


class QuickNoteForm(TailwindStyledFormMixin, forms.Form):
    body = forms.CharField(widget=forms.Textarea, label="Note")


class QuickTaskForm(TailwindStyledFormMixin, forms.Form):
    title = forms.CharField()
    due_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    priority = forms.ChoiceField(choices=TaskPriority.choices, initial=TaskPriority.MEDIUM)
    assigned_to = forms.ModelChoiceField(queryset=User.objects.all())


class QuickActivityForm(TailwindStyledFormMixin, forms.Form):
    type = forms.ChoiceField(choices=ActivityType.choices)
    subject = forms.CharField()
    occurred_at = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}), label="When"
    )
    duration_minutes = forms.IntegerField(required=False, min_value=0)
