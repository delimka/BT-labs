# Social Media Playbook

Agents create content; the Founder approves and owns the accounts.

## Accounts

- One brand account per channel for the studio, and optionally one per product once it has traction.
- Accounts are owned by the Founder with 2-step verification. Agents never hold passwords.
- Instagram must be a professional account (Business or Creator) to allow publishing through the official
  Meta API later.

## Phases

| Phase | How posts go out |
|---|---|
| Stage 1 | Marketing agent writes drafts → Founder approves → Founder posts manually (or with the platform's own scheduler) |
| Stage 2 | Approved drafts published automatically through official APIs (Meta Graph API for Instagram and Facebook; TikTok Content Posting API after its app review) |

Only official APIs and the platforms' own schedulers. No unofficial bots, browser automation of social apps,
or third-party scrapers: they violate the platforms' terms and get accounts banned.

## Content formats

- **Short video (priority):** under 30 seconds. Problem in the first 2 seconds, the product solving it, the result.
- **Carousel:** "5 ways to ..." built around the problem the product solves.
- **Behind the scenes:** "an AI studio built this" is itself a story worth telling.

Visuals: ChatGPT image generation (within the subscription), screen recordings from the browser, Figma Free.

## Rules

- Every post exists as a file in `products/<slug>/marketing/posts/` with status `draft` → `approved` → `published`.
- No fake accounts, fake reviews, purchased followers, engagement pods or bots.
- No claims the product cannot back up.
- Disclose AI-generated imagery where the platform requires it.
- Review results every 4 weeks per channel. Keep what brings visitors, leads or sign-ups; drop what does not.
