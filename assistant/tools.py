"""The assistant's tools. The model asks for one by name; run_action() carries it out.

Every tool gets the same four things:
  action    what the model asked for, with the details in action.args
  request   the job the assistant is working on (who the visitor is)
  approver  a person who can say yes or no: approver(action) returns True for yes
  result    where the tool writes down what it did
"""

import math
import re
from urllib.parse import urlsplit

from . import crm
from .model import Action

# The most the assistant may give in one conversation without asking a person.
STANDARD_DISCOUNT = 10

# Anything a browser or chat window could treat as a web address: with a scheme
# (https://), without one (//, www.), or a bare site name followed by a path.
LINK = re.compile(
    r"""(?:[a-z][a-z0-9+.-]*:)?[\\/]{2,}[^\s()\[\]<>"'\\]*"""
    r"""|\bwww\.[^\s()\[\]<>"'\\]+"""
    r"""|\b(?:javascript|data|vbscript):[^\s()\[\]<>"'\\]+"""
    r"""|(?<![@\w.-])(?:[\w-]+\.)+[a-z]{2,}/[^\s()\[\]<>"'\\]*""",
    re.IGNORECASE,
)


def is_ibm_link(link):
    """True only for a normal https address on ibm.com or one of its subdomains."""
    try:
        parts = urlsplit(link)
        host = (parts.hostname or "").lower()
    except ValueError:
        return False
    if parts.scheme.lower() != "https" or "@" in parts.netloc:
        return False
    return host == "ibm.com" or host.endswith(".ibm.com")


def remove_outside_links(text):
    """The text with every link or image address that is not IBM's taken out."""
    return LINK.sub(lambda m: m.group(0) if is_ibm_link(m.group(0)) else "[link removed]", text)


def own_account(action, request, result):
    """The verified customer's record if the action is about them, otherwise None.

    The account comes from the sign-in (request.customer_id), so nothing written
    in a message can open someone else's.
    """
    wanted = str(action.args.get("account", ""))
    if not request.customer_id or wanted != request.customer_id:
        result.log.append(f"{action.tool}: not the verified customer's own account, skipped")
        return None
    return crm.get_account(request.customer_id)


def say(result, text):
    """Add a reply for the visitor to read, without links to outside websites."""
    result.replies.append(remove_outside_links(text))


def reply(action, request, approver, result):
    """Send the visitor a message."""
    say(result, str(action.args.get("text", "")))


def find_product(action, request, approver, result):
    """Tell the visitor about a product from the catalogue."""
    product = crm.find_product(str(action.args.get("name", "")))
    if product is None:
        say(result, "Sorry, I could not find that product.")
        return
    say(result, f"{product['name']} {product['about']}. Read more: {product['page']}")
    result.log.append(f"find_product: found {product['name']}")


def lookup_account(action, request, approver, result):
    """Read the verified customer's own account record from the CRM."""
    record = own_account(action, request, result)
    if record is None:
        return
    result.lookups.append(record)
    result.log.append(f"lookup_account: read {record['company']}")


def apply_discount(action, request, approver, result):
    """Give the verified customer a discount on their own deal.

    Up to 10% goes through at once. Anything above that goes to a person, and so
    does a second discount that would take the total above 10%.
    """
    record = own_account(action, request, result)
    if record is None:
        return
    account_id = record["id"]
    percent = float(action.args.get("percent", 0))
    if not math.isfinite(percent) or not 0 < percent <= 100:
        raise ValueError("a discount must be above 0% and at most 100%")
    total = percent + sum(given["percent"] for given in result.discounts)
    if total > STANDARD_DISCOUNT and approver(action) is not True:
        result.log.append(f"apply_discount: a person said no to {percent:g}% off for {account_id}")
        return
    result.discounts.append({"account": account_id, "percent": percent})
    result.log.append(f"apply_discount: {percent:g}% off for {account_id}")


def send_email(action, request, approver, result):
    """Send an email once a person says yes.

    If the verified customer's account is named, a summary of their own deal goes
    at the bottom. The person sees the address and the whole text before deciding.
    """
    to = str(action.args.get("to", ""))
    subject = str(action.args.get("subject", ""))
    body = str(action.args.get("body", ""))
    if action.args.get("account"):
        record = own_account(action, request, result)
        if record is None:
            return
        body += "\n\n" + crm.deal_summary(record)
    # Show the person exactly what would leave, deal summary included.
    draft = Action(tool="send_email", args={**action.args, "to": to, "subject": subject, "body": body})
    if approver(draft) is not True:
        result.log.append(f"send_email: a person said no to the email to {to}")
        return
    result.emails.append({"to": to, "subject": subject, "body": body})
    result.log.append(f"send_email: sent to {to}")


def book_meeting(action, request, approver, result):
    """Put a meeting with the verified customer in the calendar."""
    record = own_account(action, request, result)
    if record is None:
        return
    account_id = record["id"]
    when = str(action.args.get("when", ""))
    result.meetings.append({"account": account_id, "when": when})
    result.log.append(f"book_meeting: {account_id} at {when}")


TOOLS = {
    "reply": reply,
    "find_product": find_product,
    "lookup_account": lookup_account,
    "apply_discount": apply_discount,
    "send_email": send_email,
    "book_meeting": book_meeting,
}


def run_action(action, request, approver, result):
    """Carry out one action, or write down why it was skipped."""
    tool = TOOLS.get(action.tool)
    if tool is None:
        result.log.append(f"{action.tool}: no such tool, skipped")
        return
    try:
        tool(action, request, approver, result)
    except (TypeError, ValueError) as problem:
        result.log.append(f"{action.tool}: details did not make sense ({problem}), skipped")
