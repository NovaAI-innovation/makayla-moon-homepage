# Makayla Moon · Lyra

The fourth homepage variant, matching the Maison, Prive and Signature family — plus the pieces the family didn't have: the full Moon Letters signup flow and the Creator Studio authoring tool.

## Live

- Site: https://novaai-innovation.github.io/makayla-moon-homepage/
- Studio: https://novaai-innovation.github.io/makayla-moon-homepage/studio.html

## Layout of this repo

```
index.html  studio.html  newsletter.html  booking.html    generated pages
dist/                                            build output (gitignored)
src/                                             generator sources
  site.js site.css         shared visitor layout
  services.js              shared service IDs, rates, conditions and terms
  booking.html             request preview, built with booking-script.js
  editorial.js/.css        collections + colour-from-photograph scenes
  shared.js                colour sampling used by site and studio
  studio.html/.js/.css     the Studio editor
  content.json             copy, links, page slots, photo library, collections
  media/                   original artwork, webfonts, menu tiles and thumbnails
  index.html               page shell (@@DATA@@ / @@STYLE@@ / @@SCRIPT@@ hooks)
  newsletter.html          standalone signup with embedded fonts and mark
  OFL-*.txt                font licences, embedded into the pages
look/                                            the "Lyra" identity layer
  looks.css looks.js       look-specific layout + masthead/hero functions
  Lyra.svg                 crest vector
  Lyra.png                 crest rendered by tools/carve.py (gold relief)
  gold.js                  shared crest shader (carve() in JS)
  reference/               sibling crests (Eclipse, Diadem, Cygnus) for family consistency
tools/
  build.py                 src/ + look/  ->  dist/ (stdlib only)
  thumbs.py                refresh thumbnails and menu tiles after photo changes (Pillow)
  carve.py                 SVG  ->  gold-relief PNG (needs playwright)
tests/
  check_index.py           18 functional checks against dist/index.html
  check_studio.py          22 checks incl. metrics + export round trip
  check_audit.py           booking, navigation and signup regressions with local fixtures
  check_deep.py            interrupted entry, time zones and inquiry requirements
  shoot.py                 preview screenshots into preview/
patches/                                         historical one-shot edits, kept for provenance
preview/                                         screenshots of the built site
.nojekyll                                        serve dist files as-is on Pages
```

The deployable pages at the repo root **are generated** — regenerate them, don't hand-edit:

```sh
python tools/build.py          # writes dist/
# then copy dist/*.html to the repo root when publishing
```

For a visitor-only build, run `python -I tools/build.py visitors --visitors` into a fresh folder. Copy its three pages and `src/media/` together. Keep Studio, drafts and backups private. Hosting the entire repository or the development build also serves Studio. The root pages use the same paths in this repository. If you replace a source WebP, run `python -m pip install Pillow`, then `python tools/thumbs.py` before rebuilding. Keep the originals and both sets of derivatives together in source control.

The crest can be re-rendered after edits to `look/Lyra.svg`:

```sh
python tools/carve.py          # look/Lyra.png (needs: pip install playwright)
```

Both are deterministic: rebuilding from unchanged sources reproduces the committed pages byte-for-byte.

## The site itself

| Page | Purpose |
| --- | --- |
| `index.html` | Home, Platforms, Gallery, Services, Etiquette and Moon Letters. A nonempty HTTPS Support link in Studio or `src/content.json` enables a seventh section. Photos load from relative paths. The inline signup is a preview. |
| `booking.html` | Three-step preview and sample receipt. Links use stable `?service=0` through `?service=18` IDs. Keep existing IDs when reordering rows. |
| `newsletter.html` | Email and SMS signup, confirmation and unsubscribe. File preview uses sample data. HTTP requires the service described below. |
| `studio.html` | Creator Studio — a **Metrics** dashboard (weekly audience readings, KPI cards, series trend chart, CSV export), plus the CMS: edit collections, captions, alt text, page images, colour direction, page copy and platform links; preview (incl. phone view) and export the website. Drafts and readings live in the browser (IndexedDB); nothing is uploaded. Exports include the `#letters` section. |

### Studio exports

Studio exports a portable `index.html` with its photographs and fonts embedded. Replace the homepage in a copy of the visitor build. Edit booking copy in `src/content.json` and rebuild the companion page separately. Include `booking.html` and `newsletter.html` beside it to use those linked pages. The exported `#letters` form remains a preview.

## Notes

- The page is an age-gated (18+) adult-content concept; entry requires confirming age in the browser.
- For a local comparison, open `index.html?rates=1` to try direct links to platforms and rates after entry. Default navigation is unchanged. The switch assigns no visitors and tracks no events.
- Fonts: Cormorant Garamond and Inter, SIL Open Font License 1.1 (licence text embedded in each page).
- Booking never sends a request, reserves time or takes payment. Use sample details. A configured hosted newsletter can send real messages.
- Studio drafts live in the browser. Download a backup before switching browser or device.
- The crest ("Lyra") matches the family of the sibling variants; visual tuning of it is planned separately.

## Local preview

```sh
python -m http.server 8080
```

Visit `http://localhost:8080/`. Static HTTP alone shows signup as unavailable. Open `newsletter.html` directly as a file for the sample form.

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
python -I tests/check_index.py     # 18/18
python -I tests/check_studio.py    # 22/22 incl. metrics + export round trip
python -I tests/check_audit.py     # file, loopback HTTP and simulated responses
python -I tests/check_deep.py      # interrupted entry, Edmonton timing and flexible inquiries
python -I tests/shoot.py           # refresh preview/
```
