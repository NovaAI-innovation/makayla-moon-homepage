# Makayla Moon website plan

[AGENTS.md](AGENTS.md) defines project conventions and [README.md](README.md) covers local operations.

## Current state

- The Python build generates a six-section, age-gated homepage, a booking request preview and standalone Moon Letters. Booking and the inline signup are demonstrations. Hosted Moon Letters needs a same-origin `/api/newsletter/` service. The Pages site served static files and returned 404 for the configuration route when audited.
- Creator Studio edits a local browser draft and exports a standalone homepage for review. Metrics are stored separately in the browser. Builds get their content from `src/content.json` and `src/media/`.
- This revision removes the optional Support outlet from the homepage, content model and Studio. Rates and deposit terms remain informational. Reconsidering payments requires a separate owner decision.
- Chapter snapping is restored locally using native CSS on the homepage. Reduced-motion and short viewports use ordinary scrolling. Local changes await a release.
- The current root-based Pages setup exposed `studio.html` and `src/content.json` in the audit. The separate publish artifact below is the release priority.

## Visitor release

Build from a clean checkout into a fresh directory with `python -I tools/build.py dist/visitors --visitors`. Verify it with `python -I tests/check_audit.py --visitors`. Publish the contents of that directory as the Pages artifact so existing visitor URLs remain stable. The current build contains 20 files.

```text
dist/visitors/                    # publish the contents at the site root
├── index.html
├── booking.html
├── newsletter.html
└── src/
    └── media/
        ├── fern.png
        ├── 00.webp–09.webp        # ten full-size photos
        └── tiles/
            └── 00, 01, 03, 05, 07, 09.webp  # six menu tiles
```

The build embeds fonts, thumbnails, styles, scripts and brand graphics. Deploy from a clean GitHub Actions artifact that includes only the tree above. Derive the expected photo filenames from the newly reviewed public content when collections change. Keep the Studio, source JSON, templates, `look/`, audit outputs, drafts and backups outside the artifact. If the Git repository is public, Pages packaging leaves checked-in files visible through GitHub. Store private materials outside public Git history.

Page templates in `src/` are the only versioned copies after cutover. The [Pages workflow](.github/workflows/pages.yml) builds the visitor bundle from source. Local builds and Studio live in the ignored `dist/` directory.

1. Verify the three visitor pages and their assets locally. If the old root or published Studio has browser drafts or metrics, export them from the same URL and browser profile before switching. Restore the draft backup in `dist/studio.html` and keep the metrics CSV privately.
2. Land the workflow and source changes on `main` while leaving the existing root pages on the remote. Record that commit as the rollback point. Set the [Pages publishing source](https://github.com/NovaAI-innovation/makayla-moon-homepage/settings/pages) to GitHub Actions and run **Publish visitor site** from `main`.
3. Check `/`, `/booking.html`, `/newsletter.html` and the gallery assets on Pages. Confirm that `/studio.html` and `/src/content.json` return `404`. Then land the root-page removals and verify the same URLs after the next deployment.
4. If rollback is needed, ensure the root pages are present on `main` by reverting their removal if it has landed, then switch Pages back to `main` at `/`.

## Reconcile Studio edits with Git

1. Open the existing browser profile on the same Studio URL or file path. Download a private backup from **Backups** and a CSV from **Metrics** if the readings are needed. Retain the originals of any photos added in Studio.
2. Compare the saved draft with `src/content.json`. Transfer approved copy, links, public collection order, captions, alt text, crops and palette choices to that file. Add approved photo files to `src/media/`, keep their references consistent and run `python tools/thumbs.py` to regenerate derivatives. Keep drafts and metrics private.
3. Review the Git diff and build a fresh visitor bundle. Compare it with the Studio preview and verify homepage links, gallery images, booking preview and Moon Letters. Publish only after the approved edits are represented in Git and the rebuilt visitor pages match the approved result.

Use this manual handoff first. If it becomes frequent, consider a dedicated export of approved content and photos from Studio that can be reviewed and applied as a Git change.
