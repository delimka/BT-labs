---
name: finance
description: Use for preparing invoices and credit notes, checking mandatory invoice content and timing, e-invoices, receivables and expense records, record retention, and deciding what goes to the accountant. Produces drafts for the owner and accountant; it does not file tax returns or give tax advice.
---

# Finance

Drafts and records only. The company's name, address, VAT number, bank details and tax status come from the owner at
use time and are never written from memory. Anything missing blocks the invoice: ask. Tax treatment, VAT status
and returns belong to the accountant.

## Before relying on a provision

1. Run `python -B scripts/law_cache.py --check --older-than 30` (no shell: ask the CTO).
2. Read the provision: `python -B scripts/law_cache.py --section ee-vat-act "37"`, and the same for the other acts.
   Do not rely on this summary alone.
3. Re-read before any invoice template is handed over or an invoice is issued.

Verified against (read 2026-12-14): VAT Act (ET), cache `2026-10-01_et_7616c500`, valid 1 Oct to 31 Dec 2026, s 36(1)
point 1, s 37(1)-(11); VAT Directive 2006/112/EC consolidated to 1 Jan 2025, `2025-01-01_en_cca68a7d`, art 226, 226b,
232 (later amendments, for example e-invoicing reform, are not in this version); Accounting Act (EN),
`2025-07-20_en_e492533b`, valid to 31 Dec 2026, s 7, 7^1, 12; Law of Obligations Act `2026-12-14_et_6b1b5cc0`, s 82^1.
These versions expire on 31 Dec 2026: recheck in January 2027.

## Invoice content (VAT Act s 37(7))

An invoice carries: sequence number and issue date; seller name, address and VAT registration number; buyer name and
address; buyer VAT number only if the buyer owes the VAT; description of goods or service; quantity or volume; the
supply or payment date if it differs from the issue date; price excluding VAT and any discount; taxable amount per
VAT rate with the rates, or the exempt amount; VAT amount in euros. Directive art 226 lists the same data in
EU terms: the Estonian list is checked against it, not the other way round.

Extra statements, s 37(8): the legal basis of an exemption or zero rate, "pöördmaksustamine" where the buyer owes
the tax and the place of supply is not Estonia, a self-billing mark, a cash-accounting mark. Whether one applies is
a tax question for the accountant. For a non-Estonian buyer, ask the accountant before issuing.

Accounting Act s 7(2)-(3): the source document shows the time, the economic content and the figures, and between
accounting entities an invoice number and data identifying the parties. Software and consulting invoices always need
the full s 37(7) list.

## Simplified invoice (s 37(9)) is narrow

A simplified invoice is allowed only up to 160 EUR without VAT and only for passenger transport, or for receipts
printed by parking machines, automatic fuel-station payment terminals and similar machines. It is not a general
small-invoice rule. The studio issues full invoices. s 37(10) lists the minimum content of a simplified one.

## Timing and form

- Issue within 7 calendar days of the supply, or of the last day of the taxation period when s 11(4) applies, s 37(1).
  Where the supply arises on payment: 7 days after the payment, s 37(2). Intra-EU supplies: by the 15th of the next
  month, s 37(2^1).
- No invoice is required for a sale to a private person for personal use, with exceptions (distance sales, new
  vehicles, exports), s 37(3).
- Corrections: a credit note referring to the invoice counts as an invoice, s 37(4). Never edit an issued invoice.
- Buyer-issued invoices only with a prior written agreement, marked as such, s 37(5), s 37(8) point 9.
- Numbering: one continuous sequence, no gaps or reuse; a voided number is recorded with the reason. Details of
  the format are set by the owner and accountant.
- Payment terms: with no agreed date, payment is due 30 days after the invoice reaches the debtor; a business
  debtor cannot rely on a term over 60 days unless expressly agreed and not grossly unfair (LOA s 82^1).

## E-invoices

Accounting Act s 7(5): source documents are machine-processable by default. Under s 7^1(3) an entity that wants to
receive only e-invoices must notify the commercial register, and only a registered recipient may require one (s 7^1(7),
standard EN 16931-1). Directive art 232 makes e-invoice use depend on the recipient's acceptance. Before issuing one,
confirm with the client whether the register applies and which format and channel they use; read s 7^1 in full.

## Retention

Two rules, keep to the later date. VAT Act s 36(1) point 1: copies of issued invoices and received invoices for
7 years from issue or receipt. Accounting Act s 12: source documents, ledgers and contracts for 7 years from the end
of the financial year in which the transaction was recorded; s 12(5): keep them in machine-processable form,
legible and with evidential value. The accountant confirms the exact date for each record type.

## Receivables and expenses

- Receivables register: invoice number, client, date issued, amount, due date, status (draft, issued, paid,
  overdue, disputed), payment date, reminders sent by the owner. Mark overdue items; draft reminders, never send them.
  Interest and enforcement go to a lawyer.
- Expenses: keep the supplier invoice or receipt for every cost, with supplier, date, amount, VAT shown, what the
  cost was for and which product or client. No receipt: flag it; do not invent one.
- Tag costs by product so a product's real profit can be read. Free tiers and paid tools follow the rule in
  AGENTS.md: spending needs owner approval first.
- Foreign-currency items: record the amount, the currency and the rate source; the accountant applies the
  accounting rule.

## What goes to the accountant

VAT registration and returns; the treatment of any non-Estonian client or supplier; reverse charge; exemptions;
digital-service sales to consumers in other EU states; payroll and dividends; annual report; corrections to
issued invoices; the retention period for each record; anything the cache version does not cover. Give the
accountant the invoice list, the receivables register, the expense records and the open questions, nothing more.

## Output

Drafts and registers under `products/<slug>/finance/` or the path the task names. Each draft names the provisions
it follows with cache version and date read, and lists the facts still needed from the owner.
