# Creator Studio editing guide

Run `python -I tools/build.py` from the repository root, then open `dist/studio.html` in a current desktop Chromium browser. The [project README](../README.md) covers builds and the [project plan](../PLAN.md) covers publishing and reconciling approved Studio edits with Git.

## Update the website

1. Keep one Studio tab open. Use Backups to download a private JSON file before making major changes.
2. Choose Collections and select a set or create one. New sets start as drafts. Add JPEG, WebP or PNG files or choose photos from the library. Studio creates compressed copies up to 1920 pixels on the long side. Keep your originals.
3. In Photo library, give each photo alternative text and optionally a caption. Adjust focus with the two sliders. Replacing a photo changes every use. Detach it from a set to keep it in the library.
4. Select a cover, order the photos and write the introduction. Choose a colour pair or From photograph. The latter estimates a dominant hue, puts the background opposite it and uses the original hue for accents. Neutral images use a fallback. Fixed palettes retain the selected 180-degree hue relationship and adapt the ambient light. This affects the page styling only.
5. Enable Include in website for finished sets. The first public collection supplies the gallery cover and Explore thumbnail. In Pages & links choose the other page images and colour directions, revise introductions and review external HTTPS links. Clear a link to hide it.
6. Preview the result, including Phone view. Export website downloads a portable homepage for review. Transfer approved edits to the source files before building the visitor release.

## Metrics

Studio opens on a dashboard of weekly readings: email and text subscribers, social following (Instagram, TikTok, X, Twitch), site visits and booking inquiries. Add one reading per week; blank fields reuse the previous numbers. KPI cards compare the latest week with the one before, the trend chart switches between series, and Export CSV produces a spreadsheet-ready file. Readings are stored only in this browser, separately from the site draft, so a site backup does not include them — export a CSV if you need a copy. Sample readings are shown until you add your first real one.

## Newsletter

Keep `booking.html` and `newsletter.html` from the same build beside Studio and the exported homepage. Studio opens these pages in separate tabs. The newsletter uses sample data when opened directly as a local file. The [project README](../README.md#hosted-newsletter) lists the same-origin service the hosted signup needs.

## Storage and privacy

Drafts use IndexedDB in the current browser. Local file storage may be unavailable or cleared. Check for Saved locally and keep private JSON backups. Use Backups and Restore backup to transfer your whole draft. Restore replaces the active draft after confirmation. A normal export omits the editor, unused library images and unpublished collections. An image shared with a public page or set is still included. The gate is an age acknowledgement. All embedded content can be extracted by someone who has the file.

## Boundaries

Use sample details in the booking request and inline newsletter signup previews. The metrics dashboard contains manually entered readings. Keep Studio, draft backups and metrics exports private.
