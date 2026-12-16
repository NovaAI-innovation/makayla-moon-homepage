# Blog / Personal Site Rules

A content site's value compounds over years, so the decisions that matter are the ones
that are expensive to reverse: URLs, front matter, and the feed.

## URLs are permanent

- Decide the post URL scheme before the first post. `/posts/slug` or `/slug` — dated paths
  like `/2026/08/slug` age the content visibly and make it awkward to update.
- The slug comes from front matter, not from the filename, so a title can be fixed without
  breaking the URL.
- Never change a published URL. If it must change, add a redirect in the host config and
  keep it forever.

## Front matter schema

Fix the shape now and validate it at build so a malformed post fails the build rather than
rendering blank:

```yaml
title: "Post title"
description: "Shown in search results and social cards"
date: 2026-08-07
updated: 2026-08-12   # optional
tags: [one, two]
draft: false
```

- `description` is required. Without it, search results and social cards get whatever the
  generator scrapes.
- Dates are ISO and unambiguous. Set an explicit timezone or accept that the build machine
  decides.
- Keep the tag vocabulary small and closed. An open tag field becomes forty tags with one
  post each.

## Feed

- Ship an RSS or Atom feed and link it from `<head>` with
  `<link rel="alternate" type="application/rss+xml">`.
- Full content in the feed, not a truncated teaser.
- Absolute URLs for every link and image inside feed items — relative paths do not resolve
  in a reader.
- Feed items need stable `guid`s. Regenerating IDs re-notifies every subscriber of every
  post.

## Pages that must exist

- An index listing posts newest first, paginated once it exceeds roughly twenty entries.
- Tag or category pages, if tags are used at all.
- An archive or full index — the page that makes old content reachable.
- An about page. On a personal site it is usually the second most visited page.
- A 404 that links back into the site.

## Drafts

- `draft: true` excludes a post from the production build, the index, and the feed. Confirm
  all three, not just the index.
- A draft is not a preview mechanism for someone else. For that, deploy a branch.

## Reading experience

- Measure line length in characters, not pixels: 60-80 per line.
- Set `line-height` around 1.6 for body text and leave generous space between paragraphs.
- Style what markdown actually produces: headings, lists, blockquotes, tables, inline code,
  fenced code, images with captions, and footnotes. Missing styles for tables and
  blockquotes is the usual gap and only shows up on the one post that uses them.
- Syntax highlighting at build time, not with a client-side highlighter.
- Show reading time and publish date near the title. Show the updated date when it differs.

## Images

- Store a post's images next to the post rather than in one global folder.
- Explicit dimensions on every image so the text does not reflow as they load.
- Lazy-load images below the fold; never lazy-load the first one.
- Alt text on every image that carries meaning; empty `alt=""` on decorative ones.
