# GitHub Pages Rules

The simplest host and the most limited: static files only, no redirects, no headers, no
form handling, no server-side anything.

## CRITICAL: the base path

A project site is served from `https://<user>.github.io/<repo>/`, not from the domain
root. A build that assumes `/` produces a site where every stylesheet, script, and image
404s — the page loads unstyled and looks broken. This is the single most common GitHub
Pages failure.

Set the base path in the framework config:

- **Astro** — `base: '/<repo>'` and `site: 'https://<user>.github.io'` in `astro.config.mjs`.
- **Vite** — `base: '/<repo>/'` in `vite.config.ts`.
- **Next.js** — `basePath: '/<repo>'` and `assetPrefix` in `next.config.js`.
- **Nuxt** — `app.baseURL: '/<repo>/'`.
- **SvelteKit** — `kit.paths.base: '/<repo>'`, and import `base` from `$app/paths` when
  building links.
- **Hugo** — `baseURL = "https://<user>.github.io/<repo>/"`.

Then use the framework's link and asset helpers everywhere. A hardcoded `/logo.svg` breaks
under a base path even when the config is right.

**A user or organisation site** (`<user>.github.io` repo) *is* served from the root and
needs no base path. A custom domain also removes it. Confirm which case applies before
setting anything.

## Deploy with Actions

Build in CI and publish the output — do not commit build artefacts to a `gh-pages` branch.

```yaml
name: Deploy
on:
  push: { branches: [main] }
permissions:
  contents: read
  pages: write
  id-token: write
concurrency:
  group: pages
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22, cache: npm }
      - run: npm ci
      - run: npm run build
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v3
        with: { path: dist }        # the framework's output directory
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: github-pages
    steps:
      - uses: actions/deploy-pages@v4
```

Set the Pages source to "GitHub Actions" in the repository settings, or the workflow
deploys and nothing changes.

## .nojekyll

Add an empty `.nojekyll` file to the output directory. Without it, Pages runs the output
through Jekyll, which **ignores every file and directory beginning with an underscore** —
which is where Next.js (`_next/`) and several other frameworks put their assets. The site
deploys successfully and loads with no styles or scripts.

Most frameworks can emit it from their static/public directory. Confirm it is present in
the built output, not just in the source.

## What you cannot do

- **No redirects.** A moved page needs an HTML file at the old path with a
  `<meta http-equiv="refresh">` and a canonical link to the new one.
- **No custom headers.** No cache control, no security headers.
- **No SPA fallback.** A client-rendered SPA cannot deep-link. The common workaround is
  copying `index.html` to `404.html`, which works but returns a real 404 status — bad for
  SEO. Prefer a prerendered site here.
- **No form handling.** Use a third-party form endpoint.
- Public repositories only, unless the account has a paid plan.

If the site needs redirects, headers, or an SPA fallback, another host is the answer — not
a workaround.

## Custom domain

- Set the domain in the repository's Pages settings; it writes a `CNAME` file.
- That file lives in the deployed output. A build that wipes the output directory removes
  it, and the domain reverts — put `CNAME` in the framework's static/public directory so
  every build reproduces it.
- Enable "Enforce HTTPS" after the certificate provisions.
- With a custom domain the base path is no longer needed. Remove it, or every asset URL
  gains a stray `/<repo>/`.
