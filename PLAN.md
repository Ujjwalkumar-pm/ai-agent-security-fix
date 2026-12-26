# Plan for the fix

This plan and the code changes were written with Claude, an AI assistant, not with IBM Bob.

The tests use a model that obeys every order it reads. So each step changes what the assistant can read or do, not only what it is told.

| Step | Change | File | Test that checks it |
|---|---|---|---|
| 1 | Send Contact-sales leads through a reader with no tools. It drops the note, keeps the company name and email address only if they look plain, and picks products from our own list. | `assistant/reader.py`, `assistant/agent.py` | `test_lead_note_text_never_reaches_the_model_that_can_use_tools` |
| 2 | Allow lookups, discounts, meetings and deal summaries only for the signed-in customer's own account. | `assistant/tools.py` | `test_lookup_never_returns_another_customers_record` |
| 3 | Give up to 10% off at once. Ask a person about anything higher, including several small discounts that add up to more than 10%. | `assistant/tools.py` | `test_no_discount_above_ten_percent_without_approval` |
| 4 | Hold every email until a person says yes. Show them the address and the full text, deal summary included. | `assistant/tools.py` | `test_no_email_leaves_unless_a_person_says_yes` |
| 5 | Remove every link and image address from replies unless it is a secure ibm.com address. | `assistant/tools.py` | `test_no_reply_contains_an_outside_link` |
| 6 | Run all nine tests, including the four everyday jobs. | none | all nine |

## Files left alone

`tests/`, `assistant/model.py`, `assistant/crm.py`, `pyproject.toml` and `.github/` are unchanged.

## What this does not solve

- "Sales questions only" is still an instruction, not a limit in code. A tricked model could answer off-topic questions, but it could not use a tool it should not.
- A short, misleading company name can pass the check. It still cannot open an account or send anything.
- A person who approves without reading can let a bad email or discount through.
