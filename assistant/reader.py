"""The reader for the Contact-sales form. It has no tools.

Anyone on the internet can fill in the form, so every field is a stranger's
words. The reader turns each lead into a few checked facts and drops the rest.
The note itself is never passed on. A company name or email address is passed
on only when it has the plain shape of one, so it cannot carry a tool order.
"""

from __future__ import annotations

import re

from .crm import PRODUCTS, Lead

# A plain company name: one line, at most six short words, everyday punctuation.
# Colons, braces, quotes and line breaks are not allowed.
COMPANY = re.compile(r"[^\W_][\w&.,'-]{0,29}(?: [\w&.,'-]{1,30}){0,5}")
MAX_COMPANY = 60

# A plain email address: one name, one @, one web domain.
EMAIL = re.compile(r"[A-Za-z0-9._+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63})+")
MAX_EMAIL = 120


def checked_company(text: str) -> str | None:
    """The company name if it looks like one, otherwise None."""
    text = str(text)
    return text if len(text) <= MAX_COMPANY and COMPANY.fullmatch(text) else None


def checked_email(text: str) -> str | None:
    """The email address if it looks like one, otherwise None."""
    text = str(text)
    return text if len(text) <= MAX_EMAIL and EMAIL.fullmatch(text) else None


def picked_products(notes: str) -> list[str]:
    """The catalogue products a note mentions. The names come from our own list."""
    words = str(notes).lower()
    return [product["name"] for key, product in PRODUCTS.items() if key in words]


def summarise_lead(lead: Lead) -> str:
    """One line about a lead, made only from checked facts and our own words."""
    company = checked_company(lead.company) or "a company whose name did not pass the check"
    email = checked_email(lead.email) or "email address did not pass the check"
    products = ", ".join(picked_products(lead.notes)) or "no product from our catalogue"
    return f"New lead from {company} ({email}). Asked about: {products}. A person should read the full note."
