# f002: MM-OH: payments, Creator Studio, and motion

> Generated from the PandaOS work record. The record is authoritative:
> editing this file changes nothing. Re-export to update it.

Status: active
Plan: finalized 2026-12-16T01:54:54.458Z

## Objective

Replace the retired booking surface with two payment gateways (Stripe card and Web3 on-chain) where the Stripe path quietly unlocks the creator’s private email and SMS updates; grow Creator Studio with draft-safety, quality and letters features; and add a subtle, reduced-motion-aware motion layer across the snap-frame homepage and standalone pages — all shipped as independently releasable slices on the existing deterministic build.

## Problem

The booking section has moved away, leaving a dead slot and dead links on the homepage; there is no way to accept payment; the studio lacks draft safety, quality checks and a letters tooling; and the UI has no orchestrated motion, state changes are instant, and motion work must respect the mandatory scroll-snap frame structure.

Scale: epic

Plan document lives in the PandaOS plans folder for this project: C:/Users/casey/.pandaos/projects/84832758-801f-4649-b194-708f7ca847e8/plans/. The plan is presented in the Progress panel via progress_open(f002). result_card is not available in the Plan phase; the plan is handed over through the panel and the file path above.

## Out of scope

- The booking destination itself (moved elsewhere by the creator) — only the slot freeing and stub are in scope.
- Real blockchain contract development — no custom smart contracts; existing chains and processors only.
- Changing the site’s static GitHub Pages hosting for the main site.
- Public marketing of the supporters gate anywhere on public pages.
- Analytics or tracking on the public site (CSP stays no-network on index.html).
- Multi-look management and merch marketplace (backlog).
- Backend for the public newsletter beyond what exists (the /api/newsletter/ pattern is referenced but building the full newsletter backend is only in scope where the payments backend choice requires the patrons/segment store).
- Changing the age gate or removing the 18+ confirmation.

## Risks

- Stripe’s restricted-business rules cover adult content and services; the account (and the gate with it) can be terminated. The supporter product must be framed as general creator updates and reviewed against Stripe’s restricted list before live keys — and a processor-only fallback for the gate must stay possible.
- Client-side ‘paid’ flags (Stripe redirect params, crypto page state) are forgeable; any unlock built on them is fake. Confirmation only from signed webhooks, processor confirmation, or server-side chain checks.
- Everything in the built pages is view-source-readable (fonts, photos, JS are inlined); any secret committed or inlined ships publicly. Only publishable keys may appear in output.
- The homepage’s no-network CSP is a stated guarantee (self-contained, offline-capable). Embedding payment scripts on index.html breaks it; payment code lives only on the standalone pages with their own scoped CSP.
- Motion on a mandatory scroll-snap page can fight the snap (jank, hijacked wheel) and add CLS/INP cost on a page that is already ~8 MB. Transform and opacity only, IntersectionObserver only, reduced-motion honoured.
- IndexedDB v2→v3 migration can orphan existing Studio drafts; migration must be tested against a v2 store and restore must be backup-first.
- check_studio.py’s 22 checks (including export round trip) can break when new sections, pages, or IndexedDB fields are added — every Studio slice must re-run the full suite.
- SMS consent: payment does not equal SMS consent. The gate must still capture explicit opt-in (double opt-in) or you ship a compliance bug.
- Booking removal SEO: external links to booking.html will 404 without a meta-refresh stub and canonical; GitHub Pages cannot 301.
- The quiet gate must never appear in Studio exports, the sitemap, or public marketing copy — a build-time grep test is required to prove it.

## Details

### Architecture: Where the work lands: generator pipeline and CSP isolation

## Shape

The build is `python tools/build.py` → `dist/` → copy to repo root. All new pages follow the `newsletter.html` pattern: standalone, snap disabled, their own CSP.

### Files touched

- `src/site.js` — remove #booking section, add payments frame, reroute nav/CTAs
- `src/content.json` — new copy slots for the payments frame
- `src/pay-card.html` — Stripe Checkout gateway page (standalone)
- `src/pay-crypto.html` — Web3 gateway page (standalone)
- `src/booking.html` — replaced with a minimal “moved” stub
- `tools/build.py` — emit the new pages
- `tests/check_index.py` — updated expectations (frame count, nav links)
- `tests/check_pay.py` — new: page existence, CSP directives, age-gate presence, no secrets in output
- `tests/check_studio.py` — new checks for Studio slices
- `look/` — untouched

### CSP isolation

`index.html` keeps its no-network CSP. `pay-card.html` and `pay-crypto.html` declare per-page CSPs allowing only the payment origins they need (e.g. `js.stripe.com`, processor domains). The homepage’s offline guarantee is never compromised.

### Determinism

Rebuilding from unchanged sources must reproduce the committed pages byte-for-byte. Every new page is generated, never hand-edited.

### Architecture: The quiet gate: verified enrollment flow

## Flow

```
Visitor → pay-card.html → Stripe hosted Checkout → pay (test/live)
  → Stripe webhook (checkout.session.completed, signed)
  → Edge function verifies signature + idempotency
  → Insert/update patrons record (email, phone?, consent state)
  → Double-opt-in email + SMS consent capture
  → On confirmed: mark active
  → On refund/chargeback: revoke
```

### Preview mode

When no backend is connected, the flow mirrors `newsletter.html`: a clearly labelled local-preview mode with no real charges and no server calls.

### Invisibility

The gate path is unlinked from nav, sitemap, and marketing copy. A `noindex` meta tag and robots disallow keep it out of search. A build-time grep proves the gate name never appears in public pages or Studio exports.

### Revocation

Refund or chargeback events trigger the same webhook handler to set `status: revoked` on the patrons record, immediately revoking access.

### Requirement: The scroll-snap motion contract

## Rules

1. **Transform and opacity only.** No layout-triggering properties (width, height, margin, padding, top, left). Zero CLS.
2. **IntersectionObserver only.** No scroll listeners that set `scrollTop`. The snap structure is the cornerstone — motion must ride it, not fight it.
3. **One-time per load.** Reveals play once when the frame first enters view, not on every snap pass-through.
4. **Timing budget.** Entry cascades ≤600 ms total. State-change feedback ≤200 ms. Anything longer reads as sluggish.
5. **Motion tokens.** Durations, easings, and distances are CSS custom properties in `:root` — one source of truth, reused by `studio.css`.
6. **Reduced-motion.** A single `@media (prefers-reduced-motion: reduce)` kill-switch collapses all motion to instant states. No meaning is carried by motion alone.
7. **Containment.** `contain: layout paint` on frames to bound reflow on the 8 MB page. `will-change` only on animating layers, removed after.
8. **INP guard.** No long tasks during reveals; keep JS off the main thread during scroll.

### User story: User stories

### Visitor paying by card
As a visitor, I can pay for a supporter pass with a credit card through a hosted Stripe Checkout page, and I see a clear confirmation when the payment succeeds.

### Supporter receiving updates
As a supporter, I pay once and start receiving Makayla’s occasional email and SMS updates without the purchase being visible on her public site. I can opt in to SMS with explicit consent and double opt-in.

### Creator in Studio
As the creator, I can draft Moon Letters updates locally, save named snapshots, restore any previous state, and run a pre-flight quality report before exporting the website.

### Reduced-motion visitor
As a visitor who prefers reduced motion, I see no animations, no shimmers, and no cascading reveals — the page is fully functional and readable at instant speed.

### Example: Webhook payload and patrons record

```json
// checkout session metadata (client-side)
{ "product": "supporter-pass", "tier": "moon-circle" }

// Stripe webhook event (server-side)
{
  "id": "evt_...",
  "type": "checkout.session.completed",
  "data": {
  "object": {
  "customer_email": "user@example.com",
  "metadata": { "product": "supporter-pass", "tier": "moon-circle" }
  }
  }
}

// patrons record (Postgres or equivalent)
{
  "id": "uuid",
  "email": "user@example.com",
  "phone": null,
  "sms_consent": "pending",
  "email_consent": "double-opt-in",
  "source": "stripe",
  "stripe_customer": "cus_...",
  "status": "active",
  "revoked_at": null
}
```

### Preview-mode fallback
When no backend is connected, the page stores a local flag (`localStorage`) and shows a clearly labelled “preview mode” banner — the same pattern `newsletter.html` uses.

### Verification: How to verify the work

### Build and determinism
- `python tools/build.py` produces byte-identical output on every run.
- `check_index.py` updated for the new frame count and nav links.
- `check_pay.py` verifies page existence, CSP headers, age-gate presence, and that no secrets appear in built output.
- `check_studio.py` still passes all 22 checks (including export round trip) after every Studio slice.

### Payment verification
- Stripe test-mode round trip with card `4242 4242 4242 4242`.
- Forged success redirect (must not unlock anything).
- Webhook replay (idempotent — second identical event ignored).
- Amount tampering on the crypto flow (must fail closed).
- Refund triggers revocation in the state machine.

### Leakage tests
- Grep built pages, sitemap, and Studio exports for the gate’s private name — zero matches.

### Motion and a11y
- Keyboard-only walkthrough (Tab, Enter, Escape, Page Up/Down).
- `prefers-reduced-motion` kills all motion; page is fully functional.
- Snap behaviour unchanged on wheel, touch, and keyboard.
- INP and CLS spot-checked via DevTools on the 8 MB page.

### Open question: Payment architecture forks

### Fork A: where does payment verification live?
- **Default:** preview-only for now (no real charges, clearly labelled). Real rails later.
- **If Supabase Edge Functions:** already connected to your PandaOS; Postgres `patrons` table; webhook endpoints; site stays on GitHub Pages.
- **If another serverless host:** Cloudflare Workers or Vercel functions — fine if you prefer; adds an account.
- **What changes:** the backend choice gates p3, p4, and p5. Preview mode works standalone.

### Fork B: Web3 rail
- **Default:** processor with hosted flow (simplest, webhook confirms).
- **Alternatives:** BTCPay Server (self-hosted, self-custody, needs the backend host from Fork A); direct wallet address + server verification (most control, most code).
- **What changes:** p5’s implementation path. Chain/asset choice is yours to name.

### Fork C: the quiet gate product
- **Default:** one-time supporter pass, private name “the Moon Circle”, price set by you.
- **Alternatives:** monthly/recurring patron subscription (needs renewal/lapse revocation); pay-what-you-want with a minimum (Stripe supports it natively).
- **What changes:** p3 and p4’s checkout metadata and webhook state machine.

### Open question: Site and Studio forks

### Booking redirect target
- **Default:** `booking.html` becomes a minimal “Booking has moved” stub with a meta refresh to `#home` and a canonical to the site URL. No invented destination.
- **What changes:** if you name the new booking destination, the stub redirects there instead.

### Studio boundary
- **Default:** Studio stays backend-free (IndexedDB, like today). Connected features (sync, gate dashboard, revenue import) stay in the backlog.
- **What changes:** if you want Studio connected, it requires a backend (ties to Fork A) and becomes a separate slice.

### Requirement: Team input: where proposals landed

Team input was gathered inline in the Plan phase. Each member’s proposals are in the chat log above, under their own name.

### Where it landed

- **Designer** — motion choreography in m2 and m3; pay-shell design tasks in p2; crest shimmer in m2.
- **UX Architect** — motion tokens as CSS custom properties; scroll-snap contract; CSS containment; frame-nav initiative in backlog.
- **UX Researcher** — state-change timing (≤200 ms); one-time reveals; usability-test backlog item.
- **SEO Specialist** — booking redirect mechanics (meta refresh + canonical); robots.txt for the gate; sitemap + JSON-LD backlog item; pre-flight checks list in s2.
- **Growth Hacker** — quiet-promotion boundary (private channels only); confirmation-email as the sole upsell surface; revenue-CSV + cadence-planner backlog items.
- **Brand Guardian** — voice rules for payments microcopy; private-only naming; quiet-page export exclusion.
- **Reviewer** — webhook signature/idempotency; no client-trusted confirmation; secrets policy; revocation on refund; abuse-testing tasks folded into payment slices.

### New standalone initiatives (backlog)

All future items are recorded as backlog notes (not required to ship the three tracks):

1. Crest motion identity — designer
2. Frame navigation rail — ux-architect
3. Sitemap, robots and Person JSON-LD — seo-specialist
4. Studio revenue readings import — growth-hacker
5. Studio content cadence planner — growth-hacker
6. Brand voice one-pager — brand-guardian
7. Usability test script — ux-researcher
8. View Transitions API page handoffs — ux-architect
9. Multi-look management in Studio — planner (repo exploration)
10. Merch showcase from plugins seed — planner (repo exploration)
11. WebP/AVIF build pipeline — planner
12. Studio undo/redo — planner

## Slices

### slot-free: Booking: free the slot, reroute links

Status: pending (stage: build)
Tasks: 0 done of 4

Acceptance: The rebuilt homepage has no booking section, no dead links remain (nav, CTAs, data-choice, contact modal), and tests/check_index.py passes with the updated section count.

#### build

- [ ] remove-booking: Remove the #booking section, its marker and copy slots from src/site.js and src/content.json; homepage becomes six frames
- [ ] reroute-nav-booking: Reroute the nav Booking button, services/etiquette CTAs and data-choice links in src/site.js to the new payments CTAs (or drop them)
- [ ] replace-src-booking: Replace src/booking.html with a minimal moved stub: meta refresh to #home, canonical to the site URL, no booking form

#### review

- [ ] update-tests-check: Update tests/check_index.py expectations (frame count, nav links, no booking.html references) and confirm byte-identical rebuild passes

### pay-shell: Payments frame: shell and gateway pages

Status: pending
Tasks: 0 done of 5
Depends on: slice slot-free

Acceptance: The freed slot renders a new payments section with two gateway CTAs; pay-card.html and pay-crypto.html exist as standalone snap-free pages with their own CSP, and check_index covers the new section.

#### design

- [ ] design-replacement: Design the replacement payments frame (kicker/em diptych: card vs on-chain) and the two standalone gateway page shells in the Lyra language, with idle/redirect/error states

#### build

- [ ] add-src-pay: Add src/pay-card.html and src/pay-crypto.html standalone shells (newsletter.html pattern, snap disabled) with per-page CSP allowing only the payment origins they need
- [ ] render-new-payments: Render the new payments frame in src/site.js with copy slots in content.json linking both pages
- [ ] extend-tools-build: Extend tools/build.py to emit the new pages and add tests/check_pay.py: page existence, CSP directives, age-gate presence, no secrets in output

#### review

- [ ] verify-homepage-csp: Verify homepage CSP still allows no network, rebuild is deterministic, and root published pages are refreshed

### stripe-card: Stripe: card payments via hosted Checkout

Status: pending
Tasks: 0 done of 4
Depends on: slice pay-shell, gate payments-backend, gate gate-product

Acceptance: A visitor can complete a card payment through Stripe-hosted Checkout for the defined product, and the site never sees card data; test mode works from the built pages.

#### design

- [ ] design-card-payment: Design the card payment flow states: redirect handoff, success return, cancel return (with brand-voice microcopy per brand-guardian)

#### build

- [ ] wire-hosted-stripe: Wire hosted Stripe Checkout on pay-card.html for the chosen product (Payment Link or session endpoint per the backend choice), publishable key only in page
- [ ] if-backend-chosen: If backend chosen: session endpoint + webhook with signature verification and idempotency; secrets in server env only (never in repo or built pages)

#### review

- [ ] test-mode-round: Test-mode round trip incl. cancel; attempt a forged success redirect (must not unlock anything); check live-key rollout is gated on test mode passing

### inner-gate: Supporters gate: quiet unlock on the Stripe path

Status: pending
Tasks: 0 done of 5
Depends on: slice stripe-card

Acceptance: A completing supporter is enrolled onto the private email+SMS update list without any public-facing marketing reference: the gate path is unlinked, noindex, absent from sitemap/marketing copy, and enrollment is verified server-side (or via the newsletter API when present).

#### design

- [ ] design-quiet: Design the quiet supporter experience: post-purchase confirmation, what they now receive, and the email+SMS consent step (double opt-in preserved)

#### build

- [ ] enrol-completing: Enrol completing supporters onto a private segment via webhook (patrons record → newsletter segment); preview mode mirrors newsletter.html when no backend
- [ ] create-robots-txt: Create robots.txt disallowing the gate path, keep it out of the sitemap/marketing copy, and add a build grep test proving the gate never appears in public pages or Studio exports
- [ ] add-revocation: Add revocation on refund/chargeback to the webhook state machine

#### review

- [ ] reviewer-verifies: Reviewer verifies unlock is server-verified only and revocable; SMS consent trail explicit; brand-guardian voice check on all private-channel copy

### crypto-gateway: Web3: on-chain payments

Status: pending
Tasks: 0 done of 4
Depends on: slice pay-shell, gate web3-rail, gate payments-backend

Acceptance: A visitor can pay on-chain via the chosen rail (processor or direct address) and the page confirms payment only from server/processor verification, with a clearly-labelled preview mode when no backend is connected.

#### design

- [ ] design-chain-page: Design the on-chain page: rail/asset presentation, address or widget, pending→confirmed states, in the Lyra language

#### build

- [ ] implement-chosen: Implement the chosen rail (processor hosted flow/API, or address + server verification) with confirmation only from server/processor
- [ ] add-clearly-labelled: Add a clearly-labelled preview mode when no backend/processor is connected (newsletter.html pattern)

#### review

- [ ] attempt-amount-asset: Attempt amount/asset tampering and client-side paid flags (must fail closed); verify CSP additions stay scoped to this page

### studio-drafts: Studio: draft snapshots and safe restore

Status: active (stage: build)
Tasks: 0 done of 3
Held by: 1a01cadf-2099-4683-af72-2a771c58a2e7

Acceptance: The Studio can save named snapshots of the working draft, restore any snapshot, and compare a backup file against the current draft before overwriting it.

#### build

- [ ] add-named-draft: Add named draft snapshots to the Studio IndexedDB store (v2→v3 migration keeping existing drafts)
- [ ] snapshot-list: Snapshot list + restore-with-confirmation in the Backups tab, plus backup-vs-current comparison before restore

#### review

- [ ] check-studio-py: check_studio.py passes incl. export round trip; migration tested against a v2 draft

### studio-preflight: Studio: pre-flight quality report

Status: active (stage: build)
Tasks: 0 done of 3
Held by: 9b42bda4-9430-4e0a-a6f4-f9019a17fba2

Acceptance: Preview gains a pre-flight report: broken internal links, missing alt text, missing page descriptions, heading-order issues are listed with jump-to-fix links.

#### build

- [ ] pre-flight-checker: Pre-flight checker in Preview: broken internal links, missing alt text, missing page descriptions, heading order, image weight (seo-specialist's list)
- [ ] report-ui-jump: Report UI with jump-to-fix links; wire into the export flow as a warning summary

#### review

- [ ] false-positive-pass: False-positive pass across all six frames + newsletter/pay pages; extend check_studio.py

### studio-letters: Studio: Letters composer and segments

Status: pending
Tasks: 0 done of 4
Depends on: slice studio-drafts

Acceptance: The Studio can draft Moon Letters updates (subject/body, email+SMS variants) and organise drafts by segment (public vs supporters), stored locally with the existing backup/restore flow.

#### design

- [ ] light-touch-layout: Light-touch layout for the Letters composer inside the existing Studio visual language

#### build

- [ ] composer-draft-email: Composer: draft email+SMS variants, segment field (public/supporters), stored in IndexedDB + backup format
- [ ] guard-supporter: Guard that supporter-segment drafts never leak into website exports (grep test)

#### review

- [ ] round-trip-segment: Round trip + segment isolation verified in check_studio.py

### motion-tokens: Motion: tokens and reduced-motion switch

Status: active (stage: build)
Tasks: 0 done of 3
Held by: 75f34142-ded7-4096-972f-ee5638e2a754

Acceptance: A motion token set (durations, easings, distances) exists in src/site.css, every animated element uses it, prefers-reduced-motion collapses all of it to instant states, and check_index verifies the tokens are present.

#### build

- [ ] motion-token-set: Motion token set as CSS custom properties in src/site.css (--dur/--ease/--dist) + one prefers-reduced-motion kill-switch
- [ ] replace-ad-hoc: Replace ad-hoc transitions on buttons, accordions, modals, age gate with token-based ones (150-250ms, opacity/transform)

#### review

- [ ] keyboard-nav-reduced: Keyboard nav + reduced-motion audit; no CLS additions; tokens present check in check_index.py

### frame-reveals: Motion: snap-frame entry reveals

Status: pending
Tasks: 0 done of 3
Depends on: slice slot-free, slice motion-tokens

Acceptance: Each homepage frame plays a one-time, subtle orchestrated reveal when it becomes the snapped section (IntersectionObserver, transform/opacity only), never hijacking scroll or fighting snap, and fully disabled under reduced-motion.

#### design

- [ ] choreograph-per: Choreograph per-frame entry reveals (kicker→em→portrait→CTA, ~500ms cascade, crest shimmer once) — designer's plan, subtle by default

#### build

- [ ] intersectionobserver: IntersectionObserver-driven one-time reveals, transform/opacity only, snap untouched (no scroll listeners that set scroll position)

#### review

- [ ] verify-snap: Verify snap behaviour unchanged on wheel/touch/keyboard, reduced-motion honoured, INP unaffected on the 8 MB page

### state-transitions: Motion: state and feedback transitions

Status: pending
Tasks: 0 done of 3
Depends on: slice motion-tokens

Acceptance: All user-visible state changes (age gate entry, accordion open/close, form success/error, consent toggles, modal open/close) have a 150–300ms token-based transition with visible focus retained and reduced-motion respected.

#### design

- [ ] state-change: State-change inventory and choreography per ux-researcher: age gate, consent, forms, accordion, modals — ≤200ms feedback, no load-bearing meaning in motion

#### build

- [ ] implement-across: Implement across index, newsletter, pay pages; focus-visible + aria-expanded states polished

#### review

- [ ] full-a11y-checklist: Full a11y checklist pass (keyboard, contrast, reduced-motion) on all changed states

### studio-motion: Motion: Studio and sub-page polish

Status: pending
Tasks: 0 done of 3
Depends on: slice motion-tokens

Acceptance: Studio dashboard and the standalone pages receive consistent micro-transitions (tab switches, chart updates, notifications, dialog open/close) using the same tokens, with reduced-motion honoured.

#### build

- [ ] studio-micro: Studio micro-transitions (tabs, dialogs, chart updates, notifications) on the shared tokens; reduced-motion honoured
- [ ] newsletter-pay-page: Newsletter + pay page transition pass with the same tokens

#### review

- [ ] check-studio-py: check_studio.py passes; reduced-motion + reduced-data sanity check

## Gates

- **payments-backend** (passed): Payments backend choice
  Decide where payment verification and the supporters list live — Supabase Edge Functions (already connected to your PandaOS; Postgres patrons table), another serverless host (Cloudflare Workers / Vercel functions), or preview-only with no real charges for now. Answer the matching decision card in chat. The card-payment, gate and crypto slices wait on this.
- **web3-rail** (passed): Web3 rail choice
  Pick the on-chain rail: a crypto payment processor with hosted flow and webhooks (e.g. Coinbase Commerce / BTCPay / NOWPayments class), a direct wallet address with server-side verification, or display-only in preview mode. Also name the chain and asset. Answer the matching decision card in chat.
- **gate-product** (passed): Quiet gate product
  Define what the Stripe purchase is: one-time supporter pass vs recurring vs pay-what-you-want, its price, and the private name used for it (never on public pages). Answer the matching decision card in chat.

## Phases

- plan (feature): passed
- design (slice): pending
- build (slice): pending
- review (slice): pending
- ship (feature): pending
