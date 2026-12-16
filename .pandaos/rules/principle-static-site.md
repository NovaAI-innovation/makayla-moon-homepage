# Static Site Rules

This project builds to a folder of files served by a CDN. There is no server process
and no database at runtime. Every rule below follows from that.

## CRITICAL: there are no runtime secrets

Anything the build reads into the bundle ships to the browser and is readable by anyone
who views source. That includes variables the framework calls "private" but inlines at
build time.

- Never put an API key, database URL, or service-role token in this project.
- A key that only works with a domain allowlist (analytics, maps, a public search index)
  is fine to ship. A key that grants write access is not.
- If a feature genuinely needs a secret, it needs a backend. Say so instead of shipping
  the key — the right answers are a third-party service with its own auth, or moving the
  feature to a project with a server.
- `.env` files hold build-time configuration only. Commit `.env.example` with the names
  and no values.

## Forms

There is nothing to POST to. Pick one and wire it explicitly:

- The host's own form handling, when the host has it.
- A third-party form endpoint (Formspree, Basin, or similar).
- A `mailto:` link — honest for a personal site, bad for anything expecting volume.

Never write a `<form>` with no `action` and no JS handler. It looks functional and
silently loses every submission.

## Routing

- Routes come from the file tree. A file at `about.md`/`about.astro`/`about.html`
  becomes `/about`.
- There is no server-side redirect. Redirects are a host feature — configure them in the
  host's config file, or use a `<meta http-equiv="refresh">` page as a last resort.
- 404s are a static `404.html` the host serves. Build one; the default host page is not
  your site.
- Trailing-slash behaviour differs per host and causes duplicate-URL SEO problems. Pick
  one form, set it in the framework config, and make internal links match.

## Assets

- Reference assets with root-relative paths (`/logo.svg`) unless the site is deployed to a
  subpath — see the host rules, this is the most common deployment failure.
- Let the framework's asset pipeline hash and fingerprint files so they can be cached
  forever. Do not hand-copy build output into the source tree.
- Serve images in a modern format (AVIF/WebP) with explicit `width` and `height` so
  layout doesn't shift. Use the framework's image component when it has one.
- Self-host fonts. A third-party font CDN adds a connection on the critical path and a
  privacy question you don't need.

## Client-side JavaScript

- Ship as little as possible. Every interactive widget is a cost paid by every visitor.
- A static site does not need a client-side router, a state management library, or a data
  fetching library. Reach for those only when a specific page genuinely needs them.
- Progressive enhancement: the page content must be in the HTML. JS adds behaviour to
  content that is already there.

## Build

- The build must be reproducible from a clean checkout: `install` then `build`, no manual
  steps.
- Commit a lockfile.
- The build output directory is generated — it belongs in `.gitignore`, not in git.
- Treat build warnings about missing pages, broken internal links, or unresolved assets as
  errors. They ship as 404s.
