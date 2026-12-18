# Technical audit

**TECH-01 through TECH-09 · December 17, 2026 · Five complete for the local scope, four partial**

The strongest measured improvement is in the booking build. Two embedded decorations account for **3,651,036 of 4,486,326 bytes**. Removing those data URLs from an intercepted response left all eight tested renders identical. No files in the site were modified.

[Run and priorities](Audit.html) · [Browser log](evidence/lab.txt) · [Measurements](evidence/stats.txt) · [Evidence and scripts](Evidence.html)

## Performance and asset findings

### TECH-07-01 · Booking inherits unused artwork

**Medium improvement opportunity · TECH-01/06/07**. tools/build.py inserts shared CSS into src/booking.html. [Asset inventory](evidence/stats.txt) shows fern.png (1672×941) and crescent.png (1086×1448) together occupy 3,650,992 Base64 characters before prefixes. [Computed backgrounds](evidence/repeat.txt) found no matching large backgrounds on booking. The assets increase the bytes needed for every distinct uncached booking URL.

Generate booking CSS without these two image payloads. Keep the crest and the home background. [Original versus temporary response](evidence/compare.txt) measured 835,290 remaining bytes, **81.4% smaller**. Full-page PNG hashes matched on service 3 for Plans, Contact, Review and receipt at both widths. **Accept** after rebuilding when booking is below 900,000 raw bytes on this content, all eight comparisons still match, validation and reset work, and home art is unchanged. The threshold is a proposed regression budget. Recheck any future booking theme that uses these assets.

### TECH-07-02 · Home delivers the whole gallery at entry

**Medium improvement opportunity · TECH-01/07**. The 8,341,241-byte document contains ten WebPs, the fern, crescent, silk pair, crest, three icons and five WOFF2 files. [Mobile DOM](evidence/edges.txt) shows a 2313×2993 eager portrait at 390×491, 34×43 gallery previews backed by multi-megapixel originals and hidden lazy images. Lazy decoding cannot defer bytes already in HTML. The largest photo alone, 03.webp at 4000×6000, occupies 894,512 encoded characters. No individual video request or repeated identical image payload within the sampled homepage inventory. The same fonts and branding recur across documents.

For a hosted build, serve appropriately sized thumbnails and defer full gallery files until needed. Preserve the self-contained offline export. Prioritize the fern and unused art review next. Cormorant Garamond 400 normal/italic and 500 normal plus Inter 400/500 contribute 550,908 encoded characters per visitor file. No unicode-range partition seen in src/site.css. Only reduce glyphs after checking accented names, punctuation and prices. **Accept** when cold entry transfers fewer bytes, unopened gallery originals are absent from its waterfall and a return can reuse shared files. Compare identical crops, credit, sharpness, controls and layout at 1× and 2×. Only 1× was inspected.

### TECH-01-01 · Entry panel moves during first paint

**Medium usability issue · TECH-01/02**. The [390 trace](evidence/trace390.json.gz) shows a panel changing from 344×477 at y166 to 344×389 at y210. [Repeat attribution](evidence/repeat.txt) identifies .welcome and ornament pseudo-elements. Font substitution and late styling are candidates. The data does not isolate one cause. Reserve the final heading and ornament space and compare fallback metrics before changing fonts. **Retest** five cold runs per width. Require stable decision controls, lower median shift and no run above the proposed 0.10 lab budget.

### TECH-01-02 · Newsletter changes vertical position while loading

**Medium usability issue · TECH-01/02**. On static HTTP with absent configuration, the narrow main region grows from 64 to 509 px and moves up 222.5 px in the [trace summary](evidence/stats.txt). Fresh narrow repeats ranged from zero to 0.193 shift. src/newsletter.html centers content in the viewport. A changing content height can move the whole block. Reserve a stable heading and status region while configuration resolves. **Retest** cold and warm, open, closed, delayed and missing configuration. Keep the heading anchored, never obscure the status and compare five runs per state against 0.10.

## Timing and field status

Windows build 26300, Playwright Chromium 145.0.7632.6, headless, desktop viewport emulation, 1×, reduced motion, uncompressed loopback HTTP, no CPU/network throttling. Three fresh contexts per width for entry and booking. First run includes tracing. Document load measures navigation start to loadEventEnd. Gate LCP ends before entry interaction. The first post-entry portrait is outside that LCP observation. Raw data includes navigation timing, resource entries, long tasks and event durations. [Lab script](evidence/lab.py) and [wide trace](evidence/trace1440.json.gz).

| Route and width | Load ms, median (range) | LCP ms, median (range) | Lab shift range | Longest observed event range, ms |
|---|---|---|---|---|
| Home 390 | 248 (238–344) | 160 (144–288), H1 | .065–.111 | 72–80 |
| Home 1440 | 272 (258–320) | 196 (160–232), H1 | .046 | 88–96 |
| Booking 390 | 126 (120–142) | 132 (124–148), intro | 0 | 16 |
| Booking 1440 | 132 (107–145) | 128 (120–160), H1 | 0 | 24 |
| Newsletter 390 / 1440, one traced run each | 36 / 34 | 44 intro / 40 H1 | .164 / .068 | No interaction measured |

The first Enter action coincided with a 57–65 ms main-thread task in every home run. EventDispatch consumed about 61/65 ms in traced runs. src/site.js builds layout on Enter. If slower devices reproduce hesitation, defer offscreen work and compare the same click without losing fragment focus. No booking long task appeared. [Separate repeat](evidence/repeat.txt) shows immediate repeat transferSize zero for booking and newsletter but 8,341,541 bytes for home at both widths. This is local caching behavior. The gzip figures in stats.txt are size estimates only.

**Field classification blocked** for LCP, INP and CLS. No URL or origin p75, date range, sample sufficiency or mobile/desktop field split. The kit supplies good thresholds of 2.5 s, 200 ms and 0.10 respectively. Lab shifts sum non-input shifts in the short observed burst. Maximum event duration is a diagnostic, never a field INP. After release compare sufficient, separate 28-day windows by URL and device against each threshold. Label origin-only evidence separately. Verify changes against the same build conditions first.

## Browser and functional QA

[Recorded runs](evidence/lab.txt) use Windows headless browser engines with mouse/keyboard and synthetic details. No operating-system phone emulation in these runs. Each cell summarizes both 390×844 and 1440×900. Engine screenshots are under [Evidence](Evidence.html).

| Engine | Entry and links | Booking service 3 | Mobile header bottom / name field top | Static newsletter |
|---|---|---|---|---|
| Chromium 145.0.7632.6 | Pass · no missing home fragments | Invalid city caught, receipt and reset pass | 64 / 62.61 px · fail | Unavailable |
| Firefox 146.0.1 | Pass · same | Same | 64 / 62.65 px · fail | Unavailable |
| WebKit 26.0 | Pass · same | Same | 64 / 63.19 px · fail | Unavailable |

No horizontal overflow in recorded initial views. The covered label in VIS-05-01 reproduces across engines. Desktop field tops were 203–211 px below the viewport top with a 101 px header. Fix shared scroll positioning. No engine-specific workaround supported. WebKit on Windows does not establish iOS Safari compatibility. Physical phones, virtual keyboards and assistive technology remain open.

| Scenario and fixture | Expected and observed boundary | Result |
|---|---|---|
| [19 service IDs](evidence/edges.txt), then [all 19 narrow sample journeys](evidence/compare.txt) | Matching service on Review, visible receipt, email cleared on reset | Pass · no booking POST |
| Empty city, then example | Focus required City, continue when corrected | Pass in three engines |
| Spaces in name/city and letters in phone | Should reject. [Summary accepts invalid values](../ux/evidence/additional.txt) | Fail · UX-09-01/02 |
| Receipt return in file mode | Should resolve to index.html. Resolves to containing folder | Fail · TECH-04-01 |
| Inline sample email and consent | No request. [Heading claims membership](../ux/evidence/inline.txt) | Fail · UX-05-01 |
| HTTP without config | GET /api/newsletter/config returns local 404. Page declines signup | Safe fallback, signup unavailable · MKT-02-01 |
| [Mock closed, 503, 422, 429, 502, offline](../ux/evidence/fixtures.txt) | Status-specific guidance except raw offline error | Mixed · UX-09-03 |
| [Double click and 5.2 s delayed 502](evidence/edges.txt) | One pending POST, disabled button, names affected SMS on failure | Pass for finite delay. Indefinite outage unresolved |
| 200 with failed SMS versus empty failures | Identical next step in both cases | Conditional fail · TECH-04-02 |
| Expired 410, confirm 200, stop 200 | Retry guidance, confirmed email, then email opt-out | Pass at mocked response. Server record and delivery blocked |

### TECH-04-01 · Receipt return points at a directory

**Medium defect · TECH-04, ADV-04/05**. src/booking-script.js formMarkup() uses ./ for Return to the site. [Resolved target](evidence/edges.txt) is a directory in file preview. The booking header already uses index.html. Relative directory handling on a web host may mask the issue. Use index.html consistently. **Accept** when the receipt link opens the home gate in file and subdirectory HTTP previews without directory navigation.

### TECH-04-02 · Mixed newsletter result can suppress a failure

**Provisional medium defect · TECH-04/06, CNT-05, ADV-04**. src/newsletter.html signup() checks whether failed is an array, then finishes without checking its length on successful HTTP status. [200 with SMS failure](evidence/mixed2001.png) matches [200 clear](evidence/mixed2000.png). [502](evidence/mixed5021.png) correctly names the channel. Live reachability unknown. Verify the response contract first. Handle nonempty failures explicitly or enforce the documented status contract with tests. **Accept** when a failed channel never appears covered by success guidance, a successful channel is not resent on retry and each response has a regression test.

### TECH-06-01 · Two rate tables depend on matching positions

**Medium improvement opportunity · TECH-06, CNT-01**. src/site.js rates, priceRows() and data-choice create numeric links. src/booking-script.js repeats rates and uses numeric positions in sync(), optionName() and initRequest(). [Current mappings agree](evidence/edges.txt). Reordering one list can change the service or expose the wrong required fields. Generate both lists from one definition with stable IDs and field requirements. **Accept** when all existing 0–18 links preserve labels and prices, 14 requires date/time only beyond Service, 15 and 17 require Service only on Plans and the rest retain location and timing. Repeat the [receipt suite](evidence/compare.py).

## Search visibility

[Generated metadata](evidence/stats.txt) and [rendered link list](evidence/edges.txt) are local. All three visitor documents returned 200 directly. No tracked root robots.txt or sitemap found. No canonical, JSON-LD or alternate-language implementation identified. English is declared. No evidence of actual indexing or a search property. Preserve exclusions pending an explicit publication decision.

| Template | Visible title and rendering | Intended treatment inferred from preview |
|---|---|---|
| index.html | Makayla Moon · Moonrise. Gate precedes JS-built main content. noindex,nofollow | Exclude preview. If discovery is intended later, verify approved public content and canonical on deployed URL without bypassing age controls. |
| booking.html?service=3 | Makayla Moon · Booking. Form built by script. noindex,nofollow | Keep preview and parameter variants excluded. |
| newsletter.html | Moon Letters · Makayla Moon. Form depends on config. noindex,nofollow | Keep sample and action links excluded. |
| studio.html, source only | Makayla Moon · Studio. No robots meta seen | Owner decides publication and access. Verify deployed access and crawler policy independently. No runtime test. |

At deployment check status, redirects, robots headers, declared canonical, sitemap membership and rendered HTML for each intended public URL. Compare search-property inspection with intended inclusion. No ranking claim.

## Passive controls and data flow

Observed controls come from the [generated page heads](evidence/stats.txt), [browser requests](evidence/lab.txt) and source. The home policy blocks connections and form actions. Booking and newsletter restrict connections to self, disable form actions and declare no-referrer. Inline scripts are allowed. External links generated by src/site.js external() use noopener and noreferrer. No cookies were observed at the end of the six browser paths. No third-party runtime script request was observed on those paths. Local HTTP headers say nothing about production transport.

| Flow | Observable handling | Verification still needed |
|---|---|---|
| Booking | Local form holds identity, contact, timing, location and optional notes. review() inserts text nodes. Reset cleared tested email. | Use synthetic details. Minimize required fields before live collection. Verify retention, permissions, deletion and browser restoration independently. |
| Inline email | Local DOM displays sample address. No subscribe call in src/site.js. | Align outcome and privacy wording with sample behavior. |
| Hosted signup fixture | Selected address and consent per channel, adult flag and version posted to same-origin API. Confirmation and stop use a token. | Verify sender and provider mapping, revocation, retention and deletion. Compare notices to actual recipients before launch. |
| Studio source | IndexedDB and sample metrics visible in src/studio.js. No owner records opened. | Confirm publication boundary, export contents and access policy with owner. |

Transport, server headers, framing controls, session policy, backend authorization, secret management and dependency maintenance records are unknown. Build code uses local files and Python standard library. No tracked lockfile was identified for the reviewed visitor build. Before deployment review hosting configuration, dependency inventory and secret handling with the operator. Compare allowed script sources to the generated files in staging. Refer consent, age requirements and data policy to qualified review. No vulnerability testing or legal determination.

## Analytics and consent

No approved analytics contract, consent configuration or collector access. src/site.js track() updates navigation state. src/studio.js metricsData() reads weekly entries or samples. Neither establishes visitor instrumentation. Counts below distinguish proposed measurement from actual application requests. See [conversion definitions](../conversion/Audit.html).

| Trigger | Proposed count and fields | Observable count |
|---|---|---|
| Enter | One entered_home per eligible session, route and device class | Zero network analytics events in six browser passes |
| Booking start, valid Plans, Contact and Review | One of each per ordered attempt, opaque ID and step | Zero network analytics events. Zero request_received expected for preview |
| Config and signup | One config GET on direct HTTP entry. One subscribe POST per valid action | One GET per browser pass. One intercepted POST per double click in each of three fixtures. Payload keys match selected channels. Zero separate analytics calls observed |
| Confirm or stop | One transition only after server success, channel and outcome | [Fixture log](../ux/evidence/fixtures.txt) increments once per action including expired attempt. Server deduplication unknown |
| Outbound navigation | At most one consent-eligible click per activation, destination group only | Not activated. Receipt and downstream behavior blocked |

Before reporting conversion, approve definitions and consent behavior. Test refusal, acceptance and withdrawal with synthetic sessions. Compare browser and collector IDs, retry counts and redirects. Exclude preview and failed actions from success, omit addresses, notes and tokens. No collector evidence means no attribution or behavioral conclusion.

## Coverage

| ID | 1 | 2 | 3 | Result |
|---|---|---|---|---|
| TECH-01 | Checked · traces | Checked · timing and repeats | Checked · shift and asset retests | Complete |
| TECH-02 | Blocked · field data | Blocked · field comparison | Checked · lab diagnostics and plan | Partial |
| TECH-03 | Checked · three engines | Checked · six cells | Checked · shared overlap | Complete |
| TECH-04 | Checked · journeys | Checked · UI and mock boundary | Checked · repeat cases | Complete locally |
| TECH-05 | Partial · hosting unknown | Checked · metadata | Checked · publication checks | Partial |
| TECH-06 | Checked · callers | Checked · duplicated rates | Checked · routing suite | Complete |
| TECH-07 | Checked · inventory | Checked · repeat and density | Checked · eight matching renders | Complete |
| TECH-08 | Partial · host controls | Partial · operator records | Checked · defensive checks | Partial |
| TECH-09 | Partial · proposed contract | Partial · browser only | Checked · reconciliation plan | Partial |
