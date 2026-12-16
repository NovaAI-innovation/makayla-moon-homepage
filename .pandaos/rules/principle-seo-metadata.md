# SEO & Metadata Rules

A static site's whole job is often to be found. Metadata is not a finishing touch.

## Per page, always

- A unique `<title>` — the page's own subject first, the site name last.
- A unique `<meta name="description">`, 120-160 characters, written for a human reading a
  search result. Never duplicate it across pages, never leave it auto-generated.
- `<link rel="canonical">` with the absolute URL. This is what stops
  `/about`, `/about/`, and `?utm_source=...` being indexed as three pages.
- `<html lang="...">`.

Put these in a layout that takes them as required parameters, so a page cannot be
authored without them.

## Social cards

Open Graph and Twitter tags, on every page that can be linked:

```html
<meta property="og:title" content="...">
<meta property="og:description" content="...">
<meta property="og:type" content="website">
<meta property="og:url" content="https://example.com/page">
<meta property="og:image" content="https://example.com/og/page.png">
<meta name="twitter:card" content="summary_large_image">
```

- `og:image` must be an absolute URL. Relative paths do not resolve in crawlers.
- 1200×630 is the safe size.
- Generate per-page card images at build time if the framework supports it; a single
  site-wide fallback image is acceptable and much better than none.

## Site-wide files

- `sitemap.xml` — generated at build, listing canonical URLs only. Most frameworks have an
  official integration; use it rather than hand-maintaining the file.
- `robots.txt` — allow crawling, and point to the sitemap:
  ```
  User-agent: *
  Allow: /

  Sitemap: https://example.com/sitemap.xml
  ```
- Do not `Disallow: /` on a production site. It happens by copying a staging config and it
  removes the site from search entirely.

## Structured data

Add JSON-LD where a page has a type search engines understand — `Article` for posts,
`Organization` or `Person` for the homepage, `BreadcrumbList` for nested pages,
`SoftwareApplication` for a tool. Emit it as a `<script type="application/ld+json">` block
built from the same front matter that renders the page, so the two cannot disagree.

## Headings and links

- Exactly one `<h1>` per page, describing that page.
- Heading levels descend without skipping — the outline is how screen readers and crawlers
  both read structure.
- Link text describes the destination. "Read more" and "click here" carry no information.
- Internal links use the site's own canonical URL form (see trailing slashes in the static
  site rules).

## Before shipping

- Every page has a title, description, and canonical.
- `sitemap.xml` and `robots.txt` resolve on the deployed domain, not just locally.
- Social cards render — paste a deployed URL into a card validator, don't assume.
- No `noindex` left over from staging.
