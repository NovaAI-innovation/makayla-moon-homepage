# Makayla Moon project conventions

- Use [PLAN.md](PLAN.md) as the project plan and [README.md](README.md) for build and verification commands.
- Keep the page templates in `src/` as the only versioned copies. Run `python -I tools/build.py` for local output in `dist/`. The Pages workflow builds and publishes a fresh visitor bundle after the cutover in the plan.
- Treat `src/content.json` and its referenced media as the published content source. Creator Studio keeps drafts and metrics in the browser. Keep Studio, backups and metrics exports private. Bring approved Studio edits back into the source files before rebuilding.
- Preserve the approved masthead, photo crop and relative visitor asset paths. Keep existing section anchors and booking service IDs stable. Verify changes on desktop and mobile, including reduced motion for navigation changes.
- Booking and inline Moon Letters use sample data. The standalone newsletter only enables live signup when its same-origin API supplies valid configuration. Keep payment features out of scope unless the owner approves a new plan.

| Area | Canonical paths |
| --- | --- |
| Editable introductions, links, page images and collections | `src/content.json`, `src/media/` |
| Service IDs, rates and terms | `src/services.js` |
| Homepage and chapter navigation | `src/index.html`, `src/site.js`, `src/site.css` |
| Gallery and photo-derived colour | `src/editorial.js`, `src/editorial.css`, `src/shared.js` |
| Masthead, hero and approved crest | `look/looks.js`, `look/looks.css`, `look/Makayla-Moon-Canonical.png`, `look/silk-left.png`, `look/silk-right.png` |
| Booking preview | `src/booking.html`, `src/booking-script.js` |
| Standalone Moon Letters | `src/newsletter.html` |
| Private Creator Studio | `src/studio.html`, `src/studio.js`, `src/studio.css` |
| Builds, publishing, photo derivatives and checks | `tools/build.py`, `.github/workflows/pages.yml`, `tools/thumbs.py`, `tests/` |

When a source photo changes, update `src/media/tiles/` and `src/media/thumbs/` with `tools/thumbs.py` before rebuilding.
