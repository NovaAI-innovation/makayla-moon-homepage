# Makayla Moon · Conversion audit

**MKT-01 through MKT-08 · December 16, 2026 · MM-OH local preview**

**Keep the price visible through Review and make the signup outcome unambiguous.** A visitor choosing the $900 option loses the price and encounters the age gate again when checking rates. The inline newsletter announces membership even though it sends nothing. Both paths can be improved and retested locally.

Five modules complete for the reviewed scope, two partial for missing measurement data and one pending at the owner's request. The preview demonstrates a journey. It cannot establish bookings, subscriber growth or the size of any lost opportunity.

## Scope and evidence

The run brief was blank. I treated an eligible request received for review as the primary business goal and a confirmed Moon Letters subscription as secondary. These priorities are assumptions. Platform discovery is a separate visitor task. If discovery has priority, keep the current hero order until tested.

Reviewed index.html, booking.html and newsletter.html at commit c691702358969786c6b57ed2fa600d51ef89d580. Windows, anonymous visitor, Playwright Chromium 145.0.7632.6, 1×, 390×844 and 1440×900. Local file previews and intercepted HTTPS responses with synthetic input. Reduced motion on journey checks. Reused same-revision design and UX evidence including standard-motion captures. No production access, external destination visits, Studio session, live delivery, real submission, participant study or site changes. Severity and predicted effects are expert judgments.

## Revision order

### 1 · UX-04-01 · Carry the quote into the request
**Medium usability issue · MKT-01/02/04/06/08**

[Rates](evidence/rates.txt) show $250 for 30 minutes and $900 for two hours. Accessible link names omit the price. The chosen service carries into [Plans](evidence/plan.txt) and [Review](evidence/review.txt) without the amount. [View rates on mobile and Services on desktop](evidence/actions.txt) return through the age gate. Enter restores Services. Checking cost can interrupt a decision just before disclosing details.

Use the same rate record for the accessible link and a wrapping duration, price and currency summary on both steps. Show “Quote required” for inquiries. **Retest** both priced routes, change the service and edit from Review. Each step must agree with the selected row without leaving the form. Keep eligibility checks.

### 2 · UX-05-01 · Separate preview, pending and confirmed
**Medium usability issue · MKT-01/02/04/08**

[Join the list](evidence/inline.txt) displays “You’re on the list” above a statement that nothing was sent. [Standalone preview](evidence/preview.txt) says “Preview complete”. Someone reading only the heading may stop before confirmation.

Put “Preview only · nothing will be sent” above the inline action and use “Preview signup”. **Retest** both local forms for “Preview complete”, a simulated send for “Check your messages” and a successful confirmation for membership. A failed or expired link must never assert membership.

### 3 · MKT-04-01 · Explain data handling in the current mode
**Medium usability issue · MKT-04/06/08**

[Home Privacy](evidence/privacy390.png) describes local sample data. [Newsletter Privacy](evidence/signupPrivacy390.png) says contact details and consent history are stored and refers to a sender above. This mixes operational claims with a sample form. It leaves visitors unsure who receives sensitive information.

Label the local policy as a demonstration and describe actual preview behavior first. Preserve the message visibility warning and separate opt-outs. **Retest** both dialogs in preview for consistent wording. Before collection, have the owner verify sender and contact, provider access, retention and deletion against the deployed configuration and replace draft text. Verify each channel independently.

### 4 · VIS-05-01 · Reveal the first Contact field
**Medium defect · MKT-01/02/06**

Continue from Plans at [390×844](evidence/settled390.png). The 64 px header conceals Contact and Full name. [Desktop](evidence/settled1440.png) clears them. Visitors may hesitate before entering personal details. Offset step scrolling by the sticky header height. **Retest** Continue, Back and Edit with touch and keyboard. The active heading and first label must be visible without corrective scrolling at both widths.

### 5 · MKT-04-02 · Clarify payment exceptions before Review
**Medium usability issue · MKT-04/06/08**

[Terms](evidence/terms390.png) opens [deposit guidance](evidence/deposit390.png). Local dates require 20%, domestic fly-ins 50% and international travel prepayment. [Service copy](evidence/actions.txt) also describes prepaid coffee and possible extra hotel costs. The local rule alone cannot tell a coffee visitor what applies. Cancellation guidance covers 24–48 hours and three days or more, directing other cases to questions. Contact only opens a sample form.

Have the owner confirm currency, exceptions, charges and uncovered windows. Add the applicable short rule beside the quote and an expandable policy before Contact. **Retest** local coffee, ordinary local, domestic and international examples. Each must identify the applicable amount or quote process, when payment is due, cancellation route and any unknown costs. Never imply the preview takes payment.

### 6 · MKT-02-01 · Verify the hosted signup dependency
**High impact if hosted signup is required · Conditional deployment risk, improvement opportunity · MKT-01/02/04/07**

The [local form](evidence/newsletter390.png) runs in file mode. With the same HTML on a [simulated HTTPS origin](evidence/branches.txt) returning 404 for /api/newsletter/config, the [form is unavailable](evidence/static390.png). src/newsletter.html selects preview by file protocol. README local preview guidance can mislead someone serving static files. Production status is unknown.

Document the two modes. Verify the configured endpoint before promoting signup. **Retest** with open, closed and missing configuration. Only open should permit confirmation requests. Closed and error states must explain the next step. Keep failures explicit. On an authorized staging system verify receipt, confirmation and opt-out with test accounts.

### 7 · VIS-08-01 · Skip unavailable Support
**Medium usability issue · MKT-02/06/08**

[Menu](evidence/menu390.png) and the [section sequence](evidence/home.txt) promote [unavailable Support](evidence/payments390.png). This adds an empty stop before Letters. Hide the destination while empty. **Retest** Etiquette → Letters in one step, matching menu and section counts, then enable one option and verify restoration.

### 8 · MKT-03-01 · Test a direct route to rates
**Low priority improvement opportunity · MKT-01/02/03/06**

[Mobile](evidence/stable390.png) and [desktop](evidence/stable1440.png) emphasize identity and social discovery. Scroll leads to Platforms. A rate seeker must infer where to go. Test “Services & rates” beside “Online platforms” after entry. **Retest** each route for the correct focused section, readable controls at both widths and unchanged eligibility prompts. Adoption depends on the experiment below.

## Action inventory and first impressions

These are expert readings. For each comprehension check, show each width separately for five seconds to fresh adult participants, hide it, ask what is offered and what they would do next, then restore it for a first click. Proposed pass criterion per view and width is four of five correct explanations and first actions, with zero mistaken claims of payment, reservation or subscription.

| View in journey order | Visible choices and observed outcome | Revision and comprehension check |
|---|---|---|
| [Gate phone](evidence/gate390.png) · [desktop](evidence/gate1440.png) | Name, location, 18+ entry and Exit precede the offer. Enter exposes the home view. | Keep Exit equally discoverable. Add “Dates 21+” to distinguish browsing eligibility. Ask for both thresholds and the exit control. |
| [Home](evidence/stable390.png) · [desktop](evidence/stable1440.png) | Portrait, crest, Edmonton and “Content creator, digital artist & companion” establish identity. Menu, Scroll and social links compete. [Menu desktop](evidence/menu1440.png) provides a section route. | Test item 8. Ask visitors to name the offer and city and locate rates or platforms unaided. |
| [Platforms](evidence/platforms390.png) · [desktop](evidence/platforms1440.png) | Follow, Watch live, subscription, wishlist and shop links lead offsite. Gallery offers collection views then Services. | Preserve destination names and new-tab cues. Check visitors can predict the external destination before leaving. |
| [Services](evidence/services390.png) · [desktop](evidence/services1440.png) | Expand rates to pick a service. Request a date and Etiquette’s Start a request open blank Plans. [Travel, VIP, custom and texting](evidence/branches.txt) preselect options 16, 17, 18 and 15. | Label generic preview links “Preview a request”. Ask visitors to distinguish a specific selection from a blank request. Preserve each matching preselection. |
| [Booking](evidence/booking390.png) · [desktop](evidence/booking1440.png) | Make a request, 21+ dates, usual email reply within 24 hours, preview warning and Fill example appear early. Continue leads to Contact and Review. Edit competes with Preview receipt. [Receipt](evidence/receipt.png) explains no reservation or email. | Keep the warning above Fill example. Add item 1. Ask what happens next, whether time is held and where to check price. |
| [Inline Letters](evidence/letters390.png) · [desktop](evidence/letters1440.png) | Join the list competes with See the collections. The secondary signup page link opens newsletter.html. | Apply item 2 and label the link “Email or text options”. Ask where texts are offered and whether Join sends anything. |
| [Moon Letters](evidence/newsletter390.png) · [desktop](evidence/newsletter1440.png) | Collection news and offers precede separate email and text choices and age check. Preview signup falls below the phone fold and appears on desktop. Return to site competes. | Explain preview and per-channel confirmation above choices. Ask what arrives, which channels are optional and when membership begins. |
| [Footer Contact](evidence/contact390.png) · [desktop](evidence/contact1440.png) | Get in touch → View form opens sample booking only. Footer Newsletter returns to inline Letters. Privacy and Terms open dialogs. | In preview label Contact “Request form preview”. Verify a question can be entered in notes and nobody expects a delivered message. |

## Audience, credibility and persuasion

| Task and evidence strength | Promise, concern and smallest useful change | Validation |
|---|---|---|
| Online follower · explicit Follow and Watch live labels | Portraits and collection samples illustrate style. External account ownership and merchant identity are unverified. Keep platform names visible at the handoff. | Owner checks each [destination](evidence/home.txt), including differing handles and the Shopify host. Ask visitors who will receive data. Track outbound intent separately. |
| First date inquiry · explicit age, city and screening copy | A clear duration ladder aids comparison. Price, privacy and whether a request reserves time matter by inference. Apply 1, 3 and 5. | Ask for total, deposit and commitment before entering details. Check valid requests per start. |
| Returning or remote visitor · explicit preferences and inquiry options | Selected services persist, but a travel inquiry still presents city, location and Edmonton time. Clarify which details are tentative. | Ask travel and VIP testers to explain time zone and quote status. Compare review completion by route. |
| Privacy-conscious subscriber · inferred concern from opt-outs and name warning | Collection updates have a clear benefit. Put the on-screen sender warning before SMS consent. Keep each choice independent. | Ask testers how to stop one channel while keeping the other. Check confirmation and opt-out by channel. |

The [review copy](evidence/review.txt) and src/content.json establish the advertised reply expectation. Only the owner’s response records can substantiate it. Verify location, rates, identity, screening practice and availability before publication. [Draft terms](evidence/terms1440.png) acknowledge review is outstanding. The photos demonstrate visual style alone. No independent service proof was verified.

The [VIP terms](evidence/actions.txt) describe prepaid use within 30 days without automatic renewal. The 24-hour newsletter link lifetime is a confirmation constraint. No countdown or low-stock claim appeared on the reviewed paths. Keep deadlines next to the affected choice, verify them against actual rules and avoid artificial urgency. Measure comprehension and valid completions before adding persuasion copy.

Related defects remain under their prior IDs. [UX-09-01](evidence/blank.txt) and [UX-09-02](evidence/additional.txt) allow blank-looking required values and “abc” for phone. Reject these before Review and retain corrected inputs. [UX-09-03](evidence/fixtures.txt) exposes “Failed to fetch”. Explain uncertainty and retry without losing consent. Verify each with synthetic data before counting a valid request or send.

## Measurement and funnel handoff

**Observed** evidence consists of linked UI states, source and intercepted responses. **Inferred** effects include hesitation, confusion and potential loss. Verify through the tests below. MKT-02-01 severity is provisional. No confirmed critical blocker in local preview.

**Blocked baseline** — No dated ordered event export, agreed attribution window or production segment counts were supplied. The weekly snapshots and sample fallback in src/studio.js metricsData() cannot reconstruct a cohort. All step counts, rates and largest losses are unknown. A simulated receipt, a confirmation request and an external click each have a different meaning.

| Proposed sequence | Unit, entry and outcome |
|---|---|
| booking_start → plans_valid → contact_valid → review_view → request_received | One opaque attempt per new Plans visit, retained on edits and rate returns. Count the first ordered occurrence per attempt within a session ending after 30 minutes idle. Start over begins a new attempt. Primary rate is distinct attempts accepted for review by the server divided by distinct starts. Confirmed dates require a separate downstream record. |
| entered_home → services_view → booking_start → request_received | One post-gate session in the same window. Diagnose discovery separately. Direct booking links enter only the booking funnel. Keep generic, rate-selected and inquiry routes distinct. |
| signup_start → confirmation_requested → channel_confirmed | One opaque attempt per selected channel starting at selection or first inline email interaction. Carry its ID through server confirmation across devices. Measure confirmed starts per channel within 24 hours of the first successful send, allowing a full observation window. Count unsent starts as failures once the start session ends. Deduplicate retries and repeat link opens. |
| platform_view → outbound_click | One session per destination. Stop observation at handoff. No inference about third-party subscriptions or sales. |

Instrument server outcomes and matching start IDs first, then intermediate steps, errors and entry source. Keep UTC timestamp, environment, event ID, opaque attempt/session ID, device class, broad entry route and channel only as needed. Exclude sample, test and automated traffic. Omit names, contact values, notes and exact service choices. Review collection with the owner before enabling it. Compare client totals to server acknowledgments. Report orphan or out-of-order events independently without inventing missing steps.

For a first baseline, use four complete weeks after validation and allow the last cohort to mature. For each device and entry route, count distinct units reaching each ordered prefix. Divide each count by the previous count for step completion and by entry count for cumulative completion. Report final divided by entry overall. Rank previous minus current for absolute loss and that difference divided by previous for relative loss. Leave zero denominators undefined. Check instrumentation gaps, repeat visits, intentional browsing, unavailable configuration and delivery failures before attributing exits to copy.

## Ranked hypotheses for later testing

Correct misleading states and validation defects for everyone first. These optional comparisons require working endpoints and a verified baseline. Randomize eligible sessions evenly, preserve assignment through return visits and compare concurrent groups by original assignment. Set sample size and duration from baseline traffic and the smallest worthwhile change before launch. Proposed decision rule for each row requires a positive lower bound on the 95% confidence interval for the primary difference and no deterioration in the listed guardrail rate. Treat insufficient data as inconclusive.

| Rank and hypothesis | Control versus variant | Primary measure | Guardrail |
|---|---|---|---|
| 1 · Persistent price reduces backtracking | Current rate table versus the same rate repeated on Plans and Review | Requests received per priced start | Corrections requested per received request |
| 2 · Earlier payment context helps qualified visitors decide | Verified policy link versus link plus contextual summary before Contact | Valid reviews per start | Requests received per start |
| 3 · A named shortcut improves discovery | Current hero versus Services & rates alongside Online platforms | Requests received per entered home session | Platform clicks per entered session |
| 4 · Clear channel choices improve confirmation | Corrected signup page link versus Email or text options | Channel confirmations per eligible Letters session, by channel | Seven-day opt-outs per confirmation |

## Coverage by numbered check

Complete means complete for the local scope. Overall result **Partial**. Benchmarking stays pending by request. Resume only if comparison targets or criteria are later approved.

| Module | 1 | 2 | 3 | Result |
|---|---|---|---|---|
| MKT-01 · Conversion | Checked · [walkthrough](evidence/touch.txt), funnel definitions | Blocked · dated baseline absent | Checked · ranked tests | Partial |
| MKT-02 · Actions | Checked · inventory | Checked · [routes](evidence/actions.txt), [branches](evidence/branches.txt) | Checked · revisions 1, 2, 6, 7 and inventory | Complete |
| MKT-03 · First impression | Checked · paired gate and page captures | Checked · offer and audience cues | Checked · view tests and MKT-03-01 | Complete |
| MKT-04 · Trust | Checked · credibility review, MKT-04-01 | Checked · MKT-04-02 and external handoffs | Checked · owner verification and retests | Complete |
| MKT-05 · Benchmarking | Blocked · pending | Blocked · no comparison | Blocked · no ranking | Blocked |
| MKT-06 · Audience | Checked · task evidence | Checked · audience map | Checked · validation column | Complete |
| MKT-07 · Funnel | Partial · proposed sequences, actual event contract missing | Blocked · ordered counts absent | Checked · gap analysis and measurement priorities | Partial |
| MKT-08 · Persuasion | Checked · promise and proof | Checked · payment, deadlines and commitment | Checked · revisions 1–3, 5 and ranked tests | Complete |

### Captures

- [actions.txt](evidence/actions.txt)
- [additional.txt](evidence/additional.txt)
- [blank.txt](evidence/blank.txt)
- [booking1440.png](evidence/booking1440.png)
- [booking390.png](evidence/booking390.png)
- [bounds.txt](evidence/bounds.txt)
- [branches.txt](evidence/branches.txt)
- [contact1440.png](evidence/contact1440.png)
- [contact390.png](evidence/contact390.png)
- [deposit1440.png](evidence/deposit1440.png)
- [deposit390.png](evidence/deposit390.png)
- [fixtures.txt](evidence/fixtures.txt)
- [gate1440.png](evidence/gate1440.png)
- [gate390.png](evidence/gate390.png)
- [home.txt](evidence/home.txt)
- [inline.png](evidence/inline.png)
- [inline.txt](evidence/inline.txt)
- [invalid.txt](evidence/invalid.txt)
- [keys.txt](evidence/keys.txt)
- [letters1440.png](evidence/letters1440.png)
- [letters390.png](evidence/letters390.png)
- [menu.txt](evidence/menu.txt)
- [menu1440.png](evidence/menu1440.png)
- [menu390.png](evidence/menu390.png)
- [newsletter1440.png](evidence/newsletter1440.png)
- [newsletter390.png](evidence/newsletter390.png)
- [payments390.png](evidence/payments390.png)
- [plan.txt](evidence/plan.txt)
- [platforms1440.png](evidence/platforms1440.png)
- [platforms390.png](evidence/platforms390.png)
- [preview.txt](evidence/preview.txt)
- [privacy1440.png](evidence/privacy1440.png)
- [privacy390.png](evidence/privacy390.png)
- [rates.txt](evidence/rates.txt)
- [receipt.png](evidence/receipt.png)
- [receipt.txt](evidence/receipt.txt)
- [review.png](evidence/review.png)
- [review.txt](evidence/review.txt)
- [services1440.png](evidence/services1440.png)
- [services390.png](evidence/services390.png)
- [settled1440.png](evidence/settled1440.png)
- [settled390.png](evidence/settled390.png)
- [signupPrivacy1440.png](evidence/signupPrivacy1440.png)
- [signupPrivacy390.png](evidence/signupPrivacy390.png)
- [stable1440.png](evidence/stable1440.png)
- [stable390.png](evidence/stable390.png)
- [static390.png](evidence/static390.png)
- [terms1440.png](evidence/terms1440.png)
- [terms390.png](evidence/terms390.png)
- [touch.txt](evidence/touch.txt)
