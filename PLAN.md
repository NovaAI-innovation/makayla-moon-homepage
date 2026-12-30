# Makayla Moon website plan

[AGENTS.md](AGENTS.md) defines project conventions and [README.md](README.md) covers local operations.

## Current state

- Owner-approved masthead variant A removes the silk ribbon while preserving the crest, hero crop and navigation; original silk assets remain.

- The Python build generates a five-section, age-gated homepage and a booking request form. Default builds are preview-only. The first release sends structured requests through EmailJS only; live template and delivery checks are pending.
- Builds use `src/content.json` and `src/media/` for seed content. API-enabled builds read published Gallery, Links and Services data from the Worker. Studio retains local drafts and exports alongside the protected CMS.
- This revision removes the optional Support outlet from the homepage, content model and Studio. Rates and deposit terms remain informational. Reconsidering payments requires a separate owner decision.
- Chapter snapping uses native CSS on the homepage. Reduced-motion and short viewports use ordinary scrolling.
- GitHub Pages uses GitHub Actions. The published site includes Creator Studio at `studio.html`. The editor opens with public content or the draft already saved in that browser.
- The Moon Letters chapter and standalone newsletter page are removed entirely, including legacy confirmation and opt-out links (D14). The homepage has five chapters.
- The separate TypeScript Cloudflare Worker supports protected Studio CMS and public collection reads. Browser fixture tests passed for all three CMS collections, and migrations 004–008 passed a disposable PostgreSQL dry run. These results do not establish staged persistence or real OTP. Booking does not submit to the Worker; the booking database, inbox, automation, reminders and product metrics are outside the first release. Free plans are a strategy, not a capacity guarantee.
- Supabase setup (2026-12-27): backend `src/store/migrations/001_init.sql` applied to seven new tables. In the same transaction, enabled RLS and revoked all table grants from PUBLIC, anon, authenticated and service_role, then granted service_role SELECT on all seven, INSERT except on studio_user, UPDATE on booking_request, reminder, idempotency_key and content_item, and DELETE only on content_item. These additional controls must be included when reproducing the migration. Post-commit permissions verified; service-role booking and event inserts rolled back after testing. Direct booking reads denied to both client roles. For subsequent migrations and integration evidence see Stories 2.3 and 3.1–3.3.

## Visitor release

Release evidence and open checks are tracked in [Story 7.3](.a0proj/_bmad-output/implementation-artifacts/story-7.3.md). The gallery comparison has 20 exact matches and one unverified predecessor photo; a local count of 21 is not proof of parity. Staging must still verify owner sign-in, durable CMS publication and access denial, plus separately authorized EmailJS delivery.

First-release checks (owner decision, 2026-12-27):

- Compare the gallery with makaylamoon.com and verify all 21 distinct live photos open on desktop and mobile.
- Confirm the booking form shows “replies typically sent within 24 hours” before submission on both layouts. This is typical guidance, not an SLA. Do not track direct email. Record both checks in the Story 7.3 parity report.

Build from a clean checkout into a fresh directory with `python -I tools/build.py dist/visitors --visitors`. Verify it with `python -I tests/check_audit.py --visitors`. `tests/check_deep.py` fails at its spring-forward fixture on a Chromium whose time-zone data has no daylight-saving rule for America/Edmonton; that failure also occurs on the untouched baseline tree and is not a site regression. The [Pages workflow](.github/workflows/pages.yml) publishes the contents of that directory on pushes to `main`. The current build contains 19 files.

```text
dist/visitors/                    # publish the contents at the site root
├── index.html
├── booking.html
├── studio.html
└── src/
    └── media/
        ├── fern.png
        ├── 00.webp–09.webp        # ten full-size photos
        └── tiles/
            └── 00, 01, 03, 05, 07.webp  # five menu tiles
```

The build embeds fonts, thumbnails, styles, scripts and brand graphics. Deploy from a clean GitHub Actions artifact that includes only the tree above. Derive the expected photo filenames from the newly reviewed public content when collections change. Keep source JSON, templates, `look/`, audit outputs, drafts and backups outside the artifact. Checked-in files remain visible through the public GitHub repository.

Keep the [Pages publishing source](https://github.com/NovaAI-innovation/makayla-moon-homepage/settings/pages) set to GitHub Actions. The repository root has no generated homepage. After deployment, check the homepage, booking, Studio and gallery assets. Confirm that `src/studio.html` and `src/content.json` return `404` on Pages. For rollback, redeploy the last working Actions release.

## Reconcile Studio edits with Git

1. Open the existing browser profile on the same Studio URL or file path. Download a private backup from **Backups**. Retain the originals of any photos added in Studio.
2. Compare the saved draft with `src/content.json`. Transfer approved copy, links, public collection order, captions, alt text, crops and palette choices to that file. Add approved photo files to `src/media/`, keep their references consistent and run `python tools/thumbs.py` to regenerate derivatives. Keep drafts private.
3. Review the Git diff and build a fresh visitor bundle. Compare it with the Studio preview and verify homepage links, gallery images, booking preview. Publish only after the approved edits are represented in Git and the rebuilt visitor pages match the approved result.

Use this manual handoff first. If it becomes frequent, consider a dedicated export of approved content and photos from Studio that can be reviewed and applied as a Git change.
