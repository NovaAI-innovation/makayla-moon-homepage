# Makayla Moon · Fixes and retest

17 December 2026 · Local working copy based on c691702 · [Original audit](../full/Audit.html) · [Supplemental review](../deep/Deep-Audit.html) · [Updated checklist](Queue.csv)

**16 of 24 findings verified locally, 7 partially resolved and 1 experiment pending.** The visitor build is ready for preview with sample data. The live site was unchanged. No booking, payment, real signup, outbound message or analytics event was sent during testing.

[Open the local homepage](../../index.html) or extract the entire [visitor ZIP](Website.zip) and open `index.html`. Keep `booking.html`, `newsletter.html` and `src/media/` alongside it. The homepage uses relative asset paths. Keep [Studio](../../studio.html) separate. The developer folder still contains Studio, so use the visitor ZIP for review.

## Changes a visitor can verify

- **Entry and navigation.** One early Enter action is remembered while the page loads. Exit cancels it. A failed load offers a retry. The mobile menu shows all six active destinations. The landscape name, Menu and Scroll link now fit even at 568 × 320. The empty Support link is omitted.
- **Rates and requests.** All 16 prices and three quote-only choices use shared service IDs. Checking rates stays on the form and preserves notes. Plans and Review show the selected duration, amount and relevant restrictions or exceptions. Contact clears the header. The receipt returns to the correct homepage.
- **Form corrections.** The form rejects blank required text, unusable phone formats, past Edmonton times and the missing spring hour. Phone input accepts 7–15 digits with formatting. This checks syntax only. Travel and custom inquiries can start with a question and flexible details. VIP requires a question or plan. Established-client restrictions are shown without introducing a new eligibility block. Reset clears rendered personal details as well as fields.
- **Moon Letters.** The inline form and standalone file identify the preview before entry and explain that nothing was sent. Long addresses wrap and clear on reset. Hosted signup locks pending choices, rejects punctuation-only numbers, names affected channels, distinguishes confirmation from membership and offers recovery after 15 seconds. An unconfigured static HTTP host shows signup as unavailable.
- **Gallery and publishing.** Collection previews show an excerpt and count. Photo captions, active thumbnail and position change together. The next collection is named. The Letters credit remains in frame. Studio exports a self-contained homepage named `index.html` with no visitor link to the editor. Supply its two companion pages separately. Booking text is edited in `src/content.json` and rebuilt, so the ineffective Studio field was removed.

## What remains open

These eight rows retain the IDs and priority order of the [original queue](../full/Queue.csv). The first seven have local changes. A final pass requires the information or environment in the last column.

| ID | Topic | Remaining decision or verification |
|---|---|---|
| UX-04-01 | Prices and currency | Confirm the currency code and whether every rate, fee and deposit uses it. Only the existing dollar symbol is displayed. |
| MKT-04-01 | Privacy by mode | Verify sender identity, monitored contact, provider access, consent storage, retention and deletion against the actual service before collecting information. |
| MKT-02-01 | Hosted signup | Verify the intended staging host and service. Use test inboxes and phones to check delivery, confirmation, expiry, email opt-out and SMS STOP without affecting the other channel. |
| TECH-04-02 | Partial delivery | Confirm whether failed lists every unsuccessful channel on 200 and 502. Check deduplication and ambiguous timeout handling against staging. |
| MKT-04-02 | Deposits and cancellations | Approve worked totals and refund or reschedule examples for coffee, ordinary local dates, hotel add-ons, domestic flights and international trips. Resolve under 24 hours, over 48 to under 72 hours, prepaid cancellations and a monitored contact route. |
| CNT-01-01 | VIP expiry | Supply one quarterly start, allocations, expiry dates, the 30-day start event and how an emergency extension applies. |
| CNT-02-01 | Driving fees | Confirm one-way or round-trip basis, rounding and exceptions with amounts for 45, 90, 120 and 180 minutes. |
| MKT-03-01 | Rates shortcut | Participant or event data is needed to compare rate discovery, platform discovery and valid requests. The preview cannot measure completed requests. |

**Other decisions outside the queue.** Benchmarking stays pending at your request. The default homepage and search indexing settings remain unchanged. The optional `index.html?rates=1` preview tests links to platforms and rates. It has no assignment or tracking. A decision about prioritizing collections, follows or inquiries, further changes to the ribbon, approved artwork and a sample letter remain for editorial review. A participant study would establish whether visitors find the right destination, understand costs and recognize the preview. No conversion lift can be inferred.

**Before accepting real data.** Keep booking and inline email as previews. The separate hosted newsletter requires a service under `/api/newsletter/` at the origin root. Its handling of partial sends assumes `failed` names every unsuccessful channel, including on HTTP 502. Confirm that contract before enabling it. A timeout alone cannot establish delivery. Test the provider, privacy disclosures, independent opt-outs and repeat requests on the intended host. Removing Studio from this ZIP does not restrict access to an existing deployment. See the [build and service notes](../../README.md).

## Results

| Measurement | Original audit | Retest |
|---|---:|---:|
| Initial gate, uncompressed | 8,341,241 bytes | 3,284,133 bytes (60.6% smaller) |
| Booking HTML, uncompressed | 4,486,326 bytes | 846,007 bytes (81.1% smaller) |
| Gate median layout shift at 390 px | 0.04649 | 0.00223 |
| Gate median layout shift at 1440 px | 0.01790 | 0.01082 |

The gate now consists of 1,487,707 bytes of HTML plus a 1,796,426-byte background. No separate WebP was requested before entry. Two full photos loaded immediately after entry. All ten originals decoded in the gallery. Eight same-content booking screenshots matched with and without the two unused backgrounds. Byte savings do not predict load time. [Original sizes](../full/Technical.html) · [Baseline runs](../full/evidence/repeat.txt) · [Build](build.log) · [Images and cache](media.log) · [Booking screenshots and autofill](booking.log)

The local Chromium test summed layout shifts without recent user input. Five cold loads per width for the gate and each of four signup states gave 50 cold results, plus 10 warm returns. The highest cold signup result was 0.01374. All measured results stayed below 0.10. These are local measurements. Real devices, screen readers, production caching, field performance and live provider outcomes are unverified. [Lab log](lab.log) · [Raw measurements](lab.json)

### Regression coverage

- [Homepage](index.log) passed 18/18 and [Studio](studio.log) passed 22/22. [Chromium 145](chromium.log), [Firefox 146](firefox.log) and [WebKit 26](webkit.log) passed navigation, input, step visibility, resets and simulated signup checks. Tests used file URLs and local subdirectory HTTP with normal and reduced motion. Chromium also checked all 19 service routes through receipt and reset, five invalid IDs and synthetic native autofill.
- [Interrupted loading and inquiries](deep.log) covered 24 early-entry scenarios across the three engines, including keyboard and pointer, plus notes preservation, timing from a Tokyo browser, midnight and the daylight-saving gap. [Timeout recovery](timeout.log) included stalled configuration and subscription requests. All service responses were local fixtures.
- [Ten screen sizes](layout.log) covered 320–1440 px, both sides of the 760 and 980 px breakpoints, keyboard and touch navigation, long addresses, gallery position and changing collection. [Menu](Menu390.png) · [Landscape](Landscape568.png) · [Gallery](Gallery390.png) · [Plans](Plans320.png) · [Contact](Contact390.png) · [Review](Review390.png) · [Letters](Letters761.png)
- [Clean folder test](publish.log) verified a fresh visitor build and a separately exported homepage with five unique copy edits, companion links and return paths. A second build matched all 25 development files byte for byte. The ZIP passed CRC and byte checks for three pages and 21 assets. [SHA-256 file list](SHA256.txt) includes the archive, its contents and the separate Studio page.

### All 24 retests

| Rank · ID | Result | Local observation | Evidence |
|---|---|---|---|
| 1 · VIS-05-01 | Verified locally | **Booking step visibility** — All three engines cleared the 64 px mobile header. Contact heading started at 127–128 px and Full name at 162–163 px. Continue, Back, Edit, Review and receipt also passed at 1440 px. | [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) · [Contact390](Contact390.png) |
| 2 · UX-04-01 | Partial | **Prices and currency** — The rate name follows the visible duration, name and price order. Plans and Review repeat the selected rate, eligibility and any quote status. Changing options replaces the old terms. | [chromium](chromium.log) · [Review390](Review390.png) |
| 3 · UX-05-01 | Verified locally | **Preview and confirmation wording** — Both previews explicitly report no send or subscription. Successful requests ask for confirmation. Only a verified confirmation response displays membership. | [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) |
| 4 · MKT-04-01 | Partial | **Privacy by mode** — Both sample forms disclose local handling. The hosted page separates consent, available sender text, channel opt-outs and the SMS screen warning. | [chromium](chromium.log) · [open390](open390.png) |
| 5 · MKT-02-01 | Partial | **Hosted signup** — File preview and local HTTP open, closed, missing, malformed, delayed and stalled responses behaved as expected. Static hosting alone shows unavailable. | [chromium](chromium.log) · [lab](lab.log) · [timeout](timeout.log) |
| 6 · TECH-04-02 | Partial | **Partial delivery** — Simulated HTTP 200 and 502 failures named the affected channel in both directions. Retries excluded the accepted one. Rapid double clicks sent one request. | [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) |
| 7 · UX-09-01 | Verified locally | **Required text** — Spaces stopped City and Full name and focused each invalid field. Review trims surrounding whitespace. | [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) |
| 8 · UX-09-02 | Verified locally | **Phone validation** — Both call and text reject letters, empty input and out-of-range lengths. An international sample passed. Email clears and disables the phone field. Format checks do not verify ownership. | [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) |
| 9 · CNT-06-01 | Verified locally | **Texting eligibility** — Direct ID 15 and the Remote rate route show the established-client restriction before Contact and on Review. Changing to a call removed it. No new eligibility block was imposed. | [chromium](chromium.log) |
| 10 · MKT-04-02 | Partial | **Deposits and cancellations** — The selected summary distinguishes prepaid coffee from local deposits. Expandable terms cover hotel costs, flights, international travel and existing cancellation terms on Plans and Review. | [chromium](chromium.log) · [Plans320](Plans320.png) · [Review390](Review390.png) |
| 11 · CNT-01-01 | Partial | **VIP expiry** — The site flags the unresolved quarterly use period while preserving the 30-day rule, possible extension, nonrenewal and nonrefundability. Terms appear on the VIP inquiry. | [chromium](chromium.log) |
| 12 · CNT-02-01 | Partial | **Driving fees** — Driving, sponsored tours, flights and international terms are separated. The two existing amounts are retained with a prompt to confirm the itinerary. | [chromium](chromium.log) |
| 13 · TECH-07-01 | Verified locally | **Booking size** — 846,007 bytes, below 900,000. Eight renders matched in a same-content comparison with both unused backgrounds restored. All 19 routes reached receipt and reset. | [build](build.log) · [booking](booking.log) · [chromium](chromium.log) |
| 14 · TECH-06-01 | Verified locally | **Stable service IDs** — The same source defines both pages. All 19 IDs selected the correct service, price or quote, timing and location requirements. Five invalid values left selection empty. | [chromium](chromium.log) |
| 15 · TECH-04-01 | Verified locally | **Receipt return** — Return opened index.html at the age gate over file and subdirectory HTTP in all three engines. | [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) |
| 16 · UX-09-03 | Verified locally | **Network recovery** — Offline, malformed, expired, rate-limited and stalled requests showed guidance. Recoverable form values survived. Both stalled requests timed out and retried successfully in Chromium. | [timeout](timeout.log) · [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) |
| 17 · VIS-03-01 | Verified locally | **Long selections** — Both two-hour and 30-day choices fit in a wrapping summary below the closed native select at 320, 360, 375, 390 and 1440 px. No horizontal overflow. | [Plans320](Plans320.png) · [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) |
| 18 · VIS-08-01 | Verified locally | **Unavailable Support** — One action from Etiquette reaches Letters while blank. A configured fixture restored the Support destination, menu and seventh step. Studio export also passed the blank state. | [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) · [studio](studio.log) |
| 19 · TECH-01-02 | Verified locally | **Signup layout stability** — All 40 cold runs across four configuration states and two widths stayed below 0.10. Worst result was 0.01374. | [lab](lab.log) · [lab](lab.json) |
| 20 · TECH-01-01 | Verified locally | **Entry layout stability** — Both five-run medians fell from the original measurements. Worst cold result was 0.01082. | [lab](lab.log) · [gate390](gate390.png) · [gate1440](gate1440.png) |
| 21 · TECH-07-02 | Verified locally | **Deferred gallery** — Initial HTML plus fern totals 3,284,133 bytes. Zero WebPs at the gate. Only 00 and 01 loaded on entry. Menu tiles, all ten originals, captions and return caching passed locally. Studio exports embed photos. | [media](media.log) · [lab](lab.log) · [studio](studio.log) |
| 22 · UX-08-01 | Verified locally | **Autofill** — Chromium filled a synthetic name, email and phone using native Autofill.trigger and carried all values to Review. All three engines passed field-token and manual input checks. | [booking](booking.log) · [firefox](firefox.log) · [webkit](webkit.log) |
| 23 · VIS-07-01 | Verified locally | **Letters credit** — The original 4032 × 2688 image fits its frame. Verified the intact credit, face and caption at 761 and 1440 px. The inline photo stays hidden on mobile. The menu, thumbnail and full view also contain the image. | [Letters761](Letters761.png) · [Letters1440](Letters1440.png) · [media](media.log) |
| 24 · MKT-03-01 | Experiment pending | **Rates shortcut** — The opt-in ?rates=1 variant reached the correct focused destinations at both target widths in all three engines. No default change, traffic assignment or analytics. | [chromium](chromium.log) · [firefox](firefox.log) · [webkit](webkit.log) · [media](media.log) |

### Reproduce

From the project root, follow the [README verification steps](../../README.md) through `tests/check_deep.py`. For the additional local checks, run the commands below after building `dist/`. They use sample data and local servers. The lab and layout scripts refresh evidence files here.

```sh
python -I -X utf8 outputs/retest/booking.py
python -I -X utf8 outputs/retest/media.py
python -I -X utf8 outputs/retest/layout.py
python -I -X utf8 outputs/retest/lab.py
python -I -X utf8 outputs/retest/timeout.py
python -I -X utf8 outputs/retest/publish.py
```
