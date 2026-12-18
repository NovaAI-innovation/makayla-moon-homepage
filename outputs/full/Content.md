# Content audit

**CNT-01 to CNT-07 · December 17, 2026 · All seven complete for the local sample**

The clearest copy appears at booking entry. It gives the age rule, expected response, reservation condition and sample warning together. Carry that precision into the price rows, eligibility rules and signup results. The biggest editorial risks are promises a visitor could reasonably read two ways.

[Run, scope and priorities](Audit.html) · [Rendered headings and copy](../ux/evidence/home.txt) · [Expanded policies and dialogs](../conversion/evidence/actions.txt) · [Service routing](evidence/edges.txt)

## Inventory and reading order

Content owners were unspecified. These are proposed sources of truth. Keep commercial terms with the service owner and delivery or data handling statements with the operator who can verify them. The source cited describes current wording, not verified business practice.

| Page and task | Current order and purpose | Disposition and proposed order |
|---|---|---|
| Entry and home · identify offer | 18+ decision → Makayla Moon → Find me online → The Gallery → Time together → Before we meet → Show support → Moon Letters → footer | Keep age choice, location and role. Preserve platform groups and visual proof. Add the proposed rates shortcut only if requests take priority. Skip empty Support (VIS-08-01). Put eligibility and cost above the relevant choice. Keep etiquette after Services. |
| Services · compare and ask | In person, Extended stays, Travel, Remote, Deposits & cancellations, Details & options, VIP arrangements | Keep grouped durations. Move exceptions before affected options. Link to one policy from each relevant row and Review. Use src/site.js policies as the editorial reference pending approval. Share rate data with booking. |
| [Booking](../ux/evidence/plan.txt) · request preview | Make a request → sample note → Plans → [Contact](../ux/evidence/contact.txt) → [Review](../ux/evidence/review.txt) → [receipt](../ux/evidence/receipt.txt). Age and screening repeat below. | Keep sample warning and screening where details are requested. Add cost and restrictions after selection, before contact. Use a sample-specific result heading. Keep src/content.json as the intro source. |
| [Inline Letters](../ux/evidence/inline.txt) · try email | Offer → address → consent → Join and collections → preview qualification → result | Move qualification before address. Keep consent beside the box. Put channel choice before the action. Share outcome vocabulary with standalone signup. |
| [Standalone Letters](../ux/evidence/signup.txt) · choose channels | Moon Letters → Stay in touch → choose channels → age → action → privacy | Preserve separate consent, timing and opt-outs. Move sender visibility warning beside text selection. Keep verified operational terms in the configured signup service. Mark demonstration language in src/newsletter.html. |
| Footer · check terms or reach someone | Contact opens a sample form link. Privacy and Terms contain draft language. | Label the preview route explicitly. Keep [Terms](../conversion/evidence/terms390.png) linked to the policy. Replace draft sections only after approval. Confirm a working contact route before promising replies. |

## New findings in editorial priority order

### CNT-06-01 · Eligibility disappears on direct entry

**Medium usability issue · CNT-01/02/05/06/07, ADV-04/06**. Observed Remote limits a month of messages to “established clients”. The [texting route](../conversion/evidence/branches.txt) selects service 15. [Form logic](evidence/edges.txt) requires only Service on Plans and src/booking-script.js defaults to First meeting. A new visitor can reach a [sample receipt](evidence/compare.txt) without seeing that qualification. This may suggest eligibility.

Add “Texting subscription · 30 days · for established clients” beside the selection and on Review. Confirm whether first inquiries are allowed before restricting the form. **Accept** when direct and rate-row visitors can identify the restriction before providing contact details, and changing to a call removes the texting qualification.

### CNT-01-01 · VIP duration needs a start date

**Medium usability issue · CNT-01/02/04/06, ADV-06**. In [VIP arrangements](../conversion/evidence/actions.txt), “Monthly or quarterly” sits beside “Use your VIP time within 30 days.” A reader cannot determine whether quarterly time expires in one block or renews in monthly allocations. No frequency data.

Pending a decision, use “VIP plans are prepaid and don’t renew automatically. Please ask how the 30-day use period applies to quarterly plans before choosing one.” Preserve nonrefundability, existing-date limits and discretionary emergency extension. **Accept** once the owner supplies an example quarterly start, allocation and expiry schedule and a reader can derive those dates from the card without help.

### CNT-02-01 · Travel fee boundaries are unclear

**Medium usability issue · CNT-02/03/04/06, ADV-06**. Travel uses “otherwise listed at $200” after the one-to-two-hour example. The basis for shorter and longer trips is unclear. A visitor could budget the wrong amount.

Split into driving, sponsored tour, flights and international. Use “I travel up to four hours from Edmonton for dates of at least three hours. Please arrange a location. A one-to-two-hour drive is listed at $100. Other drives are listed at $200. Ask which rate applies to your itinerary.” Confirm currency, rounding, direction and exceptions before publishing. **Accept** when the owner and a reader agree on examples at 45, 90, 120 and 180 minutes. Preserve minimums for flights and tours and the international surcharge.

## Voice, readability and state copy

Inferred voice rules from the [homepage](../ux/evidence/home.txt) and [booking introduction](../ux/evidence/plan.txt) follow. No approved guide was supplied.

1. Use first person for personal availability and preferences. Distinguish an expectation from a guarantee.
2. Use verb-led labels and name the consequence of sensitive actions.
3. Use short, neutral status language during errors and confirmations. State what happened and what to do.
4. Keep warmth in descriptions. Put limits, charges and deadlines in plain language before commitment.

Use **request** until personal confirmation, **reserved** only afterward, **preview** for simulation, **confirmation requested** for a send and **subscribed** only after verification. Reserve **established client** for the owner’s defined relationship. Confirm whether Returning client means the same thing.

| Current wording or state | Proposed copy or keep decision | Rule and acceptance condition |
|---|---|---|
| “Time together” and “Services & rates” | Keep both. Use “View services & rates” for the shortcut. | 4 · Find a two-hour rate without guessing a euphemism. |
| “I usually reply by email within 24 hours” | Keep only if supported. Otherwise use “I’ll reply by email. Your time is reserved once I confirm it.” | 1 · Verify operating practice. A visitor must distinguish reply from reservation. |
| “Request a date” / “Start a request” | “Preview a request” on local generic links | 2 · Both open blank Plans. A selected rate must carry its own duration and price (UX-04-01). |
| “Incall · My location” and “Outcall · Your location” | “My location (incall)” and “Your location (outcall)” | 4 · Ask who arranges the location. Retain To be arranged. |
| Missing or unusable details | “Enter your name.” / “Enter a phone number with digits, including the country code if needed.” | 3 · Show at first invalid input, retain other answers. See UX-09-01 and UX-09-02. |
| “Preview receipt” → “Awaiting review” | Keep button. Use “Sample receipt · Nothing was sent” above the existing explanation. | 2 · Reader states no email, payment or reservation. |
| “Join the list” → “You’re on the list” in preview | “Preview signup” → “Preview complete. Nothing was sent.” | 2, 3 · Both previews match. UX-05-01. |
| “Requesting confirmation…” | Keep while pending. After a verified request use “Check your messages. Open each link within 24 hours.” | 3 · One request despite repeat click. Keep existing advice for prior subscribers and STOP. |
| “Failed to fetch” | “We couldn’t verify sending. Check your connection and look for a confirmation link before trying again.” | 3 · [Offline fixture](../ux/evidence/fixtures.txt) must retain input and allow retry. UX-09-03. |
| “Check your messages” with an SMS failure | “We couldn’t verify your text confirmation. Check for a link before retrying.” Retain the five-minute wait where supported. | 3 · Name only the affected channel. Confirm response contract in TECH-04-02. |
| “You’re on the list” / “Unsubscribed” after confirmation or stop | Keep with channel name. Keep newest-link guidance on 410. | 3 · Only verified channel changes state. [Confirmation fixtures](../ux/evidence/fixtures.txt). |

**Scanning test.** The [deposit panel](../conversion/evidence/deposit390.png) compresses local, fly-in and international terms into one paragraph and changes from provider to visitor cancellation in the next. Use separate headings “Deposit by trip” and “If plans change”. Break the latter into “If I cancel, I return the full deposit”, “24–48 hours before, I may carry it forward”, “At least three days before, half may be refunded or the deposit applied to another date”, and “Other times, please ask before planning.” Preserve discretion. Confirm the coffee exception separately. At both widths ask readers to locate the fly-in percentage, explain a 36-hour cancellation and find a 60-hour answer without assuming a refund. Record first heading used, wrong turns and unresolved questions.

## Decision completeness

| Visitor question | Status and current answer | Needed before publication |
|---|---|---|
| May I enter or request a date? | Present · 18+ gate, 21+ in Services and booking | Preserve distinct rules. Add date threshold at entry if space permits. |
| Can I use this option? | Partial · Remote and Travel describe restrictions away from direct links | CNT-06-01 and a travel eligibility note in Plans. Confirm criteria. |
| What will I owe? | Partial · prices on home, no currency code in rows, hotel add-ons in Details | UX-04-01 and MKT-04-02. Owner confirms currency, deposits, exceptions and extras before Contact. |
| What happens after I request? | Present in preview · no submission. Response timing pending evidence | Keep the receipt disclaimer and validate any live timing against records. |
| Who keeps my details? | Partial · policy varies by page and mode | MKT-04-01. Confirm sender, provider, retention, deletion and contact. |
| Can I ask about an unlisted cancellation? | Missing working channel in sample · Contact returns to preview | Owner supplies a monitored route before relying on “ask”. |
| How do I leave? | Present as instructions · email link and SMS STOP | Confirm each provider action in staging and preserve independence. |
| Is Support available? | Present but late · unavailable after navigation | VIS-08-01. Hide the route until an option exists. |

## Coverage

| ID | 1 | 2 | 3 | Result |
|---|---|---|---|---|
| CNT-01 | Checked · inventory | Checked · VIP and duplicate terms | Checked · dispositions | Complete |
| CNT-02 | Checked · openings and actions | Checked · travel, reply and eligibility | Checked · rewrites | Complete |
| CNT-03 | Checked · inferred rules | Checked · state comparisons | Checked · glossary and edits | Complete |
| CNT-04 | Checked · density and terminology | Checked · cancellation and travel | Checked · scanning test | Complete |
| CNT-05 | Checked · state copy | Checked · form and fixture results | Checked · replacements | Complete |
| CNT-06 | Checked · decision questions | Checked · placement | Checked · owner dependencies | Complete |
| CNT-07 | Checked · reading orders | Checked · late qualifications | Checked · revised order and scan tasks | Complete |
