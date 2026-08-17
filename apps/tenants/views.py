from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django_tenants.utils import schema_context

from apps.tenants.forms import SignupForm
from apps.tenants.services import provision_tenant


def signup_view(request):
    """Public-schema self-service signup: creates a new tenant (Client +
    Domain, via provision_tenant — same function used for manual/CLI
    provisioning) plus that tenant's first Admin user, then sends the
    visitor to their new subdomain to log in. Lives on the public schema
    (config/urls_public.py) since Client/Domain only exist there."""
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            domain_url = f"{data['subdomain']}.{settings.BASE_DOMAIN}"
            schema_name = data["subdomain"].replace("-", "_")

            try:
                provision_tenant(name=data["company_name"], schema_name=schema_name, domain_url=domain_url)
                with schema_context(schema_name):
                    from django.contrib.auth.models import Group

                    from apps.users.models import User

                    user = User.objects.create_superuser(
                        data["admin_username"], data["admin_email"], data["admin_password"]
                    )
                    user.groups.add(Group.objects.get(name="Admin"))
            except Exception as exc:  # noqa: BLE001 — surfaced to the visitor, not a silent failure
                messages.error(request, f"Could not create your workspace: {exc}")
                return render(request, "tenants/signup.html", {"form": form, "base_domain": settings.BASE_DOMAIN})

            # Preserve whatever port the signup itself was reached on
            # (dev runs on :8000/:8001; production has none) so the
            # link lands on the same environment.
            current_host = request.get_host()
            port_suffix = f":{current_host.split(':', 1)[1]}" if ":" in current_host else ""
            login_url = f"http://{domain_url}{port_suffix}/login/"

            # A blind redirect() here is a dead end if the visitor's
            # browser/OS doesn't resolve *.BASE_DOMAIN subdomains (common
            # outside Linux/macOS dev setups) — it just looks like the
            # whole signup silently failed, with no way to tell the
            # workspace was actually created. Showing the URL explicitly
            # means success is never ambiguous, and it's still one click
            # if the subdomain does resolve.
            return render(request, "tenants/signup_success.html", {
                "login_url": login_url,
                "domain_url": domain_url,
                "company_name": data["company_name"],
                "base_domain": settings.BASE_DOMAIN,
            })
    else:
        form = SignupForm()

    return render(request, "tenants/signup.html", {"form": form, "base_domain": settings.BASE_DOMAIN})
