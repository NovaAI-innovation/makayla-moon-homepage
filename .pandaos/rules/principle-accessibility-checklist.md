# Accessibility Checklist

Reference checklist for building inclusive applications. Target WCAG 2.1 AA compliance as the baseline for all user-facing features.

## Keyboard Navigation

- All interactive elements (buttons, links, inputs, menus) must be focusable and operable with keyboard alone
- Visible focus indicators on all focusable elements - never use `outline: none` without a replacement
- Logical tab order that follows the visual reading order (left-to-right, top-to-bottom)
- Skip navigation link as the first focusable element on pages with repeated headers/nav
- Custom keyboard shortcuts must not conflict with browser or screen reader shortcuts
- Modal dialogs must trap focus - Tab should cycle within the modal, not escape to the page behind
- Escape key should close modals, dropdowns, and popovers

## Screen Reader Support

- Use semantic HTML elements (`<button>`, `<nav>`, `<main>`, `<header>`, `<footer>`, `<section>`)
- Heading hierarchy must be logical (`h1` > `h2` > `h3`) - never skip levels for styling
- Use `aria-live="polite"` for dynamic content updates (notifications, loading states, form errors)
- Use `aria-live="assertive"` sparingly - only for critical alerts that need immediate attention
- Announce page transitions in single-page applications
- Hidden content that's only for screen readers: use `sr-only` class, not `display: none` or `visibility: hidden`

## Visual Design

- **Text contrast:** minimum 4.5:1 ratio for normal text, 3:1 for large text (18px+ or 14px+ bold)
- **UI component contrast:** minimum 3:1 ratio for borders, icons, and interactive elements against their background
- Never rely on color alone to convey information - use icons, patterns, or text labels alongside color
- Support user font size preferences - use `rem`/`em` units, not `px` for text
- Respect `prefers-reduced-motion` - disable animations and transitions for users who request it
- Ensure content is readable at 200% browser zoom without horizontal scrolling
- Touch targets should be at least 44x44 CSS pixels

## ARIA Usage

- **First rule of ARIA:** don't use ARIA if native HTML can do the job
- `<button>` over `<div role="button">` - native elements have built-in keyboard handling and semantics
- Never use `role="presentation"` or `aria-hidden="true"` on focusable elements
- `aria-label` for elements without visible text (icon buttons, search inputs)
- `aria-describedby` for supplementary descriptions (help text, format hints)
- `aria-expanded` on toggles that show/hide content (accordions, dropdowns)
- `aria-current="page"` on navigation links for the current page

## Forms

- Every input must have an associated `<label>` - use `htmlFor`/`id` pairing or wrap the input in the label
- Required fields: use `aria-required="true"` and a visual indicator (not just color)
- Error messages: associate with `aria-describedby`, display inline near the field, not just at the top
- Group related fields with `<fieldset>` and `<legend>` (radio buttons, checkboxes, address fields)
- Provide clear instructions for expected input format (date format, password requirements)
- Don't auto-submit on input change - users need time to review before submitting

## Images and Media

- **Informative images:** descriptive `alt` text that conveys the meaning, not just "image of..."
- **Decorative images:** empty `alt=""` (not missing `alt`) so screen readers skip them
- **Complex images** (charts, diagrams): provide a long description via `aria-describedby` or a linked text alternative
- **Icons used as content:** provide `aria-label` or visually hidden text
- **Video:** captions for deaf/hard-of-hearing users, audio descriptions for blind users
- **Auto-playing media:** must have pause/stop controls, respect `prefers-reduced-motion`

## Testing

- **Automated:** axe-core (via browser extension or CI), Lighthouse accessibility audit
- **Keyboard:** tab through the entire page without a mouse - can you reach and operate everything?
- **Screen reader:** test with VoiceOver (macOS), NVDA (Windows), or TalkBack (Android)
- **Zoom:** verify layout at 200% and 400% browser zoom
- **Color:** use a color contrast checker, simulate color blindness (Chrome DevTools rendering tab)
- **Motion:** enable `prefers-reduced-motion` in OS settings and verify animations are disabled

## Common Mistakes

- Placeholder text as the only label - disappears when user types, not announced consistently
- Div/span as interactive elements - missing keyboard support, missing role, missing focus
- Empty links or buttons - screen readers announce "link" or "button" with no context
- Auto-focus on page load without a good reason - disorienting for screen reader users
- Timeout without warning - provide option to extend or disable session timeouts
