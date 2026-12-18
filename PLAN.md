# Makayla Moon website plan

[AGENTS.md](AGENTS.md) defines project conventions and [README.md](README.md) covers local operations.

## Current state

- The Python build generates a six-section, age-gated homepage, a booking request preview and standalone Moon Letters. Booking and the inline signup are demonstrations. Hosted Moon Letters needs a same-origin `/api/newsletter/` service. The Pages site served static files and returned 404 for the configuration route when audited.
- Creator Studio edits a local browser draft and exports a standalone homepage for review. Metrics are stored separately in the browser. Builds get their content from `src/content.json` and `src/media/`.
- This revision removes the optional Support outlet from the homepage, content model and Studio. Rates and deposit terms remain informational. Reconsidering payments requires a separate owner decision.
- Chapter snapping uses native CSS on the homepage. Reduced-motion and short viewports use ordinary scrolling.
- GitHub Pages uses GitHub Actions. The published site includes Creator Studio at `studio.html`. The editor opens with public content or the draft already saved in that browser.

## Visitor release

Build from a clean checkout into a fresh directory with `python -I tools/build.py dist/visitors --visitors`. Verify it with `python -I tests/check_audit.py --visitors`. The [Pages workflow](.github/workflows/pages.yml) publishes the contents of that directory on pushes to `main`. The current build contains 21 files.

```text
dist/visitors/                    # publish the contents at the site root
├── index.html
├── booking.html
├── newsletter.html
├── studio.html
└── src/
    └── media/
        ├── fern.png
        ├── 00.webp–09.webp        # ten full-size photos
        └── tiles/
            └── 00, 01, 03, 05, 07, 09.webp  # six menu tiles
```

The build embeds fonts, thumbnails, styles, scripts and brand graphics. Deploy from a clean GitHub Actions artifact that includes only the tree above. Derive the expected photo filenames from the newly reviewed public content when collections change. Keep source JSON, templates, `look/`, audit outputs, drafts, metrics exports and backups outside the artifact. Checked-in files remain visible through the public GitHub repository.

Keep the [Pages publishing source](https://github.com/NovaAI-innovation/makayla-moon-homepage/settings/pages) set to GitHub Actions. The repository root has no generated homepage. After deployment, check the homepage, booking, newsletter, Studio and gallery assets. Confirm that `src/studio.html` and `src/content.json` return `404` on Pages. For rollback, redeploy the last working Actions release.

## Reconcile Studio edits with Git

1. Open the existing browser profile on the same Studio URL or file path. Download a private backup from **Backups** and a CSV from **Metrics** if the readings are needed. Retain the originals of any photos added in Studio.
2. Compare the saved draft with `src/content.json`. Transfer approved copy, links, public collection order, captions, alt text, crops and palette choices to that file. Add approved photo files to `src/media/`, keep their references consistent and run `python tools/thumbs.py` to regenerate derivatives. Keep drafts and metrics private.
3. Review the Git diff and build a fresh visitor bundle. Compare it with the Studio preview and verify homepage links, gallery images, booking preview and Moon Letters. Publish only after the approved edits are represented in Git and the rebuilt visitor pages match the approved result.

Use this manual handoff first. If it becomes frequent, consider a dedicated export of approved content and photos from Studio that can be reviewed and applied as a Git change.
