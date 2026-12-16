# Makayla Moon | Editorial site and Studio

The two browser files work locally. Open them in a current desktop Chromium browser. Keep the previous layout and a private backup of your work.

## Update the website

1. Open Makayla-Moon-Studio.html. Keep one editing tab open. Use Backups to download a private JSON file before making major changes.
2. Choose Collections and select a set or create one. New sets start as drafts. Add JPEG, WebP or PNG files or choose photos from the library. Studio creates compressed copies up to 1920 pixels on the long side. Keep your originals.
3. In Photo library, give each photo alternative text and optionally a caption. Adjust focus with the two sliders. Replacing a photo changes every use. Detach it from a set to keep it in the library.
4. Select a cover, order the photos and write the introduction. Choose a colour pair or From photograph. The latter estimates a dominant hue, puts the background opposite it and uses the original hue for accents. Neutral images use a fallback. Fixed palettes retain the selected 180-degree hue relationship and adapt the ambient light. This affects the page styling only.
5. Enable Include in website for finished sets. The first public collection supplies the gallery cover and Explore thumbnail. In Pages & links choose the other page images and colour directions, revise introductions and review external HTTPS links. Clear a link to hide it.
6. Preview the public result, including Phone view. Export website downloads a complete HTML file. Inspect that file before sharing. Uploading or deploying it is a separate operation.

## Metrics

Studio opens on a dashboard of weekly readings: email and text subscribers, social following (Instagram, TikTok, X, Twitch), site visits and booking inquiries. Add one reading per week; blank fields reuse the previous numbers. KPI cards compare the latest week with the one before, the trend chart switches between series, and Export CSV produces a spreadsheet-ready file. Readings are stored only in this browser, separately from the site draft, so a site backup does not include them — export a CSV if you need a copy. Sample readings are shown until you add your first real one.

## Newsletter

Keep newsletter.html next to your exported website. In local previews it sends nothing. For signup, use the Makayla Moon Newsletter server package at the same HTTPS origin and place the exported visitor file at public/index.html. Keep Studio and private drafts off the public server.

## Storage and privacy

Drafts use IndexedDB in the current browser. Local file storage may be unavailable or cleared. Check for Saved locally and keep private JSON backups. Use Backups and Restore backup to transfer your whole draft. Restore replaces the active draft after confirmation. A normal export omits the editor, unused library images and unpublished collections. An image shared with a public page or set is still included. The gate is an age acknowledgement. All embedded content can be extracted by someone who has the file.

## Boundaries

The existing photos, creative copy and palettes are placeholders. Review rates, terms, availability, links and photography with the owner before launch. The request, calendar and email screens remain demonstrations. Use sample details only. The metrics dashboard holds only numbers you type in; no account service, server, analytics feed, live delivery or automatic deployment is connected. The single-file format embeds assets upfront. Keep releases small. For production hosting, consider serving appropriately sized image variants separately.

## Rebuild

Run **python build.py** with Python 3.11 or newer from this folder. It writes both portable HTML files and a source archive under dist. An optional first argument selects a different output directory. No package installation or external services are required.

- content.json and media contain the initial content. Browser changes belong to the local draft and exported files.
- index.html, site.js and site.css contain the shared visitor layout. editorial.js and editorial.css implement the collections and lighting.
- shared.js handles colour analysis for both experiences. studio.html, studio.css and studio.js contain the local editor.
- build.py inlines the template, fonts, scripts and photos. Open the built files, since the source templates require this step.
- OFL files accompany Cormorant Garamond and Inter. Photography and brand assets are from the supplied project.
