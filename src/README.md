# Creator Studio editing guide

Run `python -I tools/build.py` from the repository root, then open `dist/studio.html` in a current desktop Chromium browser. The [project README](../README.md) covers builds and the [project plan](../PLAN.md) covers publishing and reconciling approved Studio edits with Git.

## Update the website

1. Keep one Studio tab open. Use Backups to download a private JSON file before making major changes.
2. Choose Collections and select a set or create one. New sets start as drafts. Add JPEG, WebP or PNG files or choose photos from the library. Studio creates compressed copies up to 1920 pixels on the long side. Keep your originals.
3. In Photo library, give each photo alternative text and optionally a caption. Adjust focus with the two sliders. Replacing a photo changes every use. Detach it from a set to keep it in the library.
4. Select a cover, order the photos and write the introduction. Choose a colour pair or From photograph. The latter estimates a dominant hue, puts the background opposite it and uses the original hue for accents. Neutral images use a fallback. Fixed palettes retain the selected 180-degree hue relationship and adapt the ambient light. This affects the page styling only.
5. Enable Include in website for finished sets. The first public collection supplies the gallery cover and Explore thumbnail. In Pages & links choose the other page images and colour directions, revise introductions and review external HTTPS links. Clear a link to hide it.
6. Preview the result, including Phone view. Export website downloads a portable homepage for review. Transfer approved edits to the source files before building the visitor release.

## Published content

Published gallery, Public links and Services open on a sign-in prompt. After you sign in, add, edit or remove items, keep a draft, or publish. Visitors see published items only, and a failed save is reported rather than shown as live.

## Linked pages

Keep `booking.html` from the same build beside Studio and the exported homepage. Studio opens it in a separate tab.

## Storage and privacy

Drafts use IndexedDB in the current browser. Local file storage may be unavailable or cleared. Check for Saved locally and keep private JSON backups. Use Backups and Restore backup to transfer your whole draft. Restore replaces the active draft after confirmation. A normal export omits the editor, unused library images and unpublished collections. An image shared with a public page or set is still included. The gate is an age acknowledgement. All embedded content can be extracted by someone who has the file.

## Boundaries

A preview build sends nothing, so use sample details in the booking request preview. A release build emails the request to Makayla. Keep Studio and draft backups private.
