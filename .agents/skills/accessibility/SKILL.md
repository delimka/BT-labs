---
name: accessibility
description: Use when building, changing or reviewing React Native screens and components, design tokens (colors, type sizes) or animations, and before every release. Covers screen reader labels and roles, touch targets, focus, live updates, font scaling, contrast, reduced motion, and how to test them on Android.
---

# Accessibility

Every screen must work with TalkBack, at the largest system font size, with animations removed, and for users
who cannot tell colors apart. Accessibility problems are bugs, not polish.

React Native accessibility APIs change between versions. Check https://reactnative.dev/docs/accessibility for
the React Native version in the app before using a prop.

## Props: use the ARIA-style names

React Native supports `role` and `aria-*` props as aliases of the older `accessibility*` props. Use the
ARIA-style props in new code (they are what React Native Testing Library expects); keep the older ones only
where no alias exists.

| Need | Prop | Notes |
|---|---|---|
| Name | `aria-label` | Required when the visible text is missing or unclear (icon buttons). |
| Type | `role` (`button`, `link`, `heading`, `switch`, `checkbox`, `tab`, `img`, `alert`, ...) | `role` wins over `accessibilityRole`. |
| State | `aria-disabled`, `aria-checked`, `aria-selected`, `aria-expanded`, `aria-busy` | Keep in sync with the visual state. |
| Value | `aria-valuemin`, `aria-valuemax`, `aria-valuenow`, `aria-valuetext` | Sliders, progress. |
| Extra hint | `accessibilityHint` | No ARIA alias. Only when the result of the action is not obvious. |
| Hide | `aria-hidden` or `importantForAccessibility="no-hide-descendants"` (Android) | Decorative images and icons. |
| Live update | `aria-live="polite"` (Android) | Status text that changes; see below. |
| Label link | `aria-labelledby` = the label's `nativeID` (Android only) | Form fields with a visible label. |

## Checklist for each screen

### Names, roles and structure

- Every interactive element has a role and an accessible name. Touchables and `Pressable` are accessible by
  default and take their name from their `Text` children; icon-only controls need `aria-label`.
- Names describe purpose, not looks: "Delete note", not "Trash icon" and not "Delete button" (the role
  already says button). Repeated items have unique names ("Delete note: Groceries").
- Informative images have a label; decorative images and icons are hidden.
- Screen titles and section titles use `role="heading"`.
- Group static text that reads as one phrase (title, subtitle, date in a row) into one element with
  `accessible` on the container. Do not group a row that contains its own controls: the controls become
  unreachable.
- Custom gestures (swipe to delete, long press) have an alternative: a visible button or
  `accessibilityActions` with `onAccessibilityAction`.
- Do not use color alone to carry meaning (errors, selected state, chart series); add text, an icon or a
  pattern.
- Form fields have a visible label linked to the input; errors are shown as text next to the field and
  announced.

### Touch targets

- Every interactive element has a touch target of at least 48 x 48 dp on Android. For small visual icons,
  add padding or `hitSlop` rather than shrinking the target.
- Leave space between adjacent targets so a tap does not hit the wrong one.

### Focus and announcements

- After navigation, opening a modal or sheet, or showing an error, focus lands on the new content (title or
  first field). To move focus, use `AccessibilityInfo.sendAccessibilityEvent(ref, 'focus')` on an
  `accessible` element; `setAccessibilityFocus` is deprecated.
- Closing a modal returns focus to the control that opened it.
- Changing status text (saved, syncing, purchase pending, error) is announced: `aria-live="polite"` on the
  text, or `AccessibilityInfo.announceForAccessibility('...')` for one-off messages. Use assertive only for
  urgent errors.
- Reading order follows the visual order; check it with TalkBack swipes.
- In lists where position matters (ranked items, steps), check that TalkBack announces it; if not, add it to
  the label ("Step 2 of 5: ...").

### Font scaling

- Text scales with the user's font size. Never set `allowFontScaling={false}` on body text. If a layout truly
  cannot grow (a tab label, a badge), cap it with `maxFontSizeMultiplier` (for example 1.3 to 1.5) instead of
  disabling scaling.
- Layouts grow with the text: no fixed heights on containers of text, allow wrapping, and make screens
  scrollable. Nothing is clipped or overlaps at the largest size.
- Use `useWindowDimensions().fontScale` only when a layout must switch (for example from a row to a column)
  at large sizes.

### Contrast

- Text: at least 4.5:1 against its background; at least 3:1 for large text (WCAG: 18 pt and larger, or
  14 pt bold and larger; roughly 24sp / 18.5sp bold on Android). These match Android's guidance and WCAG 2.2 criterion 1.4.3.
- Icons, input borders, focus indicators and other meaningful non-text UI: at least 3:1 (WCAG 1.4.11).
- Check every color pair in the design tokens once, in light and dark themes, with a contrast calculator;
  then check screens with Accessibility Scanner. Placeholder text and disabled-looking but active controls
  are common failures.

### Reduced motion

- Respect the system "Remove animations" setting: read `AccessibilityInfo.isReduceMotionEnabled()` and
  listen to `reduceMotionChanged`. When it is on, replace movement (slides, parallax, bouncing, auto-playing
  loops) with an instant change or a short fade.
- If the app uses an animation library (for example Reanimated), use its own reduced-motion option for the
  installed version instead of reimplementing it.
- No essential information is shown only through animation, and nothing flashes more than three times per
  second.

## How to test

Automated (every change):

- Component tests query by role and name: `screen.getByRole('button', { name: 'Delete note' })`. A missing
  role or label makes the test fail. Assert states with `toBeDisabled`, `toBeChecked`,
  `toHaveAccessibleName`. See the `testing` skill.
- Maestro `text` selectors also match Android content descriptions, so labelled controls can be tapped by
  label in end-to-end flows.

Manual (each new screen and before release), on an emulator image with Google Play or a real device:

1. TalkBack: install it from Google Play if the image lacks it, then enable it in Settings > Accessibility >
   TalkBack. With adb (record the current value first and restore it afterwards):

   ```sh
   adb shell settings get secure enabled_accessibility_services
   adb shell settings put secure enabled_accessibility_services com.google.android.marvin.talkback/com.google.android.marvin.talkback.TalkBackService
   ```

   Swipe through each screen: every control is reachable, named, has the right role and state, and the order
   makes sense. Complete the main journey without looking.
2. Largest font and display size: Settings > Display, or `adb shell settings put system font_scale 2.0`
   (reset to `1.0` afterwards). Nothing is clipped, overlapped or unreachable.
3. Remove animations: Settings > Accessibility > Remove animations. Motion is replaced; nothing breaks.
4. Accessibility Scanner (free Google app from Google Play): scan each screen for touch target, contrast and
   label issues.
5. Dark theme, if the app supports it: repeat the contrast check.

## Reporting

For each issue give: the screen and element, what a user experiences ("TalkBack says 'button' with no
name"), severity (blocks a task, makes it hard, minor), the WCAG criterion when one applies, and the fix.
Issues that block a main journey block release.

Sources: [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents)
`skills/mobile-accessibility` (MIT, adapted; read `.agents/vendor/accessibility-agents/` for the iOS and
native Android checks; do not use its GLOW tools, which call an external service);
[React Native accessibility docs](https://reactnative.dev/docs/accessibility) and
[AccessibilityInfo](https://reactnative.dev/docs/accessibilityinfo) (facts);
[Android accessibility guidance](https://developer.android.com/guide/topics/ui/accessibility/apps) (facts);
[WCAG 2.2](https://www.w3.org/TR/WCAG22/) (criterion numbers and thresholds).
