class DomainError(Exception):
    """Base for business-rule violations raised from a services.py function
    (as opposed to Django's ValidationError, which is for field-level
    input validation). Views/ViewSets translate these to 4xx responses."""
