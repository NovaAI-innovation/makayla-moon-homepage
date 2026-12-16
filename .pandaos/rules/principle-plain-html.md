# Plain HTML Rules

No framework, no build step, no dependencies. Open `index.html` in a browser and it works.

Keep it that way. The moment this project needs a bundler it should have been built on a
framework instead — say so rather than bolting one on.

## Layout

```text
index.html
styles.css
app.js
assets/
```

Flat and obvious. For a handful of pages, one `.html` file each at the root.

## HTML

- Semantic elements: `<header>`, `<nav>`, `<main>`, `<article>`, `<section>`, `<footer>`.
  One `<main>` per page, one `<h1>` per page, heading levels that descend without skipping.
- `<meta charset="utf-8">` and `<meta name="viewport" content="width=device-width,
  initial-scale=1">` in every page.
- Buttons are `<button>`. Links are `<a href>`. A `<div onclick>` is not keyboard
  operable and not announced by a screen reader.
- Labels are `<label for>` bound to inputs, not placeholder text.

## CSS

- One stylesheet. Custom properties at `:root` for colours, spacing, and fonts so there is
  one place to change them.
- Modern layout: flexbox and grid. No float layouts, no CSS framework needed at this size.
- Mobile-first, with `min-width` media queries.
- `prefers-color-scheme` for dark mode and `prefers-reduced-motion` for animation — both
  are two lines and both matter.
- Never `outline: none` without a visible replacement focus style.

## JavaScript

- Plain ES modules — `<script type="module" src="app.js">`. Modules are deferred by
  default, so no `DOMContentLoaded` wrapper is needed.
- No build means no transpilation: use syntax that runs in current browsers directly.
- No npm dependencies. If a library is genuinely required, vendor a single file into
  `assets/` with its license header and pin the version in a comment.
- Keep DOM queries at the top, behaviour in named functions, and event listeners
  registered in one place.

## Duplication across pages

Multi-page plain HTML repeats the header and footer in every file, and they drift. Options,
in order of preference:

1. Keep the shared markup small enough that duplication is cheap.
2. Build the shared chrome from JS on load — costs a flash of unstyled content and hurts
   SEO.
3. Accept that the site has outgrown this approach and move to a generator.

Do not invent a home-grown template system.

## Serving locally

Some things — ES modules from `file://` in certain browsers, `fetch` of local files —
need an HTTP origin. `python3 -m http.server` or any static server is enough. Do not add a
dependency for this.
