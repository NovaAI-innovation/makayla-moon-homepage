# Headless CMS Rules

Content lives in a hosted CMS and is fetched at build time. The deployed site is still
static — the CMS is a build input, not a runtime dependency.

## Fetch at build, not in the browser

- All content fetching happens in the generator's build-time data layer.
- Never call the CMS from the browser. It would expose the API token, add latency to every
  visit, and make the site fail when the CMS is down.
- The read token is a build-time environment variable. It must not reach the client
  bundle — anything the framework inlines for the browser (a `PUBLIC_`/`NEXT_PUBLIC_`
  prefix, `import.meta.env`) is the wrong place for it.
- Use a read-only token. The build never needs write access.

## Rebuild on change

Published content does not appear until the site is rebuilt. Wire this up explicitly or
editors will believe publishing is broken.

- Configure a webhook from the CMS to the host's build hook, firing on publish and unpublish.
- Tell the editors roughly how long a build takes. The gap between "Publish" and the change
  being live is the thing that generates support requests.
- Add a scheduled rebuild as a safety net if content has time-based visibility.

## Handle the build-time failure modes

The CMS is a network dependency of the build, so the build has to survive it:

- A failed fetch must fail the build loudly. Never let it silently produce a site with no
  content — that deploys an empty site over a working one.
- Retry transient failures. Paginate everything; the default page size will not return the
  whole collection, and the failure mode is a site quietly missing its older content.
- Validate the response against an expected schema before rendering. A field deleted in the
  CMS should break the build, not render `undefined` across every page.

## Content modelling

- Model by content type, not by page layout. A "Blog Post" type outlives the page design.
- Include the fields the site needs for metadata — slug, description, social image — as
  required fields. Otherwise every page needs a fallback and search results suffer.
- The slug lives in the CMS and is the URL. Make it required, unique, and warn editors that
  changing it breaks links.
- Rich text arrives in the CMS's own format. Use its official renderer rather than treating
  it as HTML, and style every node type it can emit.

## Images

- Use the CMS's image transformation URLs to request the right size and format rather than
  the original upload.
- Always request explicit dimensions and use them in the markup so layout does not shift.
- Consider downloading images at build so the deployed site does not depend on the CMS
  staying up, if the image count makes that practical.

## Drafts and previews

- The production build fetches published content only. Confirm the query filters drafts —
  the default often does not.
- Preview needs a separate build using a preview token, deployed somewhere that is not
  production. Do not add a runtime preview mode to a static site.
