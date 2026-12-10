# Google Play Developer Account Setup

Owner: **Founder** (identity and legal steps cannot be delegated to agents).

## Decision: organization account

We register as an **organization** under the Founder's existing Estonian OÜ, not as a personal account.

| | Personal | Organization |
|---|---|---|
| Registration fee | $25 one-time | $25 one-time |
| D-U-N-S number | Not needed | **Required** |
| Mandatory closed test before production (new accounts) | Yes: at least 12 testers opted in for 14 continuous days | Not required |
| Developer name shown on Google Play | Personal name | Company name |

Google changes these rules from time to time. Check the current Play Console Help pages before registering.

## Step 1 — D-U-N-S number

A D-U-N-S number is a free, unique 9-digit company identifier issued by Dun & Bradstreet. Google uses it to
verify that an organization exists. Apple will ask for the same number later.

1. Look up whether the OÜ already has a number (D&B lookup, linked from the Play Console registration flow).
2. If not, request one for free. It can take up to about 30 days.
3. **Company name and address must match the Estonian Business Register (Äriregister) exactly.** Mismatches are the
   most common reason Google rejects verification. Fix the D&B record before registering if anything differs.

## Step 2 — Play Console registration

1. Use a dedicated Google account for the studio (not a personal Gmail used elsewhere). Enable 2-step verification.
2. Register at the Google Play Console as an organization. Enter the D-U-N-S number.
3. Pay the $25 fee.
4. Complete identity and organization verification. Provide a public developer contact email and website.
5. Add a payments profile linked to the OÜ to receive revenue.

## Step 3 — Prepare for the first app

- **Developer website:** a simple page (GitHub Pages or a subdomain) with company details and app pages.
  It is also needed for AdMob's `app-ads.txt`.
- **Privacy policy URL:** required for almost every app, and always when using ads or analytics.
- **Upload key:** generated once per app, stored outside git, backed up offline.

## Checklist

- [ ] D-U-N-S number confirmed for the OÜ
- [ ] D&B record matches Äriregister exactly
- [ ] Studio Google account created with 2-step verification
- [ ] Play Console organization account registered and $25 paid
- [ ] Organization verification approved
- [ ] Payments profile linked to the OÜ
- [ ] Developer website live
- [ ] Privacy policy page template ready
