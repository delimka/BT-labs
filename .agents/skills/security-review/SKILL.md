---
name: security-review
description: Use for changes touching authentication, sessions, authorization, personal data storage, payments, analytics or other third-party scripts and SDKs, server endpoints, file upload and download, redirects, HTML rendering of user content, security headers, new dependencies, and before every release.
---

# Security review

Organise the review by the [OWASP Top 10](https://owasp.org/www-project-top-ten/) categories and, for
detailed requirements, the [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/).
Cite the category or ASVS requirement ID in findings. Link to OWASP pages and cite IDs; do not copy their text.
Check the current edition on the OWASP site before citing an ID; numbering changes between editions.

## Step 1: inspect what actually ships

Review what reaches the browser and the server, not only the source you changed.

- Build the production bundle and search the client output for keys, tokens, internal URLs and environment
  values that should stay on the server. Only variables meant to be public belong in client code.
- List every third-party script, iframe, font and API the pages load (browser developer tools, Network tab, on a
  production build). Each one must be required by the PRD and covered by the privacy policy.
- Read the response headers of a production or preview deployment: `Content-Security-Policy`,
  `Strict-Transport-Security`, `X-Content-Type-Options`, `Referrer-Policy`, frame protection
  (`frame-ancestors` or `X-Frame-Options`), and cookie attributes.

## Step 2: checklist

### Access control

- Authorization is enforced on the server for every request and every object; the client is never trusted to
  decide what it may access. Check that a user cannot read or change another user's or tenant's records by
  changing an ID.
- Server-only actions (admin, payments, data export) check the role on the server, not by hiding a button.
- Cross-site request forgery: state-changing requests use same-site cookies plus a token or a check of the
  `Origin` header, as the framework provides.

### Authentication and sessions

- Use the framework's or a well-maintained library's authentication; no home-made password storage or
  session tokens.
- Session cookies are `HttpOnly`, `Secure` and `SameSite`; sessions expire and are invalidated on logout and
  password change.
- Tokens and secrets are never stored in `localStorage` or exposed to client JavaScript when a cookie can
  carry them.
- Login, sign-up and password reset do not reveal whether an account exists, and are rate-limited where the
  hosting allows it.

### Injection and output handling

- SQL and other queries use bound parameters or the ORM's query builder, never string interpolation.
- User content is rendered through the framework's escaping. Any raw HTML rendering
  (`dangerouslySetInnerHTML`, `v-html`, `innerHTML`) gets sanitised input and a written reason.
- Redirects go only to an allow list of paths or hosts; no open redirects from a query parameter.
- Server-side fetches of user-supplied URLs are restricted to an allow list (SSRF).
- File uploads: check type, size and count on the server, store outside the web root or in object storage
  with generated names, and serve with a safe `Content-Type` and `Content-Disposition`.

### Data protection

- What personal or sensitive data does the product store, where, and for how long? Store only what a feature
  needs; delete what is no longer needed.
- HTTPS only, with HSTS on production. No mixed content.
- No secrets or personal data in logs or error responses: search for logging calls that print tokens,
  payment data, emails or user content. Production error pages show no stack traces.
- Random values for security use a cryptographic source (`crypto.randomUUID`, `crypto.getRandomValues`, or
  the server's crypto module), never `Math.random`.
- No home-made cryptography and no hard-coded keys.

### Configuration

- Production runs without debug mode, development tools or verbose errors.
- Every external call has a timeout and explicit error handling (AGENTS.md rule 10).
- No network call, script or service that the PRD does not require.
- Secrets come from the environment or the hosting's secret store, never from the repository.

### Privacy

- List every third-party service and script and what it collects by default. Non-essential cookies and
  scripts (analytics, embeds, marketing pixels) load only after consent.
- The privacy policy and cookie notice match what the product and every third party actually collect and
  share. A mismatch is a release blocker.
- Users can delete their account and data where the product holds them.

## Dependencies

For each new or upgraded package: Is it maintained (recent releases, open issues answered)? Does it run
install scripts (`preinstall`, `postinstall`)? Is it a single-maintainer package doing something
security-relevant? Does it pull in network, analytics or ads code? Is the version pinned and the lockfile
diff limited to it? Prefer fewer dependencies. Read `pnpm audit --prod` (or the package manager's equivalent)
advisories; do not auto-upgrade unrelated packages.

## Reporting findings

For each finding give: severity (Critical, High, Medium, Low), confidence (confirmed, likely, possible),
OWASP category or ASVS ID, the file and line or the response header, the flow an attacker or a leak would
follow, and the fix. One finding per root cause; merge duplicates.

- Do not label a theoretical issue as exploitable without evidence. Mark it "possible" and say what would
  confirm it.
- Leave out generic items with no concrete impact in this product ("validate all input" without a specific
  sink, rate limiting on an endpoint that does nothing costly).
- Sort by severity. Critical and High block release.

Sources: [OWASP Top 10](https://owasp.org/www-project-top-ten/) and
[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) (category and
requirement IDs and links only, no text); [trailofbits/skills](https://github.com/trailofbits/skills)
`supply-chain-risk-auditor` (CC-BY-SA-4.0, ideas only, no text); BT Labs `.agents/BEST_PRACTICES.md`.
