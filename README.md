# Makayla Moon · Lyra

The Makayla Moon editorial site, with a booking request preview and [Creator Studio](https://novaai-innovation.github.io/makayla-moon-homepage/studio.html). See [PLAN.md](PLAN.md) for release priorities and [AGENTS.md](AGENTS.md) for canonical paths and project conventions.

The current visitor site is on [GitHub Pages](https://novaai-innovation.github.io/makayla-moon-homepage/).

## Layout of this repo

```
dist/                                            build output (gitignored)
src/                                             generator sources
  pages/                   one shell per route: index, booking, studio
  partials/home/           home, platforms, gallery, services, etiquette, footer markup
  scripts/home/            entry, chapters, gallery, layout, navigation, panels
  scripts/booking/         three-step request preview
  scripts/studio/          the Studio editor
  scripts/shared/          content data, escaping helpers, service IDs and rates
  styles/                  base, home, editorial, booking and studio stylesheets
  content.json             copy, links, page slots, photo library, collections
  media/                   original artwork, webfonts, menu tiles and thumbnails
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
  check_index.py           gate, retained chapters and navigation
  check_studio.py          tabs, backup compatibility and export round trip
  check_audit.py           booking, navigation and published-file regressions with local fixtures
  check_deep.py            interrupted entry, time zones and inquiry requirements
  shoot.py                 preview screenshots into preview/
preview/                                         generated screenshots (gitignored)
outputs/                                         generated audit artifacts (gitignored)
plugins/                                         independent plugin metadata, outside the site build
.github/workflows/pages.yml                      visitor build and Pages deployment
.nojekyll                                        legacy Pages rollback support
```

Each site page has one versioned template in `src/`. Generate the three pages on demand with the command below and open the results in `dist/`. Built HTML, copied media and audit snapshots are temporary artifacts. Historical audit and design implementations are archived outside the active repository.

```sh
python -I tools/build.py
```

For a Pages release, run `python -I tools/build.py dist/visitors --visitors` with a fresh output folder. The build rejects extra files. All three pages and their `src/media/` subtree ship together. See [PLAN.md](PLAN.md) for the layout. If you replace a source WebP, run `python -m pip install Pillow`, then `python tools/thumbs.py` before rebuilding. Keep the originals and both sets of derivatives together in source control. The build copies only the tiles used by the current menu.

Owner-approved masthead variant A places the canonical crest over the hero without the mirrored silk ribbon. The original silk assets remain in `look/` for reference. The original vector, crest rendering tools and sibling crest references remain available for identity work.

To regenerate the original Lyra relief from `look/Lyra.svg`:

```sh
python tools/carve.py          # look/Lyra.png (needs: pip install playwright)
```

## The site itself

The site uses relative page links and five homepage fragments in order, `#home`, `#platforms`, `#gallery`, `#services`, `#etiquette`. The removed Moon Letters chapter and `newsletter.html` are no longer built or linked; the retired `#letters` fragment resolves to Home. The menu and chapter markers use the same list in `src/scripts/home/chapters.js`;
the five chapter fragments are assembled from `src/partials/home/` in the same order. Entry and history restoration use the current fragment. Empty and unknown fragments resolve to Home without adding a history entry. Booking links open their own HTML page. No redirect rules or server rewrites are needed.

| Page | Purpose |
| --- | --- |
| `index.html` | Home, Platforms, Gallery, Services and Etiquette. Photos load from relative paths. |
| `booking.html` | Three-step preview and sample receipt. Links use stable `?service=0` through `?service=18` IDs. Keep existing IDs when reordering rows. |
| `studio.html` | Anyone with the URL can open Creator Studio. Edits stay in that browser profile. Exporting a homepage does not change the live site. The local build is at `dist/studio.html`. |

### API-enabled local checks

The table above describes the default build. With a separate local Worker running, `python -I tools/build.py --api=http://127.0.0.1:8787 dist/local-api` produces an API-enabled build. Serve that directory on loopback. Booking does not write to the Worker. Default and visitor builds are preview-only; a separately configured candidate can use `--emailjs-public=SERVICE_ID,TEMPLATE_ID,PUBLIC_KEY` with an approved fixed-recipient template. Use `tests/check_booking_email.py` to exercise the flow without sending email. Studio's protected CMS tabs require a session. Browser drafts remain local. Real owner OTP is not yet verified.

After a default `python -I tools/build.py`, run `python tests/check_studio.py` and `python tests/check_studio_session.py`. The latter mocks API responses, including expired sessions; it cannot verify email delivery or server revocation.

### Studio exports

Studio exports a portable `index.html` with photographs and fonts embedded. To test the linked pages in that preview, keep a copy of `booking.html` beside it. Transfer approved edits to `src/content.json` and `src/media/` so future builds include them. The reconciliation steps are in [PLAN.md](PLAN.md#reconcile-studio-edits-with-git).

## Notes

- The page is an age-gated (18+) adult-content concept; entry requires confirming age in the browser.
- For a local comparison, open `index.html?rates=1` to try direct links to platforms and rates after entry. Default navigation is unchanged. The switch assigns no visitors and tracks no events.
- Fonts: Cormorant Garamond and Inter, SIL Open Font License 1.1 (licence text embedded in each page).
- Booking never sends a request, reserves time or takes payment. Use sample details.
- Studio drafts live in the browser. Download a backup before switching browser or device.

## Local preview

```sh
python -m http.server 8080 --directory dist/visitors
```

Build the visitor bundle first, then visit [the local site](http://localhost:8080/).

## Verification

```sh
python -m pip install playwright
python -m playwright install chromium firefox webkit
python -I tools/build.py
python -I tools/build.py dist/visitors --visitors
python -I tests/check_index.py     # gate, retained chapters and navigation
python -I tests/check_studio.py    # tabs, backups and export round trip
python -I tests/check_audit.py --visitors  # published file set, links, history and in-page panels
python -I tests/check_deep.py      # interrupted entry, Edmonton timing and flexible inquiries (fails where Chromium lacks Edmonton DST data, see PLAN.md)
python -I tests/shoot.py           # refresh preview/
```
