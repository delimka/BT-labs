---
name: accessibility
description: Use when building, changing or reviewing web pages and components, design tokens (colors, type sizes) or animations, and before every release. Covers semantic HTML, accessible names and roles, keyboard access and focus, live updates, zoom and text resizing, contrast, reduced motion, and how to test them in a browser.
---

# Accessibility

Every page must work with a keyboard alone, with a screen reader, at 200% zoom and with enlarged text, with
reduced motion, and for users who cannot tell colors apart. The target is
[WCAG 2.2](https://www.w3.org/TR/WCAG22/) level AA. Accessibility problems are bugs, not polish.

## Semantics first

Use native HTML elements before ARIA. A `<button>` is focusable, keyboard-operable and announced as a button
without extra code; a `<div onClick>` is none of these.

| Need | Use | Notes |
|---|---|---|
| Action | `<button type="button">` | Never a clickable `div` or `span`. |
| Navigation | `<a href>` | Links go somewhere; buttons do something. |
| Name | Visible text, `<label for>`, `aria-label`, `aria-labelledby` | `aria-label` only when there is no visible text (icon buttons). |
| Structure | `<h1>`–`<h6>`, `<main>`, `<nav>`, `<header>`, `<footer>`, lists | One `<h1>` per page; no skipped heading levels. |
| State | `aria-expanded`, `aria-pressed`, `aria-selected`, `aria-current`, `disabled` | Keep in sync with the visual state. |
| Hide decoration | `alt=""` on images, `aria-hidden="true"` on decorative icons | Never hide focusable content. |
| Live update | `aria-live="polite"` region, `role="alert"` for urgent errors | The region exists before its text changes. |

## Checklist for each page

### Names, roles and structure

- Every interactive element has a role and an accessible name. The name starts with the visible label
  (WCAG 2.5.3) so speech-control users can say what they see.
- Names describe purpose, not looks: "Delete note", not "Trash icon" and not "Delete button" (the role
  already says button). Repeated controls have unique names ("Delete note: Groceries").
- Informative images have `alt` text; decorative ones have `alt=""`.
- The page has a unique `<title>`, a `lang` attribute, landmarks and a logical heading outline.
- Do not use color alone to carry meaning (errors, selected state, chart series); add text, an icon or a
  pattern.
- Form fields have a visible label linked to the input. Errors are shown as text next to the field, linked with
  `aria-describedby`, and announced; required fields are marked in text, not only with color.
- Custom widgets (tabs, menus, comboboxes, dialogs) follow the
  [ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/) keyboard pattern, or use a native element
  instead.

### Keyboard and focus

- Everything that works with a mouse works with the keyboard, in a logical tab order that follows the visual
  order. No keyboard traps.
- The focus indicator is always visible and not hidden behind sticky headers (WCAG 2.4.7, 2.4.11).
- A skip link moves past repeated navigation to `<main>`.
- After route changes, opening a dialog or showing an error summary, focus moves to the new content (heading,
  dialog or first field). Dialogs trap focus while open (native `<dialog>` with `showModal()` does this),
  close with Escape, and return focus to the control that opened them.
- Pointer targets meet WCAG 2.5.8 (target size minimum); give small icons padding rather than a smaller
  target.

### Announcements

- Status text that changes (saved, sending, payment pending, error) is announced through a live region. Use
  assertive announcements only for urgent errors.

### Zoom, reflow and text spacing

- Content reflows without horizontal scrolling at 320 CSS px wide (WCAG 1.4.10) and works at 200% zoom.
- Use relative units for text; never disable zoom in the viewport meta tag.
- No fixed heights on containers of text; long strings and translations wrap.

### Contrast

- Text and non-text contrast meet WCAG 2.2 criteria 1.4.3 and 1.4.11. Check every color pair in the design
  tokens once, in light and dark themes, with a contrast calculator; then check pages in the browser.
  Placeholder text, disabled-looking but active controls and focus indicators are common failures.

### Reduced motion

- Respect `prefers-reduced-motion`: replace movement (slides, parallax, auto-playing loops) with an instant
  change or a short fade.
- Auto-playing content can be paused. No essential information is shown only through animation, and nothing
  flashes more than three times per second (WCAG 2.3.1).

## How to test

Automated (every change):

- Component tests query by role and name (`getByRole('button', { name: 'Delete note' })`). A missing role or
  label makes the test fail. See the `testing` skill.
- Run an automated checker (for example axe through the browser test runner, if the repository has it, or
  Lighthouse's accessibility audit in Chrome DevTools). Automated checks find only part of the issues; they
  do not replace the manual pass.

Manual (each new page and before release):

1. Keyboard: unplug the mouse mentally; complete the main journey with Tab, Shift+Tab, Enter, Space, Escape
   and arrow keys. Focus is always visible and lands where expected.
2. Screen reader: NVDA (free) on Windows, or VoiceOver on macOS. Move through each page by headings,
   landmarks and form controls; every control is named, has the right role and state, and the main journey
   can be completed.
3. Zoom to 200% and set the window to 320 CSS px wide: nothing is clipped, overlapped or needs horizontal
   scrolling.
4. Turn on reduced motion in the operating system: motion is replaced and nothing breaks.
5. Dark theme, if the product supports it: repeat the contrast check.

## Reporting

For each issue give: the page and element, what a user experiences ("the screen reader says 'button' with no
name"), severity (blocks a task, makes it hard, minor), the WCAG criterion, and the fix. Issues that block a
main journey block release.

Sources: [WCAG 2.2](https://www.w3.org/TR/WCAG22/) (criterion numbers);
[WAI-ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/) (widget patterns). Written in our own
words.
