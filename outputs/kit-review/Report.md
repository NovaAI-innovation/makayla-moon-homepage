# Makayla Moon · Visitor audit

17 December 2026 · Local MM-OH build c691702 · 52 modules across six packs

**Start with the mobile booking form and the newsletter outcome.** A visitor can reach a sample receipt in all three engines. At phone width the header hides the Contact heading and first label. Review loses the quoted amount. The inline newsletter claims membership despite sending nothing. Live requests, delivery and conversion remain unverified.

[Design](../design/Audit.html) · [UX](../ux/Audit.html) · [Conversion](../conversion/Audit.html) · [All numbered checks](coverage.html) · [Browser evidence](run.log) · [Performance and failure tests](extra.log)

The kit and category archives contain the same 52 module texts. This report uses the December 16 design, UX and conversion reviews for the same clean tracked revision, including their screenshots, keyboard paths, touch emulation, contrast records and fixtures. December 17 checks revisit the primary paths and extend the work to content, technical behavior and additional methods. This report supersedes prior coverage where noted. No changes to the site.

I assumed the visitor wants to review a date request or subscribe to Moon Letters. The sample covers the three visitor pages, excluding Studio, external transactions and production. All new interactions used synthetic data with intercepted requests. Observations describe this build. Priorities, impact and proposed language are judgments. No actual loss rate or participant reaction is known.

## Revision order

The linked reports hold the original reproduction steps, severity, evidence and acceptance criteria. IDs below retain those records. Check hosted dependencies before promising live service.

|Order and source|Observed condition and likely impact|Change and acceptance test|
|---|---|---|
|1 · MKT-02-01 · conditional high|Standalone signup needs a working configuration endpoint. A static 404 removes the form in six runs.|Decide preview versus hosted mode. On the intended host verify config, independent confirmation and opt-out with approved test addresses. Static demos should identify themselves.|
|2 · UX-05-01 · medium|Inline preview implies membership. Readers could stop too early.|Use the state copy below. Only verified confirmation should announce membership.|
|3 · VIS-05-01 · medium|Contact opens behind the 64 px mast in three engines.|Offset step scrolling. At 390 × 844 and 1440 × 900 verify heading and label after Continue, Back and Edit without adjustment.|
|4 · TECH-06-01 · medium improvement|Two parallel 19-row tables in src/site.js and src/booking-script.js use positional service IDs. Reordering one could select the wrong service.|Generate both from one source. Preserve existing URLs and test all 19 mappings, including inquiries, before displaying prices.|
|5 · UX-04-01, VIS-03-01 · medium|Amount vanishes and a long duration clips at small widths.|Expose price in the accessible rate name and a wrapping summary on Plans and Review. Test service changes at 320–390 px and desktop.|
|6 · MKT-04-02, MKT-04-01 · medium|Payment exceptions and sample privacy language leave important questions open.|Confirm terms and actual data handling first. Test coffee, local, travel and both newsletter modes against approved answers.|
|7 · UX-09-01, UX-09-02 · medium|Whitespace and alphabetic phone input pass required steps.|Reject blank trimmed values and unusable telephone entries before Review. Retain valid corrections.|
|8 · TECH-04-01 · conditional medium defect|An HTTP 200 with a nonempty failed array clears both addresses and shows the normal next step. A person may wait for an unsent text.|Confirm possible API responses. If supported, name the failed channel and allow retry of only that channel. Test the three fixtures below. If excluded, document and enforce that contract.|
|9 · UX-09-03, VIS-08-01 · medium|Network errors expose technical text. Support leads to an unavailable section.|Retain input and offer a retry. Skip unavailable Support in both menu and Next, checking reverse navigation and the section count.|
|10 · TECH-07-01 · medium improvement|Two large backgrounds repeat in each document, increasing transfer work.|Use the asset comparison below and retain the offline export.|
|11 · UX-08-01, VIS-07-01|Missing input purpose and cropped Letters credit.|Verify autofill semantics on real devices. Preserve the full credit at the wide crop or use an approved alternate.|
|Optional · MKT-03-01, CNT-02-01|Menu has little prominence. Letters lacks a sample issue.|Test a direct rates link and a sample independently. Keep only changes that improve unaided discovery or understanding without reducing informed choice.|

## Content · CNT-01 to CNT-07

[Rendered reading order](copy.txt) · [Review](../conversion/evidence/review.txt) · [Terms and service details](../conversion/evidence/actions.txt) · [Consent states](../conversion/evidence/fixtures.txt)

|Page and current order|Visitor question and coverage|Disposition and revised order|
|---|---|---|
|Entry → identity → Platforms → Gallery → Services → Etiquette → Support → Letters|Who, where, and age? Present. Edmonton and roles appear in the hero. 18+ entry differs from 21+ dates. How to find rates? Menu or scroll.|Keep gate and identity. Test Services beside Menu. Preserve gallery context and eligibility. Skip Support until available. Move the preview warning above Join.|
|Make a request → Plans → Contact → Review → sample receipt|What am I requesting? Present. What will it cost? Missing in Review. When is it reserved? Intro explains confirmation. Reply within 24 hours is unverified.|Keep the three steps. Add quote, currency once verified and payment exception before Contact. Repeat the amount in Review. Keep sample status above the receipt heading.|
|Stay in touch → channel choices → consent → confirmation instructions|What arrives? Present in channel copy. Can I opt out separately? Present. Who holds data? Pending owner confirmation. Did both sends work? Conditional gap.|Lead with sample or live status, sender and offer. Keep separate channel choices and consent. Follow with per-channel outcomes, expiry and recovery.|

The first-person invitation in “A note from me” and “Before we meet” suggests a personal, direct voice. Keep invitations warm, use literal verbs for controls and name the actual outcome first. These are inferred rules for owner review. Confirm factual terms, currency, response time, retention and sender identity before publishing them.

|State and current wording|Proposed wording and verification|
|---|---|
|Services · “Request a date” in preview|“Preview a date request”. Ask what happens before clicking. Expect no reservation.|
|Plans · “Your time is reserved once I confirm it with you.”|“This preview won’t reserve a time. For a real request, your date is reserved only after I confirm it.” Check a reader can distinguish the receipt from approval.|
|Letters · “Join the list” → “You’re on the list”|“Preview signup” → “Preview complete. Nothing was sent. In a live signup, you’d have 24 hours to confirm by email.” Check heading-only reading and reset.|
|Standalone · “Failed to fetch”|“We couldn’t verify the request. Check for a message before trying again.” Test offline recovery with selections retained.|
|Mixed result · “Check your messages”|“Check your email. We couldn’t verify the text. Wait five minutes before retrying SMS.” Use only for the corresponding response. Verify the retry excludes email.|
|Receipt · “Awaiting review”|“Sample receipt. No request was sent.” Check the heading alone answers whether anything is pending.|

**CNT-02-01 · optional creative recommendation.** The paragraph beginning “A note from me when a new collection lands” combines frequency, benefits and reassurance. Test “I’ll email when a collection launches, plus occasional news and offers. Unsubscribe anytime.” Add “Read a sample letter” only with approved material. At 390 px ask readers what arrives, how often and how to leave before scrolling. Preserve the consent statement in full.

### MKT-05 · Public comparison

December 17, direct newsletter entry, text review only. I selected creator newsletters as functional references. Audience, device rendering, consent context and business model differ. No signup or performance comparison. This partially replaces the prior pending entry.

|Page|Offer and cadence|Action and reassurance|
|---|---|---|
|Moon Letters|Collection launches and occasional offers|Email plus explicit consent, opt-out language and gallery detour. No issue preview in the section.|
|[James Clear](https://jamesclear.com/3-2-1)|Thursday delivery with a defined mix of ideas, quotes and a question|Free email invitation followed by a dated archive. Readers can inspect the format.|
|[Austin Kleon](https://austinkleon.com/newsletter/)|Weekly positioning with minimal introductory text|Embedded form followed by a latest-issue link. Embedded fields were outside the text capture.|

A single sample would show tone without maintaining a public archive. It introduces another exit, so compare comprehension and return-to-form behavior. Avoid promising a weekly cadence without a schedule.

## Technical · TECH-01 to TECH-09

[Run log with SHA-256 and per-engine values](run.log) · [Additional fixtures](extra.log) · [Browser script](check.py) · [Measurement script](extra.py)

Windows Playwright desktop engines, 1×, reduced motion, mouse and synthetic form input, isolated contexts at 390 × 844 and 1440 × 900. Local intercepted HTTP responses, no network or CPU throttling. Browser navigation times include test harness overhead. Scripts run from repository root with Python and Playwright browsers installed.

|Engine · both widths|Entry and inline signup|Example → Review → receipt → reset|Missing config|
|---|---|---|---|
|Chromium 145.0.7632.6|Pass entry, misleading outcome|Pass flow, name starts at 62.6 / 209.5 px|Unavailable|
|Firefox 146.0.1|Same|Pass flow, 62.7 / 210.5 px|Unavailable|
|WebKit 26.0|Same|Pass flow, 63.2 / 202.9 px|Unavailable|

At 390 px the input starts inside the header boundary in every engine. At desktop it clears. The Review text lacks the $500 Meet & Greet price in all six runs. Reset cleared email. No horizontal document overflow in logged views. This covers desktop engines at two widths. Native Safari, Android, assistive technology and real keyboards remain open.

**TECH-04-01 evidence.** Submit both channels on the intercepted newsletter with identical sample details. HTTP 200 with failed=[] produced the expected pending state. HTTP 200 with failed=[sms] produced identical instructions and cleared the form. HTTP 502 with failed=[sms] correctly identified the missing text and retained email. See src/newsletter.html lines 134–141 and 193–200. The second case is a synthetic contract test. No provider result was observed.

### Payload, timing and search

|Route · title|Raw bytes / simulated gzip bytes|Embedded base64 characters · main groups|Search signals|
|---|---:|---|---|
|index.html · Makayla Moon · Moonrise|8,341,241 / 6,144,813|PNG 4,419,232 · WebP 3,281,948 · fonts 550,908|noindex,nofollow|
|booking.html · Makayla Moon · Booking|4,486,326 / 3,239,827|PNG 3,876,892 · fonts 550,908|noindex,nofollow|
|newsletter.html · Moon Letters · Makayla Moon|799,502 / 596,059|PNG 225,900 · fonts 550,908|noindex,nofollow|

All three local documents return simulated 200 without redirects, have distinct titles and lack canonical and description tags. Home content appears after entry, Plans renders directly and newsletter content depends on config. Keep exclusion for previews. If discovery is desired, decide which pages are public, then verify real status, robots directives, canonical URL, rendered copy and search inspection on each published route. Actual indexing is unknown.

Three fresh Chromium contexts per width on index.html gave first contentful paint of 584, 500, 492 ms on narrow and 472, 540, 500 ms on wide. Load end ranged 549–634 and 523–550 ms respectively. These are local gate timings. No field LCP, INP or CLS dataset exists in the evidence. Obtain p75 by page, device and period and compare with the kit thresholds of 2.5 s, 200 ms and 0.10. Trace the largest painted element, entry interaction and step shifts before attributing any field issue.

**TECH-07-01.** The two CSS image URLs measure 2,395,258 and 1,255,778 characters in each large document. Both routes also carry all font bytes. Offscreen photos already ship inside the homepage. See tools/build.py lines 52–61 and 92–93. Compare compressed backgrounds and separately cached shared files for hosted builds. Preserve a self-contained export. Rerun the same cold tests and a hosted home-to-booking warm navigation. Require lower combined transfer, no repeated shared downloads on warm navigation, and unchanged crest edges, shadow gradients, photo crops and text contrast at both sizes. Transfer savings are plausible. A speed improvement has yet to be measured.

### Controls and measurement

Passive source review only. src/index.html blocks connections and form actions via its meta policy. Booking and newsletter allow same-origin connections and block native form actions. All permit inline scripts. Booking and newsletter specify no-referrer. Booking sample details remain in page controls and a text summary until reset. Inline email appears in the page with no POST. File-mode signup uses sample consent. Configured signup sends the selected addresses, channel consent, adult flag and version to the same-origin subscribe endpoint. Confirmation and stop actions use a token from the fragment. Test opt-out isolation, expiry and duplicate handling against a controlled backend before collection. Server headers, persistence, retention, deletion and provider access remain unknown. See MKT-04-01.

|Action|Expected under preview scope|Observed at interception boundary|
|---|---|---|
|Enter and inline sample|No live signup or conversion|Six transitions, zero signup POSTs|
|Receipt and reset|No live booking|Six receipts, zero booking POSTs|
|Standalone static load|One config GET per visit|Six GETs, six fixture 404s|
|Dual-channel sample with mock API|One subscribe request per trial|Three fixture responses, no provider delivery tested|

No separate analytics requests appeared on these paths. There is no supplied event contract or collector export. Use the conversion report’s funnel definitions to compare one event per eligible transition, channel and outcome against collector counts. Exclude sample actions and contact details. Production event parameters, duplicates and actual losses remain unverified.

[Asset inventory and timing trace](trace.log) · [Trace script](trace.py). One additional gate load per width captured the H1 as the largest paint at 532 / 572 ms, Enter click durations of 72 / 80 ms and overlapping long tasks of 58 / 56 ms. These individual interactions cannot establish INP. **TECH-01-01 · provisional medium improvement.** Two narrow pre-input shifts totaled 0.111 versus 0.029 wide. This could move entry controls during reading. Repeat five cold runs with shift-source attribution, check font swap and reserved geometry, then stabilize the identified element. Recheck the same gate for a shift sum at or below 0.10 and verify field results separately.

## Additional methods · ADV-01 to ADV-11

![Gate and home pairs with blur, then Contact in Chromium and WebKit](sheet.jpg)

**ADV-02 and ADV-07.** Each row pairs 390 and 1440 views. Top two rows compare originals with a uniform 10 px CSS blur. The bottom compares Contact across engines. This is a visual heuristic. On both gates the bright Enter rectangle survives first, followed by the central name and crest. Keep the gate hierarchy. On the narrow hero the portrait and name dominate. On wide the gold band and face compete with the name and Menu recedes. Test MKT-03-01 with the same images and an explicit Services label. Require Menu and Services to remain identifiable at normal size and compare unaided task success. The second Support link in the menu competes with usable destinations. Apply VIS-08-01 and verify both placements disappear together when empty.

**ADV-04 through ADV-06.** These are inferred objections, with no frequency evidence. The revision queue gives acceptance tests.

|Decision and promise|Observed task cost or gap|Smallest intervention|
|---|---|---|
|Explore → Support should offer a usable option|Menu and section lead to zero options|Remove one empty stop until configured.|
|Select rate → verify cost|One rate selection, three form steps and a receipt. In-person Plans needs service, city, location, date and time. First meeting Contact requires name and email. Checking price can add a return trip and gate.|Keep required choices, remove the price lookup. Put the owner-confirmed amount and exceptions before Contact.|
|Review → know commitment|Edit returns to Contact, then Back reaches Plans. The example survives. Receipt heading implies review.|Preserve edits and show sample status in the heading. Ask whether a time is held.|
|Join → know who receives details|One address, one consent, one action. No send, yet membership claimed.|Keep consent. Put mode and sender before the action. Require zero membership claims until confirmation.|

**ADV-08.** The design report’s component and contrast tables are the reference. Gate Enter and standalone Preview use 50 px actions, inline Join 46 px. Preserve the compact variant and hover feedback. Across the gold primary actions, the divergence is outcome wording, not height. Align preview labels and feedback across src/site.js and src/newsletter.html. The shared booking step state in src/booking-script.js uses scrollIntoView without accounting for the compact mast. Retest all step directions against both header variants. The duplicated service inventory is covered by TECH-06-01.

**ADV-09 blocked.** No approved frame set or exception register was supplied. Match gate, hero, Contact and Review to approved frames at both measured widths, same text, controls and motion state. Record frame ID, expected and actual bounds, crop, typography and accepted exceptions. Earlier screenshots describe implementation only.

### Participant scripts · ADV-01, ADV-03 and ADV-10

No participants or study authorization supplied. All participant outcomes are blocked. Use consenting, eligible, unfamiliar adult visitors aged 21+ for booking tasks, synthetic details and the local preview. Record device, viewport, prior familiarity and any moderator help. Separate first-exposure groups to avoid priming.

1. Show one gate or post-entry hero for five seconds, then hide it. Ask “What did you see? Who is it for? What could you do next? What stood out?” Code unaided mentions of identity, age restriction on gate, Edmonton, creator or companion role on hero, and intended action. Retain wrong and unclear responses separately.
2. For a fresh group, show the hero for ten seconds, then ask “How did that feel? Which details contributed?” Repeat immediately after the sample receipt. Hypotheses are warmth from portrait and gold, uncertainty from “Awaiting review”. Code warmth, uncertainty, neutral, mixed and other themes before showing revised wording. Compare independent groups and retain contrary answers.
3. Start at the gate. “Find a two-hour visit, tell me what it costs and use the example to see what happens next. Change one detail. What has been arranged?” Success means locating $900, retaining the edit, reaching the receipt and recognizing no reservation. Start a separate task at Letters. “Use the sample email to see what updates you could get. What happens next?” Success means understanding no send and how confirmation would work.
4. Record anonymous session code, task, unassisted / assisted / incomplete, hesitations, errors, workaround and verbatim explanation. Count each outcome over attempts per task and device. Repeat unchanged tasks after edits. No attempts were observed, so no success rate or sentiment estimate is available.

**ADV-11.** Test the hypothesis that price uncertainty drives Review → rates revisits. For a defined 28-day window count unique eligible sessions returning to rates after Review over sessions reaching Review, split by narrow/wide and priced/inquiry. Compare completion with and without the detour, check repeats and distinguish intentional service changes. Use the conversion report’s event sequence. No dated behavior export or session records supplied. Counts and causes remain unknown.
