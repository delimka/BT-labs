---
name: legal
description: Use for privacy policies, cookie and consent work, reviewing service contracts or statements of work, consumer distance contracts and withdrawal, GDPR processor agreements, checking the legal basis of a sales message, environmental or other marketing claims, and licence audits before a release. Produces drafts for the owner; it is not legal advice.
---

# Legal

Every output is a draft for the owner's approval. Company name, registry code, address, VAT number, contact email,
controller and jurisdiction come from the owner at use time. A missing mandatory fact blocks publication or sending:
ask for it, never write a placeholder or guess.

## Before relying on a provision

1. Run `python -B scripts/law_cache.py --check --older-than 30` (no shell: ask the CTO). Stale or changed entries
   must be refreshed first.
2. Read the provision itself: `python -B scripts/law_cache.py --section <id> "<provision>"`. Never answer from memory
   or from an earlier summary, including any local source index. The source list is `scripts/legal-sources.json`.
3. Cite act, section, cache version and the date read. Before any document is sent or published, run `--check`
   again and re-read the provisions it relies on.
4. Several acts in the cache end on 2026-12-31 (LOA, Accounting Act, VAT Act). Recheck in January 2027.

Verified against (read 2026-12-14 and 2026-12-15): LOA `2026-12-14_et_6b1b5cc0` (s 52-56^4, s 106, s 645(3));
CPA `2026-12-14_et_79cddb9e`; ECA `2026-12-14_et_fdcc1e72`; ISSA `2026-08-18_et_2a216264`; PDPA
`2026-10-01_et_1dd1759f`; Copyright Act `2025-10-01_et_55ec9dda`; GDPR `2016-05-04_en_a681ff22`; ePrivacy Directive
`2009-12-19_en_c2924162`; Commission Decision 2011/833 `2011-12-14_en_2d5bc877`.
Not verified: current guidance of the Data Protection Inspectorate (AKI); the EUR-Lex legal notice; CPA s 16 beyond
point 4^2; texts in force from 2027-01-01. Treat statements on these as unverified.

## What needs a licensed lawyer or accountant

Company formation; tax treatment; liability caps and penalty clauses; contract disputes; whether the studio's own web
shop sells to consumers directly; whether a named business address is natural-person data; cross-border sales;
anything where two readings of the text are possible. Say so in the draft instead of choosing.

## Privacy policy

Build it from a data map, not from a template. Map from the PRD, the code and the list of third-party services:
which personal data, who collects it, why, legal basis, recipients (hosting, email, payment, analytics), storage
period, transfers outside the EEA.
- GDPR art 13(1)-(2) lists the content when data comes from the person; art 14 when it does not (outreach lists).
  Art 6 gives the legal basis: consent (6(1)(a)), contract (6(1)(b)), legitimate interests (6(1)(f)).
- Art 30 record of processing: assume it is required, because the exemption in art 30(5) fails for non-occasional
  processing. A lawyer confirms.
- Consent as a basis for a service offered directly to a child needs the child to be 13 or older in Estonia (PDPA
  s 8). Under 13: the legal representative.
- State only what the data map shows. Do not describe a practice the product does not have.

## Cookies and consent

List every cookie, local-storage entry and third-party script the production build sets or loads (browser developer
tools, Network and Application tabs). ePrivacy Directive art 5(3): storing or reading information on the user's
device needs consent unless it is strictly necessary for a service the user asked for. Non-essential items stay
off until consent. Consent must be as easy to withdraw as to give (GDPR art 7(3)); no pre-ticked boxes; refusal as
prominent as acceptance. Any new script needs the privacy policy and the list updated in the same change.

## Service contract review

Check parties, scope and acceptance, payment terms, liability, termination, data protection, intellectual property.
- Which contract type. A development project with a promised result is usually a contract for work (LOA s 635 ff:
  handover s 636, fee due on completion s 637(3), acceptance s 638, conformity s 641, a business client must
  inspect and report defects promptly s 643-644). Advice or ongoing support is a mandate (LOA s 619 ff: diligence,
  not result, s 620; confidentiality s 625; handing over what was created s 626; either party may terminate an
  open-ended mandate s 630). The choice is a legal judgement for the contract; flag it, do not decide silently.
- Liability limits. LOA s 106(1) allows agreeing to limit or exclude liability in advance. s 106(2) makes void an
  agreement that excludes or limits liability for intentional breach, or that unreasonably excludes or limits it.
  A cap therefore needs a lawyer; for work contracts also check s 645(3) (no reliance on a limit if the defect was
  known or should have been).
- Payment. Without an agreed date, payment is due 30 days after the invoice reaches the debtor (s 82^1(1)); a
  business debtor cannot rely on a term over 60 days unless expressly agreed and not grossly unfair (s 82^1(2)).
- Consumer or business. A consumer is a natural person acting outside trade or profession (CPA s 2(1)). Consumer
  contracts carry mandatory rules the parties cannot waive (for example LOA s 99(4)); a business-to-business
  template must not be reused for consumers.
- Mandatory invoice data is confirmed with the finance skill's sources.

## Distance contracts and withdrawal

Applies to trader-to-consumer contracts only (LOA s 52(1)), not to business-to-business. A sale made through a
marketplace or app store may leave the platform as the trader; a direct web shop leaves the studio as the trader.
- Pre-contract information: LOA s 54(1) (identity, price with taxes, main features, withdrawal conditions and form,
  point 13^1 where the withdrawal button is). The trader must prove it was given (s 54(10)). Confirm the contract
  on a durable medium by the time delivery or service starts (s 55(1)).
- Withdrawal: 14 days without reason (s 56(1)); for services from conclusion (s 56(1^2)). If the s 54(1) point 12
  information was not given, the period ends 12 months after the normal period (s 56(1^6)).
- Exceptions: a fully performed service, or paid digital content already supplied, only if the consumer expressly
  agreed beforehand and acknowledged losing the right (s 53(4) points 1 and 7^1). Keep the proof.
- Withdrawal button, in force since 1 September 2026 (s 56^4): for contracts concluded through an online interface,
  a prominent function labelled "Taganen lepingust" (or similarly clear), reachable during the whole period, then a
  confirmation step, then an immediate confirmation on a durable medium. Read the section in full before
  building or reviewing it.
- Unordered goods or services create no claim against a consumer (s 99(1)).

## GDPR processor agreement

Where the studio handles a client's personal data on the client's behalf, a written contract (electronic form
allowed, art 28(9)) is required. It must set subject matter, duration, nature, purpose, data types and categories of
people, and the art 28(3)(a)-(h) duties: documented instructions, staff confidentiality, art 32 security,
sub-processor conditions, help with data-subject requests and with arts 32-36, deletion or return at the end,
information and audits. Decide first who is controller and who is processor; the role follows the facts, not the
label. Sub-processors (hosting, email) are listed by name.

## Direct-marketing basis check (for sales)

Before sales may contact anyone, the basis must be written down for the lead. Rule in the sales skill; Electronic
Communications Act s 103^1: consent for natural persons; opt-out model for legal persons; an existing-customer
exception; a ban if the sender is unidentifiable, no refusal route is given, or the person already refused. The burden of proving consent
lies on the person for whom the marketing is done (s 103^1(5)). Treat named personal work addresses as natural-person
data until a lawyer says otherwise. The 2015 AKI guide predates the GDPR: history only.

## Public text

- Environmental claims. Consumer Protection Act s 16(8) point 4^1 bans generic claims ("green", "eco-friendly")
  without recognised excellent environmental performance; point 4^2 bans claims about a whole product or business
  that concern only a part. Applies from 27 September 2026.
- Claims about the product need a source. Ordinary advertising exaggeration is not caught (s 15(4)), but false
  statements about features, price, identity or endorsements are misleading (s 16(2), s 16(8) point 4).
- Services need the final price or the calculation basis (s 8(1)). Commercial messages must be recognisable and
  identify the sender (Information Society Services Act s 5(2)). Do not use other brands or logos to imply
  endorsement; comparisons must be provable.
- Direct appeals to children to buy are banned (s 18(4) point 5).

## Licence audit before release

List every package, font, icon, image and sound, with licence, version, source URL and where it is used (from the
lockfile and the asset folders). Flag: copyleft (GPL, AGPL, LGPL link terms), missing licence, non-commercial or
no-derivatives terms, attribution not yet shown in the app or notices file. Read the licence text itself, not the
registry badge. A package without a licence is not usable. Record the result in the release checklist; the legal
effect of a mixed or unclear licence goes to a lawyer.

## Output

Write drafts under `products/<slug>/legal/`. Each finding: the risk, the source (act, section, cache version, date
read), severity, and what would remove it. Mark every statement not verified verbatim as unverified.
