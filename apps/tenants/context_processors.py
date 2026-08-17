from django.conf import settings


def base_domain(request):
    """Exposes BASE_DOMAIN + the current port to every template, so pages
    like the tenant login screen can link back to the public signup page
    (a different hostname) without hardcoding it."""
    host = request.get_host()
    port_suffix = f":{host.split(':', 1)[1]}" if ":" in host else ""
    return {"base_domain": settings.BASE_DOMAIN, "base_domain_port_suffix": port_suffix}
