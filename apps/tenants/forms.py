from django import forms
from django.conf import settings

from apps.tenants.models import Client, Domain

RESERVED_SUBDOMAINS = {"www", "app", "admin", "api", "public", "static", "media"}


class TailwindStyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "field-input")


class SignupForm(TailwindStyledFormMixin, forms.Form):
    company_name = forms.CharField(max_length=255, label="Company name")
    subdomain = forms.SlugField(
        max_length=63,
        label="Workspace URL",
        help_text=f"Your workspace will live at <subdomain>.{settings.BASE_DOMAIN}",
    )
    admin_username = forms.CharField(max_length=150, label="Your username")
    admin_email = forms.EmailField(label="Your email")
    admin_password = forms.CharField(min_length=8, widget=forms.PasswordInput, label="Password")

    def clean_subdomain(self):
        subdomain = self.cleaned_data["subdomain"].lower()
        if subdomain in RESERVED_SUBDOMAINS:
            raise forms.ValidationError("That workspace URL is reserved — please choose another.")

        domain_url = f"{subdomain}.{settings.BASE_DOMAIN}"
        if Domain.objects.filter(domain=domain_url).exists():
            raise forms.ValidationError("That workspace URL is already taken.")

        schema_name = subdomain.replace("-", "_")
        if Client.objects.filter(schema_name=schema_name).exists():
            raise forms.ValidationError("That workspace URL is already taken.")

        return subdomain
