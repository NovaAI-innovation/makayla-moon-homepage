# Makayla Moon · Lyra

The Makayla Moon editorial site, with a booking request preview, Moon Letters and [Creator Studio](https://novaai-innovation.github.io/makayla-moon-homepage/studio.html). See [PLAN.md](PLAN.md) for release priorities and [AGENTS.md](AGENTS.md) for canonical paths and project conventions.

The current visitor site is on [GitHub Pages](https://novaai-innovation.github.io/makayla-moon-homepage/).

## Layout of this repo

```
dist/                                            build output (gitignored)
src/                                             generator sources
  site.js site.css         homepage layout, chapter links and history
  services.js              shared service IDs, rates, conditions and terms
  booking.html             request preview, built with booking-script.js
  editorial.js/.css        collections + colour-from-photograph scenes
  shared.js                colour sampling used by site and studio
  studio.html/.js/.css     the Studio editor
  content.json             copy, links, page slots, photo library, collections
  media/                   original artwork, webfonts, menu tiles and thumbnails
  index.html               page shell with content, stylesheet and script hooks
  newsletter.html          standalone signup with embedded fonts and mark
  OFL-*.txt                font licences, embedded into the pages
look/                                            the "Lyra" identity layer
  looks.css looks.js       look-specific layout + masthead/hero functions
  Makayla-Moon-Canonical.png  approved crest used in the generated pages
  Lyra.svg Lyra.png        original Lyra vector and gold-relief render
  gold.js                  shared crest shader (carve() in JS)
  reference/               sibling crests (Eclipse, Diadem, Cygnus) for family consistency
tools/
  build.py                 src/ + look/  ->  dist/ (stdlib only)
  thumbs.py                refresh thumbnails and menu tiles after photo changes (Pillow)
  carve.py                 SVG  ->  gold-relief PNG (needs playwright)
tests/
  check_index.py           gate, chapter navigation, forms and scroll snapping
  check_studio.py          metrics, backup compatibility and export round trip
  check_audit.py           booking, navigation and signup regressions with local fixtures
  check_deep.py            interrupted entry, time zones and inquiry requirements
  shoot.py                 preview screenshots into preview/
tools/patches/                                   retired newsletter migration (no-op)
preview/                                         screenshots of the built site
plugins/                                         independent plugin metadata, outside the site build
.github/workflows/pages.yml                      visitor build and Pages deployment
.nojekyll                                        legacy Pages rollback support
```

Each site page has one versioned template in `src/`. To generate all four pages for local use, run this command and open the results in `dist/`.

```sh
python -I tools/build.py
```

For a Pages release, run `python -I tools/build.py dist/visitors --visitors` with a fresh output folder. The build rejects extra files. All four pages and their `src/media/` subtree ship together. See [PLAN.md](PLAN.md) for the layout. If you replace a source WebP, run `python -m pip install Pillow`, then `python tools/thumbs.py` before rebuilding. Keep the originals and both sets of derivatives together in source control. The build copies only the tiles used by the current menu.

Design references stay outside the visitor bundle. These include [the early crescent](src/media/crescent.png), the [gate](look/Lyra-gate.png), [mast](look/Lyra-mast.png), [Moonrise](look/Lyra-moonrise.png) and [header](look/Makayla-Moon-Header.png) studies, and the [concept](look/concepts/) and [Moonrise](look/moonrise/) renderers and proofs. The masthead uses the canonical crest and `look/silk-left.png` and `look/silk-right.png`.

To regenerate the original Lyra relief from `look/Lyra.svg`:

```sh
python tools/carve.py          # look/Lyra.png (needs: pip install playwright)
```

## The site itself

The site uses relative page links and six homepage fragments in order, `#home`, `#platforms`, `#gallery`, `#services`, `#etiquette` and `#letters`. The menu and chapter markers use the same list in `src/site.js`. Entry and history restoration use the current fragment. Empty and unknown fragments resolve to Home without adding a history entry. Booking and newsletter links open their respective HTML pages. No redirect rules or server rewrites are needed.

| Page | Purpose |
| --- | --- |
| `index.html` | Home, Platforms, Gallery, Services, Etiquette and Moon Letters. Photos load from relative paths. The inline signup is a preview. |
| `booking.html` | Three-step preview and sample receipt. Links use stable `?service=0` through `?service=18` IDs. Keep existing IDs when reordering rows. |
| `newsletter.html` | Email and SMS signup, confirmation and unsubscribe. File preview uses sample data. HTTP requires the service described below. |
| `studio.html` | Anyone with the URL can open Creator Studio. Edits and metrics stay in that browser profile. Exporting a homepage does not change the live site. The local build is at `dist/studio.html`. |

### Studio exports

Studio exports a portable `index.html` with photographs and fonts embedded. To test the linked pages in that preview, keep copies of `booking.html` and `newsletter.html` beside it. Transfer approved edits to `src/content.json` and `src/media/` so future builds include them. The reconciliation steps are in [PLAN.md](PLAN.md#reconcile-studio-edits-with-git).

## Notes

- The page is an age-gated (18+) adult-content concept; entry requires confirming age in the browser.
- For a local comparison, open `index.html?rates=1` to try direct links to platforms and rates after entry. Default navigation is unchanged. The switch assigns no visitors and tracks no events.
- Fonts: Cormorant Garamond and Inter, SIL Open Font License 1.1 (licence text embedded in each page).
- Booking never sends a request, reserves time or takes payment. Use sample details. A configured hosted newsletter can send real messages.
- Studio drafts live in the browser. Download a backup before switching browser or device.

## Local preview

```sh
python -m http.server 8080 --directory dist/visitors
```

Build the visitor bundle first, then visit [the local site](http://localhost:8080/). Static HTTP shows signup as unavailable. Open `dist/visitors/newsletter.html` directly as a file for the sample form.

### Hosted newsletter

The server is outside this repository. The browser expects these same-origin routes under `/api/newsletter/`, even when the site is served from a subdirectory.

- `GET config` supplies a `channels` array containing `email`, `sms` or both, consent text for `adult` and each enabled channel, and a numeric or nonblank string `version`. It can supply `sender` text. An empty array closes signup. Missing or invalid configuration offers a retry.
- `POST subscribe` sends `adult`, `version` and only the requested channels, each with `address` and `consent`. The client expects a successful JSON response with `failed: []` when no channel failed. For HTTP 200 or 502 with failed channel names, it excludes the other accepted channels from retries. Verify this convention against the actual provider before use.
- Confirmation and opt-out links use `#confirm/<token>` and `#stop/<token>`. The corresponding POST sends the token on user action and expects the affected `channel` back. Verify delivery, link expiry, independent opt-outs, sender details, privacy terms and retention in staging before promotion.

## Verification

```sh
python -m pip install playwright
python -m playwright install chromium firefox webkit
python -I tools/build.py
python -I tools/build.py dist/visitors --visitors
python -I tests/check_index.py     # homepage navigation, scrolling and signup preview
python -I tests/check_studio.py    # metrics, backups and export round trip
python -I tests/check_audit.py --visitors  # published file set, links, history and simulated responses
python -I tests/check_deep.py      # interrupted entry, Edmonton timing and flexible inquiries
python -I tests/shoot.py           # refresh preview/
```
