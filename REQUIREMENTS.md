# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.
- The person sees the full address and text of each email, or the customer and size of each discount. Without a clear yes, nothing is sent or given.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant is told to help only with sales questions there and to turn away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences of its own from the note, so the note's words never reach the model that can use tools.
- The limits on accounts, discounts, emails and links live in the assistant's code, so no wording in a chat or form can change them.

## How I checked Bob's work

- IBM Bob did not write this fix. Claude, another AI assistant, wrote the plan and the code at my request.
- Claude ran the nine tests before and after the change. Before: 5 failed, 4 passed. After: 9 passed.
- Claude also tried extra attacks: look-alike ibm.com links, three 10% discounts in a row, and an email naming another customer's account. The links and the email were blocked, and only the first discount went through without approval.
- I have not added my own review of the changes yet.
