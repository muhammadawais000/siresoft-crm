from apps.accounts_contacts.models import Account
from apps.deals.models import Deal
from apps.skeletons.catalog_billing.models import Product, Quote, QuoteLineItem, QuoteStatus
from apps.users.models import User


def create_quote(*, account: Account, actor: User, deal: Deal | None = None, **fields) -> Quote:
    return Quote.objects.create(account=account, deal=deal, owner=actor, created_by=actor, **fields)


def add_line_item(quote: Quote, product: Product, quantity: int = 1) -> QuoteLineItem:
    return QuoteLineItem.objects.create(
        quote=quote, product=product, quantity=quantity, unit_price=product.unit_price
    )


def send_quote(quote: Quote) -> None:
    quote.status = QuoteStatus.SENT
    quote.save(update_fields=["status"])


def accept_quote(quote: Quote) -> None:
    quote.status = QuoteStatus.ACCEPTED
    quote.save(update_fields=["status"])


def reject_quote(quote: Quote) -> None:
    quote.status = QuoteStatus.REJECTED
    quote.save(update_fields=["status"])
