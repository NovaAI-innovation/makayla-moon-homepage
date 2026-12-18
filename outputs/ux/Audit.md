# Makayla Moon · Visitor UX audit

**UX-01 to UX-09 · December 16, 2026 · Local preview**

**Fix the mobile Contact transition and preserve the quoted price through Review first.** Both tested booking routes reached a sample receipt. Visitors could edit details and return without losing the example data. The main risks are losing context, accepting unusable contact information and presenting a preview as a completed signup.

**Six modules complete for scope, three partial.** Nine prioritized findings include three from the design audit under their original IDs. No confirmed critical or high-severity blocker. No site changes.

## Run and limits

The UX pack contained an empty brief. I continued the design audit's visitor scope on MM-OH commit `c691702358969786c6b57ed2fa600d51ef89d580`. I assumed discovery, request preview and Moon Letters were the priority tasks. Anonymous visitor, Windows host, Playwright Chromium 145.0.7632.6, 1×, reduced motion, local root HTML. Touch used Chromium mobile emulation at 390×844. Keyboard used 1440×900 and 390×844. No production, Studio, real contact data, external accounts or live messages. A fake origin intercepted newsletter requests inside the browser. The previous design captures are from the same commit with standard motion.

Observed results below come from rendered states, source and fixtures. Impact, severity and workload predictions are expert judgments. No participant data, conversion figures or formal accessibility certification.

## Prioritized revisions

### 1 · VIS-05-01 · Contact opens beneath the booking header
**Medium defect · UX-01/05/06/07/08 · Orientation and focus**

Continue scrolls the new fieldset to the top. At [390×844](evidence/contact.png) the 64 px bar hides the heading and Full name label. Repeated at [360×740](evidence/settled360.png) and with normal motion at [390](evidence/settled390.png). The desktop [comparison](evidence/settled1440.png) clears it. At 390 wide the label box clears at height 894 and the legend at 929. See [bounds](evidence/bounds.txt) and src/booking-script.js go(). The active fieldset remains partially visible, so this alone does not establish WCAG 2.4.11 failure.

Visitors may have to scroll up to identify the first input. Scroll the stepper into view with the header height plus 15 px clearance and retain fieldset focus. **Accept** when Continue, Back and Edit details expose the active step, heading and first label without manual scrolling at 360×740, 390×844, 844×390 and 1440×900.

### 2 · UX-04-01 · Price disappears after selection
**Medium usability issue · UX-01/02/03/04/08 · Recognition and decision support**

[Rate rows](evidence/rates.txt) show $900 for two hours and $250 for 30 minutes. Their accessible names omit price. The [selected option](evidence/plan.txt) and [Review](evidence/review.txt) retain name and duration only. The [second journey](evidence/keys.txt) confirms the same omission. See priceRows in src/site.js and optionName and review in src/booking-script.js.

Visitors must remember one price or leave the form for View rates. Include duration, name and price in visible order in each rate button's accessible name. Display the selected rate below Service and in Review, using the same pricing data. Preserve inquiry-only options without inventing a price. **Accept** when both routes expose the correct amount in the accessibility tree and on both screens, updating after a change. Required price lookups during Review should fall from one to zero for someone who forgot the amount.

### 3 · UX-09-01 · Whitespace passes required fields
**Medium defect · UX-01/05/09 · Error prevention**

Fill example, replace Full name with three spaces and review. The [summary omits Name](evidence/blank.txt). Three spaces in City produce “· To be arranged” in [another run](evidence/additional.txt). Native required checks accept spaces before review() trims values. A visitor can preview incomplete details.

Trim required text before advancing and identify the first empty field. **Accept** when each case stays on the correct step with a focused field and specific message. Correct it and confirm all other values persist and the summary includes the repaired value.

### 4 · UX-09-02 · Phone preference accepts letters
**Medium defect · UX-01/05/09 · Error prevention**

Choose Returning client → Phone call, type “abc” as phone and continue. [Review shows Phone call · abc](evidence/additional.txt). A preferred contact method could be unusable. The demonstration sends nothing.

Reject values without a plausible phone number, explain the expected format and preserve international input. **Accept** when Phone call and Text message reject “abc”, accept a supported sample number and show it on Review. Switching to Email must remove the phone requirement and omit the old number.

### 5 · UX-05-01 · Inline signup announces membership too early
**Medium usability issue · UX-01/02/05/09 · Outcome clarity**

On #letters enter sample email, consent and Join. [The heading says “You’re on the list”](evidence/inline.txt) while the body says nothing was sent and confirmation would be required. [Standalone preview](evidence/preview.txt) correctly says “Preview complete”. Visitors scanning the heading may believe they subscribed.

Use “Preview complete” for both local results. Reserve membership language for confirmed subscriptions. **Accept** when the focused inline result clearly says nothing was sent, the simulated signup requests confirmation and only a successful confirm response asserts membership.

### 6 · UX-09-03 · Connection failure exposes a technical message
**Medium usability issue · UX-01/05/09 · Recovery**

Abort the intercepted subscribe request. [Offline fixture](evidence/fixtures.txt) displays “Failed to fetch”. Focus moves to notice and the address survives. A visitor cannot tell whether to wait or retry. The next simulated successful attempt worked.

Explain that sending could not be verified, ask visitors to check their connection and any incoming link, and offer retry. **Accept** when offline and interrupted requests preserve consent and address, show recovery guidance, enable one retry and never claim success until a valid response arrives.

### 7 · VIS-03-01 · Selected service clips on small phones
**Medium defect · UX-04/06/07/08 · Readability**

The closed native Service control loses the duration unit at [320](evidence/long320.png) and part of it at [360](evidence/booking360.png). Compare [370](evidence/select370.png) and [380](evidence/select380.png). Text measures 238 px before padding and the arrow. The field is only 236 px at 320. The last letter is partly cut at 370 and clear by 380. This is a reflow concern under 1.4.10, pending actual zoom testing.

Show a wrapping duration and price summary just below Service, coordinated with UX-04-01. **Accept** when the full two-hour and 30-day choices remain readable with the select closed from 320 through 390, with no horizontal page scrolling.

### 8 · VIS-08-01 · Support navigation ends at unavailable content
**Medium usability issue · UX-01/02/03/04 · Information scent**

The menu and [Next · Support](evidence/etiquette390.png) direct visitors to [an unavailable section](evidence/payments390.png). Remove both invitations while options are absent and link Etiquette directly to Letters. **Accept** when the route takes one transition instead of two, section counts match and enabling an option restores the destination.

### 9 · UX-08-01 · Booking lacks personal input purpose tokens
**Low improvement opportunity · UX-07/08 · Provisional WCAG 1.3.5**

Booking disables form autocomplete and [Full name, email and phone](evidence/bounds.txt) have no autocomplete tokens. Standalone signup supplies email and tel. Visitors relying on input assistance may face extra typing. Keep preview data precautions. **Accept** when the intended visitor form exposes name, email and tel purposes, and supported autofill is verified with a synthetic profile. Confirm the production form's intended collection of personal information before making a conformance finding.

## Task paths and interaction matrix

| Trigger and decision | Observed response and outcome | Target or finding |
|---|---|---|
| Enter → Menu → Next → Services | Touch menu initially selected Gallery. Next and the selected tile moved focus to #services. [Trace](evidence/additional.txt) | Retain explicit Previous and Next alongside gestures. |
| Services → In person → two-hour row | Touch opened booking.html?service=3 with the correct service. Blank Continue focused City. Fill example → Contact → Review → Edit details → Back retained city and email. Preview receipt explicitly denied a reservation. Start over cleared fields. [Trace](evidence/touch.txt) | 1–4 and 7. Keep preview and age guidance. |
| Keyboard alternate → first rate | Enter → gallery → Services disclosure → first row → service=0 → Fill example → Continue → Review → Preview receipt. [Trace](evidence/keys.txt) | Same destination with a different selection. Keep preselection. |
| Direct booking.html → Plans | 19 service choices. City, location and scheduling depend on service. First meetings default to email. Returning clients can choose another channel. Reload cleared sample values. | Keep conditional questions and the preview warning. Provide the chosen price in place. |
| Menu or gallery → reverse | Shift+Tab twice from home reached Menu. Enter opened it, arrow moved selection, Escape returned focus. Gallery Right advanced to 02/04 and Escape restored the chosen issue. | Preserve focus return. Forward Tab from home starts after the header. The initial forward-only menu probe missed it. |
| Menu → Letters or Newsletter → #letters | Both names reference the same section. Missing consent focused the checkbox. Checking it allowed preview. Reset restored email focus. | 5. Keep independent consent. |
| Direct newsletter.html → channel → address → adult check → preview | Without a channel the notice requested one. Keyboard and touch reached preview. Email selection revealed its field. | Retain channel choice and confirmation terms. |
| Etiquette → Support → Letters | No available action at the intermediate destination. | 8. Skip unavailable content. |

The homepage groups external profiles, gallery collections, rates, etiquette and letters. Rate categories use disclosures. The visual menu has six cards and separate shortcuts. Booking has View rates plus an etiquette link, with header Services and Etiquette hidden at 920 px and shown at 921. Standalone signup has Return to site. No site search or filters were needed for these paths. The 18+ entry and 21+ date guidance serve different decisions. No observed participant wrong turns or measured drop-off.

## Edge states and recovery

[Fixture log](evidence/fixtures.txt) records simulated HTTP results with sample email and synthetic consent text. Counts are cumulative browser requests intercepted locally.

| Reproduction | Observed | Expected disposition |
|---|---|---|
| Empty channels / config 503 | Closed / temporarily unavailable messages | Keep distinct messages. |
| Submit twice during pending response | Requesting confirmation, button disabled, one request per pair of clicks | Keep duplicate prevention. |
| 422 email / 429 / 502 failed email | Address correction / one-hour wait / check delivery and wait five minutes. Focus on notice, address retained. | Retain targeted recovery. |
| Aborted request → delayed 200 | Technical error, then Check your messages. No membership claim. | Fix 6. |
| Confirm 410 → new simulated valid link → stop 200 | Expired-link guidance, then confirmed and unsubscribed states | Correct for fixture responses. No delivery or backend proof. |
| Booking invalid email at reduced height → correct → receipt | Native error focused email. Correcting it resumed Review and receipt. | Preserve values and focus. |
| Booking reset / reload | Cleared sample data as preview warns | No storage change proposed. |

No real booking backend exists in this sample. A prolonged stalled request, actual provider timeout, partial two-channel delivery, server-side deduplication and real confirmation links remain unverified. An aborted request is distinct from a timeout.

## Responsive, mobile and accessibility evidence

[Width sweep](evidence/widths.csv) covers index after entry, booking with a long selection and signup with both channels selected. Each used widths 320, 340, 350, 360, 370, 371, 380, 390, 440, 441, 510, 511, 600, 760 at height 844 and 761, 810, 811, 920, 921, 979, 980, 1030, 1031, 1050, 1051, 1200, 1440 at height 900, then 844×390 landscape. No document exceeded its viewport. The sweep measured layout, with selected visual captures. “Aligned” rows repeat fieldset scroll positioning after resize. The newsletter changes from stacked to split at 811. The booking header changes height at 761. See [landscape home](evidence/indexLandscape.png), [booking](evidence/bookingLandscape.png) and [signup](evidence/newsletterLandscape.png).

Touch emulation completed the request and email preview. [Measured controls](evidence/keys.txt) include Menu 76×44, gallery rows 343×64 and consent 24×24. Footer controls are 17 px high with spacing between rows. Size alone does not resolve the WCAG 2.5.8 spacing exception. Browser email, date, time and telephone controls are present. The [390×480 reduced-height check](evidence/additional.txt) verified correction and progression. It cannot reproduce a real virtual keyboard.

Accessibility reference is [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/). axe-core 4.14.1 ran on 11 states. JSON records passes, incomplete rules and violations. Accessibility snapshots record landmarks, headings, form labels, selected option, dialog controls and status text. They do not establish what speech software announces.

- **2.1.1, 2.4.3, 2.4.7** · Keyboard results are in keys and additional. Menu and viewer dismissal restored focus. Booking focused fieldsets and the receipt. Review visible focus further with assistive technology.
- **2.5.3, 4.1.2** · axe flagged gallery rows and menu tiles. Manual comparison found “View Evergreen” includes “Evergreen”, and “platforms” preserves the word beside its number. Number and frame metadata differ. Treat as candidates, not confirmed failures. Rate names omit visible pricing and reorder duration. See 2 and [W3C label guidance](https://www.w3.org/WAI/WCAG22/Understanding/label-in-name.html).
- **1.3.5, 3.3.1, 3.3.3, 4.1.3** · See 3, 4, 6 and 9. Native invalid fields received focus. The signup notice has status semantics and received focus. [Input purpose guidance](https://www.w3.org/WAI/WCAG22/Understanding/identify-input-purpose.html).
- **1.1.1, 1.4.3, 1.4.10, 1.4.11** · Sample portraits had descriptions. [Prior contrast measurements](evidence/ratios.txt) include 5.17 to 1 for hovered Join and 5.64 to 1 for field edge against fill. Scroll ratios are nominal only. Some axe contrast checks remain incomplete. No time-based media encountered. Width 320 tests reflow only. See 7.

## Module coverage

Each numbered column follows the corresponding check in the supplied pack.

| Audit | 1 | 2 | 3 | Result and evidence |
|---|---|---|---|---|
| UX-01 Heuristics | Checked | Checked | Checked | Complete for scope. Queue maps actions, feedback and heuristics. |
| UX-02 Journey | Checked | Checked | Checked | Complete for scope. Touch and keyboard routes, alternate rate, preview receipt. |
| UX-03 Architecture | Checked | Checked | Checked | Complete for scope. Paths, responsive links, findings 2 and 8. |
| UX-04 Cognitive load | Checked | Checked | Checked | Complete for scope. Choice counts, rate recall and transitions. |
| UX-05 Interaction | Checked | Checked | Checked | Complete for scope. Interaction matrix and reversal traces. |
| UX-06 Responsive | Checked | Checked | Checked | Complete for scope. Widths, bounds, findings 1 and 7. |
| UX-07 Mobile | Checked | Partial | Partial | Partial. Repeat on physical iOS Safari and Android Chrome with keyboard open, rotation and autofill. |
| UX-08 Accessibility | Checked | Partial | Checked | Partial. Run NVDA with Chromium and VoiceOver with Safari, verify announcements, focus, 200% text and 400% browser zoom. |
| UX-09 Edge states | Checked | Partial | Partial | Partial. Add stalled and mixed-channel fixtures and verify delivery and duplicate handling in authorized staging. |

## Evidence files

PNG files show rendered states. Matching TXT files contain accessibility snapshots where available. JSON files are axe results. The text and CSV logs document the separate interaction and measurement runs.

### Captures

- [additional.txt](evidence/additional.txt)
- [blank.png](evidence/blank.png)
- [blank.txt](evidence/blank.txt)
- [booking340.png](evidence/booking340.png)
- [booking340.txt](evidence/booking340.txt)
- [booking350.png](evidence/booking350.png)
- [booking350.txt](evidence/booking350.txt)
- [booking360.png](evidence/booking360.png)
- [booking360.txt](evidence/booking360.txt)
- [booking370.png](evidence/booking370.png)
- [booking370.txt](evidence/booking370.txt)
- [booking371.png](evidence/booking371.png)
- [booking371.txt](evidence/booking371.txt)
- [booking380.png](evidence/booking380.png)
- [booking380.txt](evidence/booking380.txt)
- [booking390.png](evidence/booking390.png)
- [booking390.txt](evidence/booking390.txt)
- [bookingLandscape.png](evidence/bookingLandscape.png)
- [bookingLandscape.txt](evidence/bookingLandscape.txt)
- [bounds.txt](evidence/bounds.txt)
- [contact.json](evidence/contact.json)
- [contact.png](evidence/contact.png)
- [contact.txt](evidence/contact.txt)
- [etiquette390.png](evidence/etiquette390.png)
- [fixtures.txt](evidence/fixtures.txt)
- [gate.json](evidence/gate.json)
- [gate.png](evidence/gate.png)
- [gate.txt](evidence/gate.txt)
- [home.json](evidence/home.json)
- [home.png](evidence/home.png)
- [home.txt](evidence/home.txt)
- [index320.png](evidence/index320.png)
- [index320.txt](evidence/index320.txt)
- [indexLandscape.png](evidence/indexLandscape.png)
- [indexLandscape.txt](evidence/indexLandscape.txt)
- [inline.png](evidence/inline.png)
- [inline.txt](evidence/inline.txt)
- [invalid.png](evidence/invalid.png)
- [invalid.txt](evidence/invalid.txt)
- [keys.txt](evidence/keys.txt)
- [long320.png](evidence/long320.png)
- [menu.json](evidence/menu.json)
- [menu.png](evidence/menu.png)
- [menu.txt](evidence/menu.txt)
- [newsletter320.png](evidence/newsletter320.png)
- [newsletter320.txt](evidence/newsletter320.txt)
- [newsletterLandscape.png](evidence/newsletterLandscape.png)
- [newsletterLandscape.txt](evidence/newsletterLandscape.txt)
- [noChannel.json](evidence/noChannel.json)
- [noChannel.png](evidence/noChannel.png)
- [noChannel.txt](evidence/noChannel.txt)
- [payments390.png](evidence/payments390.png)
- [plan.json](evidence/plan.json)
- [plan.png](evidence/plan.png)
- [plan.txt](evidence/plan.txt)
- [preview.json](evidence/preview.json)
- [preview.png](evidence/preview.png)
- [preview.txt](evidence/preview.txt)
- [rates.json](evidence/rates.json)
- [rates.png](evidence/rates.png)
- [rates.txt](evidence/rates.txt)
- [ratios.txt](evidence/ratios.txt)
- [receipt.json](evidence/receipt.json)
- [receipt.png](evidence/receipt.png)
- [receipt.txt](evidence/receipt.txt)
- [review.json](evidence/review.json)
- [review.png](evidence/review.png)
- [review.txt](evidence/review.txt)
- [select370.png](evidence/select370.png)
- [select371.png](evidence/select371.png)
- [select372.png](evidence/select372.png)
- [select373.png](evidence/select373.png)
- [select374.png](evidence/select374.png)
- [select375.png](evidence/select375.png)
- [select376.png](evidence/select376.png)
- [select377.png](evidence/select377.png)
- [select378.png](evidence/select378.png)
- [select379.png](evidence/select379.png)
- [select380.png](evidence/select380.png)
- [settled1440.png](evidence/settled1440.png)
- [settled360.png](evidence/settled360.png)
- [settled390.png](evidence/settled390.png)
- [signup.json](evidence/signup.json)
- [signup.png](evidence/signup.png)
- [signup.txt](evidence/signup.txt)
- [touch.txt](evidence/touch.txt)
- [widths.csv](evidence/widths.csv)
