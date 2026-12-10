---
name: design
description: Use when designing screens, design tokens, app icons or Google Play graphics for an Android app built with React Native and Expo, when implementing a designed UI, and when reviewing an implemented UI from emulator screenshots. Covers token layout, Material 3 conventions, the screen design process and deliverables, adaptive and themed icon specs, SVG to PNG export, Play graphics rules and the screenshot review matrix.
---

# Design for Android apps

Design serves the PRD's main journey. Do the least design work that makes the first use obvious. Accessibility
checks (labels, touch targets, contrast, font scale, reduced motion) live in the `accessibility` skill; follow
it, do not repeat it here. Store listing sizes and release steps live in `store-release`.

Facts below were checked on 2026-12-10 against the official pages listed under Sources. Material 3 numbers can
change; re-check them on the official page before relying on one for a release.

## Tokens

- One theme module (`src/ui/theme.ts` or `src/theme/`) holds every colour, size and spacing value. Screens
  import tokens; no raw hex values or magic numbers in components.
- Name colours by role, not by look: `background`, `surface`, `text`, `textMuted`, `primary`, `onPrimary`,
  `border`, `divider`, `danger`, `dangerContainer`. Every colour has an explicit light and dark value. Pair each
  fill with its `on*` text colour and never put text on a fill that has no declared pair.
- Dark theme is designed, not inverted: dark surfaces are near-black with a slight tint, accents are lighter
  tones, and no pure white text on pure black. Re-check contrast for every pair in both themes
  (`accessibility` skill: 4.5:1 text, 3:1 non-text).
- Spacing: a 4 dp base scale with named steps (`xs 4`, `sm 8`, `md 16`, `lg 24`, `xl 32`, `xxl 48`). Use
  `gap` in flexbox instead of margins between siblings.
- Type: use a reduced Material 3 scale, in sp so it follows the user's font size. Official sizes / line
  heights: display 57/64, 45/52, 36/44; headline 32/40, 28/36, 24/32; title 22/28, 16/24, 14/20; body 16/24,
  14/20, 12/16; label 14/20, 12/16, 11/16. An app needs only 5 or 6 styles (title, heading, body, bodyStrong,
  label, caption). Never go below 12 sp for text a user must read. Line heights are required, not optional.
- Font: system font (Roboto on Android) unless the product needs a brand face. Any other font needs a licence
  that allows app use, recorded in `design/assets.md`.
- Shape: a small set of radii (for example 8, 12, 28), not one per component. Material 3's shape scale is
  4/8/12/16/24 dp plus full pill.
- Elevation: prefer surface tint and a 1 dp divider outline to shadows; in dark theme higher surfaces are
  lighter, not shadowed.
- Motion: three durations are enough (about 150, 250 and 400 ms), fades before movement, honour Remove
  animations (`accessibility` skill).
- Extract a shared component only after its second use. Until then keep it local to the screen.
- Handing tokens over: `design/tokens.md` ends with a TypeScript block the developer can paste into the theme
  module. The developer keeps the file in sync; a token changed in code is a token changed in `tokens.md`.

## Android and Material 3 in React Native

Without a component library, build Material-like screens with `Pressable`, `Text` and `StyleSheet` and follow
the platform's conventions.

- System back works on every screen and closes sheets and dialogs first. Do not add an on-screen back
  replacement where the top app bar already has an up arrow.
- Top app bar with a title (`heading` role) and at most two actions; the rest go to an overflow menu.
- Navigation bar (bottom) for 2 to 5 top-level destinations on phones, each with an icon and a text label;
  more than 5 means rethink the structure. Rail or drawer only for wide windows.
- Window width classes: compact under 600 dp, medium 600 to 839, expanded 840 and up. Design phones first;
  on wider windows cap content at about 600 dp and centre it, or switch to two panes only if the PRD needs it.
- Edge-to-edge is the Android default now: apply safe-area insets so content clears the status bar, the
  gesture bar and the keyboard. Check with 3-button and gesture navigation.
- Dialogs for decisions only, with a clear verb on the confirming button ("Delete note", not "OK"). Use
  snackbars for brief confirmations and undo, not for errors the user must act on.
- Buttons: one filled primary action per screen, secondary actions as tonal, outlined or text buttons.
  Destructive actions need confirmation or undo.
- Touch targets 48 dp, 8 dp apart (`accessibility`). Lists use full-width rows with the whole row tappable.
- Icons: Material Icons via `@expo/vector-icons` (a dependency: each app needs Founder approval, see
  `docs/decisions.md`). Import a single family, never mix families, no emoji icons. Every icon-only control
  has an accessible label (`accessibility` skill). Record the icon set and licence in `assets.md`.
- Dates: use the system Android date picker (`@react-native-community/datetimepicker`, approved per app)
  instead of custom date fields.
- Component kits: build on the app's own `src/ui/` components. React Native Paper (Material 3) is the
  candidate if a future starter adopts a kit; do not move an existing app onto it.
- Colour: one primary hue plus neutrals; status colours (danger, done, warning) always come with a word or
  icon. Dynamic colour (Material You) is optional and off unless the PRD asks for it, so the brand stays stable.
- Copy is part of the design: buttons are verbs, empty states say what to do next, errors say what happened and
  how to fix it. No filler text (AGENTS.md rule 11).
- Plan for text growth: translations are often longer than English; measure with the real Estonian and Russian
  strings. Allow wrapping, put no fixed widths on labels, and avoid layouts that rely on a one-line title.

## Screen design process

1. **Brief.** Read the PRD. Write down in two lines who the user is, the one main journey, and what the app
   must not do. If the PRD leaves this open, stop and ask the CTO.
2. **Direction.** Pick one visual idea (calm utility, playful, dense data) and one distinctive element (an
   accent colour, an icon shape). Keep everything else restrained. Check that it differs from the apps in the
   same store category, and that it does not borrow another company's look or logo colours.
3. **Tokens.** Draft `design/tokens.md`, then check every colour pair for contrast in both themes.
4. **Screens.** List the screens from the journey, then wireframe each one in text or simple SVG. Name the
   primary action first; everything else is subordinate.
5. **States.** For each screen write the default, empty, loading and error states, and what changes at 200%
   font and with long strings.
6. **Review the plan** against the PRD before any build: every PRD requirement maps to a screen, every screen
   to a requirement.
7. **Build, then review** the implemented UI (see below) and file defects in the task handoff.

Deliverables, in `products/<slug>/design/`:

- `screens.md`: for each screen its purpose, content, primary action, empty, loading and error states, the
  navigation in and out, and the TalkBack order and labels of the main controls.
- `tokens.md`: colour table with contrast ratios, type table, spacing, radius, motion, and the code block for
  the theme module. State how each ratio was computed.
- `assets.md`: every font, icon set and image with its source URL and licence. Nothing without a licence that
  allows commercial use.
- Icon and Play graphic sources (SVG) and the exported PNGs, kept in the design folder until Founder approval.

## App icon

An icon is one simple shape with strong contrast that reads at 48 px. No text, no fine detail, no photograph.

- Adaptive icon: two required layers, foreground and background, each 108 x 108 dp. The inner 66 x 66 dp
  circle-safe area is never clipped; the outer 18 dp on each side is for masks and effects and may be cut. Keep
  the logo between 48 and 66 dp (44 to 61% of the canvas). Do not bake masks, rounded corners or shadows into
  the layers; the launcher applies them.
- Background layer: a flat colour or simple shape, full bleed. Foreground: the mark on transparency.
- Themed icon (Android 13 and up): add a `monochrome` layer, the mark alone in one opaque colour on
  transparency, same size and safe zone. The launcher recolours it. Without it Android may auto-theme, with
  unpredictable results.
- In Expo these map to `android.adaptiveIcon.foregroundImage`, `backgroundImage` (same size as the
  foreground), `monochromeImage` and `backgroundColor`. Source PNGs are 1024 x 1024; the build resizes them.
- Play listing icon: 512 x 512 px, 32-bit PNG with alpha, sRGB, at most 1024 KB. Draw the full square with no
  rounded corners and no shadow; Play applies both. No ranking, price, promo or "new" badges, no fake
  notification dots.
- Check the icon against a light and a dark wallpaper, as a circle, a squircle and a square mask, at 48 px,
  and in monochrome.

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

   Set `--window-size` to the target size (1024,1024 for Expo layers; 1024,500 for the feature graphic).
4. Verify: open the PNG, check its pixel size and, for icons, the colour type (6) and file size. A feature
   graphic has no alpha, so export it on an opaque background. Keep fonts used in the SVG installed or
   converted to paths, and recorded in `assets.md`.

If Chrome is missing, Edge accepts the same flags. Do not add `sharp` or another image package to an app for
this; AGENTS.md rule 9 applies. Never use online converters for unreleased artwork.

## Play graphics

Public content: Founder approval (gate G4) before use. Official numbers (see `store-release` for the full
checklist):

- Feature graphic: 1024 x 500, JPEG or 24-bit PNG, no alpha.
- Phone screenshots: 2 to 8, PNG or JPEG, each side 320 to 3,840 px, longest side at most 2.3 times the
  shortest, up to 8 MB each.
- Screenshots come from the real build, with real, realistic data in the app's own language. Never mock up
  screens the app does not have or promise features that are not in the release. Capture light and dark
  separately; use one theme in the listing.
- Captions and taglines: factual and short; the screenshot, not the text, carries the image. Banned in any graphic or title: "best",
  "#1", "top", "new", "free", "sale", rankings, awards, download counts, star ratings, "Download now" calls to
  action, price or promo text, emojis in the title, other brands' logos, and any claim the app cannot back up.
- Compose from the principles of a strong poster: one idea, large mark, restrained palette, generous space.
  Nothing decorative that the user would not see in the app.

## Reviewing an implemented UI

Input: the task's commit running on an emulator or device, and `design/screens.md` and `tokens.md`. Capture
with `adb exec-out screencap -p > <abs path>.png` and read the images.

Run this matrix on every screen, and record which cells you did not cover:

| Condition | How |
|---|---|
| Light and dark | `adb shell cmd uimode night yes` / `no` |
| 100% and 200% font | `adb shell settings put system font_scale 2.0`, reset to `1.0` afterwards |
| Long strings | Estonian and Russian (or the longest locale shipped); if none shipped, a title and a button label stretched by 40% in a test build |
| Empty, loading, error, full list | Data setup or test hooks as the screen needs them |
| Navigation mode and insets | Gesture and 3-button, keyboard open on forms |
| Tablet or wide window | Only if the PRD supports it |

For each screen check:

1. Layout matches `screens.md`: content, order, primary action visually dominant, every state exists.
2. Tokens: colours, type styles, spacing and radii come from the theme; no off-scale values.
3. Nothing is clipped, overlapped or hidden behind system bars at 200%; long strings wrap; touch targets look
   at least 48 dp.
4. Dark theme: no unreadable text, no leftover light surfaces, status colours still distinguishable by word
   or icon.
5. Copy: no placeholder or fake text, buttons are verbs, errors explain the fix.
6. Accessibility items that can be seen in a screenshot, then hand over to the `accessibility` skill's manual
   TalkBack and Scanner steps.

File findings in the task handoff, one line each: `screen: what is wrong, condition (for example dark, 200%),
severity, fix`. Severity: blocker (a main journey cannot be completed or text is unreadable), major (a state
or condition is broken or off-design), minor (spacing, polish). End with a verdict and the matrix cells not
covered. Do not edit code; describe the change for the developer.

## Sources

Adapted in our own words from: [expo/skills](https://github.com/expo/skills) `expo-design-system` and
`expo-native-ui` (MIT; token layout, spacing scale, extraction rule); [hamen/material-3-skill](https://github.com/hamen/material-3-skill)
(MIT; colour roles, audit structure; its Compose code is not used); [anthropics/skills](https://github.com/anthropics/skills)
`frontend-design` (Apache-2.0; process only). Reference copies are in `.agents/vendor/`. Facts from official
pages: [adaptive icons](https://developer.android.com/develop/ui/views/launch/icon_design_adaptive),
[Play icon specifications](https://developer.android.com/distribute/google-play/resources/icon-design-specifications),
[Play preview assets](https://support.google.com/googleplay/android-developer/answer/9866151),
[Play metadata policy](https://support.google.com/googleplay/android-developer/answer/9898842),
[Material 3 in Compose](https://developer.android.com/develop/ui/compose/designsystems/material3),
[window size classes](https://developer.android.com/develop/ui/compose/layouts/adaptive/window-size-classes),
[Expo app config](https://docs.expo.dev/versions/latest/config/app/). Research:
`docs/research/2026-12-10-design-skill-sources.md`.
