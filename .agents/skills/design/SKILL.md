---
name: design
description: Use when designing pages, landing pages, design tokens or brand assets (logo, favicon, social preview images) for a web application or website, when implementing a designed UI, and when reviewing an implemented UI from browser screenshots. Covers token layout, web layout conventions, the page design process and deliverables, SVG to PNG export and the screenshot review matrix.
---

# Design for web applications

Design serves the PRD's main journey. Do the least design work that makes the first use obvious. Accessibility
checks (names, keyboard, focus, contrast, zoom, reduced motion) live in the `accessibility` skill; follow it,
do not repeat it here.

## Tokens

- One theme source (CSS custom properties, or the theme file of the product's styling system) holds every
  colour, size and spacing value. Components use tokens; no raw hex values or magic numbers in components.
- Name colours by role, not by look: `background`, `surface`, `text`, `textMuted`, `primary`, `onPrimary`,
  `border`, `danger`, `dangerContainer`. Every colour has an explicit light and dark value when the product
  has a dark theme. Pair each fill with its `on*` text colour and never put text on a fill that has no declared
  pair.
- Dark theme is designed, not inverted: dark surfaces are near-black with a slight tint, accents are lighter
  tones, and no pure white text on pure black. Re-check contrast for every pair in both themes
  (`accessibility` skill).
- Spacing: a 4 px base scale with named steps (`xs 4`, `sm 8`, `md 16`, `lg 24`, `xl 32`, `xxl 48`). Use `gap`
  in flex and grid layouts instead of margins between siblings.
- Type: 5 or 6 named styles (title, heading, body, bodyStrong, label, caption), in `rem` so they follow the
  user's font size, each with an explicit line height. Body text stays comfortably readable; limit line length
  for long text.
- Font: the system font stack unless the product needs a brand face. Any other font needs a licence that allows
  web use, recorded in `design/assets.md`, and as few weights as the design needs.
- Shape: a small set of radii (for example 4, 8, 16 and full pill), not one per component.
- Breakpoints: a few named widths where the layout actually changes; design the narrowest layout first.
- Motion: three durations are enough (about 150, 250 and 400 ms), fades before movement, honour reduced
  motion (`accessibility` skill).
- Extract a shared component only after its second use. Until then keep it local to the page.
- Handing tokens over: `design/tokens.md` ends with a code block (CSS custom properties or the theme file) the
  developer can paste in. The developer keeps the file in sync; a token changed in code is a token changed in
  `tokens.md`.

## Web conventions

- Browser back, forward, reload and deep links work on every view; state the user would share or bookmark
  lives in the URL.
- Navigation uses real links. A header with the product name and at most a handful of top-level destinations;
  on narrow screens collapse them into a menu button with an accessible name.
- Layout works from a narrow phone width to a wide desktop. Cap reading width on wide screens; use two columns
  only where the PRD's content needs them.
- Dialogs for decisions only, with a clear verb on the confirming button ("Delete note", not "OK"). Use inline
  or toast messages for brief confirmations and undo, not for errors the user must act on.
- Buttons: one primary action per view, secondary actions visually quieter. Destructive actions need
  confirmation or undo.
- Forms: one column, labels above fields, inline validation after the field is left, an error summary on
  submit, and the browser's native input types (`email`, `tel`, `date`) where they fit.
- Icons: one open-licence icon set, never mixed sets, no emoji icons. Every icon-only control has an accessible
  name (`accessibility` skill). Record the icon set and licence in `assets.md`.
- Colour: one primary hue plus neutrals; status colours (danger, done, warning) always come with a word or
  icon.
- Copy is part of the design: buttons are verbs, empty states say what to do next, errors say what happened and
  how to fix it. No filler text (AGENTS.md rule 11).
- Plan for text growth: translations are often longer than English; measure with the real Estonian and Russian
  strings. Allow wrapping, put no fixed widths on labels, and avoid layouts that rely on a one-line title.

## Landing pages

- One page, one audience, one call to action. The first view says what the product or service does, for whom,
  and what to do next.
- Proof the studio can back up (real screenshots, real client results with permission); no invented numbers,
  logos of clients the studio does not have, or testimonials that do not exist.
- The page is fast and accessible like any other page; no heavy animation or video in the first view without a
  measured reason (`performance` skill).

## Page design process

1. **Brief.** Read the PRD. Write down in two lines who the user is, the one main journey, and what the product
   must not do. If the PRD leaves this open, stop and ask the CTO.
2. **Direction.** Pick one visual idea (calm utility, playful, dense data) and one distinctive element (an
   accent colour, a typeface, a shape). Keep everything else restrained. Check that it differs from the
   competitors the researcher listed, and that it does not borrow another company's look or logo colours.
3. **Tokens.** Draft `design/tokens.md`, then check every colour pair for contrast in each theme.
4. **Pages.** List the pages and views from the journey, then wireframe each one in text or simple SVG. Name
   the primary action first; everything else is subordinate.
5. **States.** For each view write the default, empty, loading and error states, and what changes at the
   narrowest width, at 200% zoom and with long strings.
6. **Review the plan** against the PRD before any build: every PRD requirement maps to a view, every view to a
   requirement.
7. **Build, then review** the implemented UI (see below) and file defects in the task handoff.

Deliverables, in `products/<slug>/design/`:

- `screens.md`: for each page or view its purpose, content, primary action, empty, loading and error states,
  the navigation in and out, and the focus order and accessible names of the main controls.
- `tokens.md`: colour table with contrast ratios, type table, spacing, radius, breakpoints, motion, and the
  code block for the theme. State how each ratio was computed.
- `assets.md`: every font, icon set and image with its source URL and licence. Nothing without a licence that
  allows commercial use.
- Logo, favicon and social preview image sources (SVG) and the exported PNGs, kept in the design folder until
  Founder approval.

## Brand assets

- Logo and favicon: one simple shape with strong contrast that still reads at favicon size. No fine detail, no
  photograph. Provide an SVG favicon and the PNG and touch-icon sizes the product's framework documents;
  check it on light and dark browser tabs.
- Social preview images (Open Graph and similar): check the current recommended size on the platforms the
  launch plan uses before exporting. Factual text only, large and legible at thumbnail size.
- Public content: Founder approval (gate G4) before use. Banned in any public graphic: "best", "#1", rankings,
  awards, invented statistics, other brands' logos, and any claim the product cannot back up.

## SVG to PNG export (free, no new dependency)

Google Chrome renders SVG to PNG with alpha. Verified on 2026-12-10 on the studio machine: the result was a
512 x 512 PNG, colour type 6 (RGBA).

1. Draw the artwork as an SVG whose `viewBox` equals the target size (for example `0 0 512 512`).
2. Wrap it in an HTML page with a transparent background, otherwise the PNG has no alpha (colour type 2):

   ```html
   <!doctype html><html><head><style>html,body{margin:0;background:transparent}svg{display:block}</style></head>
   <body><!-- inline the SVG here, width and height equal to the window size --></body></html>
   ```

3. Render, with absolute paths:

   ```sh
   "C:/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --hide-scrollbars --default-background-color=00000000 --window-size=512,512 --screenshot=<abs path>.png file:///<abs path>.html
   ```

   Set `--window-size` to the target size.
4. Verify: open the PNG, check its pixel size and, where transparency is needed, the colour type (6). Images
   that must be opaque (most social previews) are exported on an opaque background. Keep fonts used in the SVG
   installed or converted to paths, and recorded in `assets.md`.

If Chrome is missing, Edge accepts the same flags. Do not add `sharp` or another image package to a product for
this; AGENTS.md rule 9 applies. Never use online converters for unreleased artwork.

## Reviewing an implemented UI

Input: the task's commit running locally or on a preview deployment, and `design/screens.md` and `tokens.md`.
Capture with the project's browser test runner if it has one, or with headless Chrome
(`--screenshot` and `--window-size` as above, pointed at the page URL), and read the images.

Run this matrix on every page, and record which cells you did not cover:

| Condition | How |
|---|---|
| Light and dark | Operating system or DevTools `prefers-color-scheme` emulation, if the product has a dark theme |
| Widths | The narrowest supported width, a tablet width and a wide desktop width |
| 200% zoom | Browser zoom |
| Long strings | Estonian and Russian (or the longest locale shipped); if none shipped, a title and a button label stretched by 40% in a test build |
| Empty, loading, error, full list | Data setup or test hooks as the page needs them |
| Keyboard focus | Tab through the page; focus visible on every control |

For each page check:

1. Layout matches `screens.md`: content, order, primary action visually dominant, every state exists.
2. Tokens: colours, type styles, spacing and radii come from the theme; no off-scale values.
3. Nothing is clipped, overlapped or scrolls horizontally at the narrowest width and at 200% zoom; long strings
   wrap.
4. Dark theme: no unreadable text, no leftover light surfaces, status colours still distinguishable by word
   or icon.
5. Copy: no placeholder or fake text, buttons are verbs, errors explain the fix.
6. Accessibility items that can be seen in a screenshot, then hand over to the `accessibility` skill's manual
   keyboard and screen reader steps.

File findings in the task handoff, one line each: `page: what is wrong, condition (for example dark, 320 px),
severity, fix`. Severity: blocker (a main journey cannot be completed or text is unreadable), major (a state
or condition is broken or off-design), minor (spacing, polish). End with a verdict and the matrix cells not
covered. Do not edit code; describe the change for the developer.

## Sources

Adapted in our own words from [anthropics/skills](https://github.com/anthropics/skills) `frontend-design`
(Apache-2.0; process and direction; reference copy in `.agents/vendor/anthropic-skills/`) and
[expo/skills](https://github.com/expo/skills) `expo-design-system` and `expo-native-ui` (MIT; token layout,
spacing scale, extraction rule) and [hamen/material-3-skill](https://github.com/hamen/material-3-skill) (MIT;
colour role names); the last two are no longer vendored. Research:
`docs/research/2026-12-10-design-skill-sources.md`.
