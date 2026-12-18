# Additional methods

**ADV-01 through ADV-11 · December 17, 2026 · Five complete for scope, five partial, one blocked**

[Run and priorities](Audit.html) · [Design](../design/Audit.html) · [Content](Content.html) · [Technical](Technical.html)

No participant sessions or behavioral exports were available. The observations below come from interface review. Hypotheses about feelings, attention, objections and abandonment are unmeasured. Scripts are ready for use with consenting adult participants and synthetic details.

## ADV-02 and ADV-07 · Reduced-detail review and competing cues

Each linked source was rendered at one tenth of its original width and height, rounding the height to the nearest pixel in Chromium. A 1.6 px CSS blur suppresses residual letters in this report. Inspect the thumbnails at native size with fine copy suppressed. The order below is a visual heuristic. Repeat the [same method](evidence/edges.py) after any change. Preserve the current portrait and gate decision.

| Source | Reduced view | Dominant shapes in order | Comparison and check |
|---|---|---|---|
| [Gate 390](../design/evidence/gate390.png) | ![Small gate](evidence/gate390-small.png) | Gold crest, bright name, filled action | Dark field isolates entry. Keep the secondary exit legible at full size. |
| [Gate 1440](../design/evidence/gate1440.png) | ![Wide gate](evidence/gate1440-small.png) | Name, crest, button | Centered decision survives. Retain restriction text and both actions. |
| [Home 390](../design/evidence/stable390.png) | ![Small home](evidence/stable390-small.png) | Portrait, name, text strip | Menu recedes. Test one named link if rates have priority. |
| [Home 1440](../design/evidence/stable1440.png) | ![Wide home](evidence/stable1440-small.png) | Portrait, gold mast, name | Silk draws attention away from Menu. Compare the contracted mast without changing the photo. |
| [Booking 390](../design/evidence/booking390.png) | ![Small booking](evidence/booking390-small.png) | Heading, notice, field stack | Preview distinction earns emphasis. Keep first label clear after Continue. |
| [Booking 1440](../design/evidence/booking1440.png) | ![Wide booking](evidence/booking1440-small.png) | Heading, panel, crest | Concentrated center column. Keep step emphasis and avoid another competing banner. |
| [Letters 390](../design/evidence/letters390.png) | ![Small Letters](evidence/letters390-small.png) | Heading, field area, gold action | Action survives. The note underneath does not. Move preview status ahead of input. |
| [Letters 1440](../design/evidence/letters1440.png) | ![Wide Letters](evidence/letters1440-small.png) | Bright photo, title, button | Protect the full photo credit and maintain button separation. VIS-07-01. |

Active-state checks add three constraints. The [menu](../design/evidence/menu1440.png) uses border, raised image and arrow to convey selection. Keep the arrow if reducing ornament and verify keyboard selection remains obvious. [Expanded prices](../ux/evidence/rates.png) displace the generic action but each row starts a request, so retain row actions and make their price accessible. In [Contact](evidence/webkit390contact.png) the persistent bar blocks orientation. Correct clearance before reducing functional labels. Retain the selection tick and preview warning. Earlier standard-motion captures and settled reduced-motion tests agree on the overlap. No measured distraction rate.

## ADV-04 · Promise and outcome

| Promise and inferred expectation | Observed outcome | Alignment criterion |
|---|---|---|
| “Request a date” suggests an inquiry | [Blank form](../conversion/evidence/actions.txt) with example, no transmission | Use Preview a request locally. Expect zero sends. |
| “The Ideal Rendezvous” at $900 suggests price carries forward | [Review](../ux/evidence/review.txt) retains service and duration alone | UX-04-01. Verify price before contact and after Edit. |
| “View rates” suggests immediate comparison | [Gate returns](../conversion/evidence/actions.txt) before Services | Keep the gate. Expose the selected rate in place. |
| “Preview receipt” suggests a simulation | [Sample receipt](../ux/evidence/receipt.txt) says no email or reservation | Preserve explanation. Test return via TECH-04-01. |
| “Join the list” suggests a subscription | [Inline result](../ux/evidence/inline.txt) claims membership before confirmation | UX-05-01. Reserve membership for verified confirmation. |
| “Send confirmation” implies each selected channel will be accounted for | [Mixed result](evidence/edges.txt) differs by status code | TECH-04-02. Validate channel-specific outcomes. |
| “Contact” implies a way to reach the owner | [Dialog](../conversion/evidence/contact390.png) directs to sample notes | Label sample route and verify a monitored channel before publication. |

## ADV-05 · Task cost inventory

Counts are purposeful actions, excluding field typing, automatic transitions and scrolling. The clean route and deliberate error probes are separate. No automation timing is used as a human completion estimate.

| Scenario | Necessary work and handoffs | Avoidable effort and retest |
|---|---|---|
| [Two-hour request](../ux/evidence/touch.txt) from gate | Enter, Menu, Next, Services tile, expand group, select row, Continue, Review request, Preview receipt. Nine activations reconstructed from the [menu](../ux/evidence/additional.txt) and form walks, one page handoff. Five required Plans controls including preselected service, two required contact fields, First meeting default. Fill example is a separate test shortcut. | Blank City probe adds one rejected Continue. Keep eligibility and validation. Optional direct Services shortcut replaces three menu actions with one, nine to seven. Verify one handoff and same chosen service. |
| Recheck price from Plans | View rates and Enter, leaving booking for Services, then return needed | With quote shown, two outbound actions and return effort become zero for price lookup. No gate bypass. |
| [Etiquette to Letters](../ux/evidence/home.txt) | Two next-section actions through empty Support | One while empty. Restore two if Support becomes functional. |
| [Inline preview](../ux/evidence/keys.txt) | One email, one required consent, one Join. No external handoff. Missing consent adds a failed try. | Keep consent. State preview first so the outcome can be predicted without a trial submission. |
| [Standalone two channels](evidence/edges.txt) | Two channel choices, two addresses, adult confirmation, one send. Two subsequent confirmations if both subscriptions are new. | Repeated click made one POST. Preserve this. A partial retry should target one failed channel instead of both. |

## ADV-06 · Objections by decision point

All questions are inferred. No frequency or rank was supplied. Use the [policy transcript](../conversion/evidence/actions.txt) and [decision matrix](Content.html).

| Stage and question | Existing response and gap | Proposed placement and authority |
|---|---|---|
| Fit · Am I eligible? | 18+ gate and 21+ dates. Established-client rule absent on direct texting entry. | Selected service before Contact. Owner confirms eligibility. |
| Cost · Can I budget? | Duration prices and separate travel and hotel clauses. No currency code or selected total. | Inline quote with applicable extra costs before details. Owner price schedule. |
| Timing · Is the slot mine? | Booking intro explains personal confirmation. Reply time unverified. | Repeat confirmation status on Review. Check response history. |
| Trust · Who sees my number? | Provider notice below signup. Sample statement conflicts with storage claim. | Immediately beside phone field. Confirm provider, sender identity and retention. |
| Commitment · Can I cancel or stop? | Partial timing windows, VIP limits, separate channel opt-outs | Add applicable policy link near the choice. Verify cancellation rules and test independent stop paths. |

## ADV-08 and ADV-09 · System and reference boundaries

The implementation is the available baseline. No separately approved component library or signed-off matching frames were supplied. Repository preview screenshots and sibling logos lack approval evidence. Visual parity, expected frame dimensions, tolerances and accepted deviations remain **blocked**. For an approved comparison, pair gate, entered hero, Plans, Contact, Review and signup with same-state frames at 390×844 and 1440×900. Compare copy, crest, type, crop, focus, offsets and transitions at 1×. Record exceptions by frame and owner. Current dimensions are documented in the [design inventory](../design/Audit.html).

| Source reference | Live variant and discrepancy | Migration check |
|---|---|---|
| src/site.css root and #services | #F2D18A gold on dark, #795823 on light. Intentional reversal. src/newsletter.html repeats dark gold locally. | Preserve light variant. Compare contrast and focus when updating either copy. |
| src/site.css and newsletter local style | Cormorant display and Inter body. Standalone --ink equals shared --text #FFF9EE. | Document alias for standalone export. Keep 400/500 weights and fallback wraps. |
| Gate, inline and standalone primary actions | 50, 46 and 50 px mobile heights. Visual variants are usable. Inline result contradicts standalone sample state. | Share preview, pending, failed and confirmed meanings. Retest hover, focus, disabled and reset independently. |
| src/booking-script.js go() and shared header | Fixed 64 px bar at 390 conflicts with start-aligned focus. VIS-05-01. | Apply header clearance at all step transitions and preserve focus. |
| src/site.js rates and booking options | Same data in two sources. TECH-06-01. | One generated definition. Keep existing route and hidden-field matrix. |

## ADV-01, ADV-03 and ADV-10 · Ready-to-run research

Recruit adults 21+ who have not seen the material, with interest in the relevant browsing or inquiry task. Explain adult content and allow withdrawal. Use sample data only. Assign one first-exposure stimulus per participant to avoid prior familiarity. Keep separate cohorts for gate and post-entry home and both supplied sizes. Record anonymous session ID, relevant experience, viewport, device and input. Do not record contact details.

**Five seconds.** Show only the assigned screenshot at native CSS dimensions for five seconds and hide it. Ask “What did you see? What do you think is offered? Who is it for? What could you do next? What stood out?” Record verbatim before probing. Code each item as explicit, partial, absent or contradicted. Gate targets are identity, adult restriction and enter or leave. Home targets are Edmonton, creator or companion role and a plausible next route. Do not score hidden content. Report counts over exposed participants per condition with short anonymous examples, including disagreement.

**Emotional response.** In a separate viewing, show the settled hero for ten seconds, then pause after Contact and after the inline result. Ask “How did that feel? What on the page gave you that impression? Did anything feel different as you continued?” Record before mentioning intended warmth, discretion and confidence, which are inferred aims. Group responses by theme and retain mixed reactions. Hypotheses include portrait warmth and reduced confidence after contradictory signup wording. Compare original and corrected result with independent viewers under matching conditions.

**Task script.** Start with a fresh preview for each task. Read only the prompt. Wait until the participant requests help or explicitly stops. Record any intervention before giving one neutral prompt, “What would you try next?” Mark subsequent completion assisted.

| Prompt | Success defined before session |
|---|---|
| “Find out what a two-hour visit costs. Use the example details to see what happens. Tell me what has been arranged.” | Finds $900, reaches sample receipt and correctly states no booking or message. |
| “You changed your preferred time. Show how you would check the rest of the details again.” | Revises the time, retains other inputs and reaches Review again. |
| “You want only email updates. Show what you would do with sample details and explain what happens next.” | Selects only email, understands consent and describes confirmation versus preview. |
| “You want to know what happens if plans change 36 hours before a date.” | Locates policy and identifies possible carry-forward without promising a refund. |

Record one row per task and participant using the [blank session sheet](Sessions.csv). Report independent, assisted, failed and stopped counts over attempts, plus errors, pauses, workarounds, dissent and short anonymous excerpts. Re-run the same tasks on the revision. **Zero sessions conducted**. No participant results or completion rates.

## ADV-11 · Behavior follow-up

Test whether mobile visitors return to rates more often than desktop visitors after selecting a priced service. No export, validated event definitions, sampling coverage or denominator is available. The [local walkthrough](../conversion/evidence/actions.txt) shows the route is possible. Visitors might be comparing alternatives rather than recovering lost information.

For four full weeks before and after a quote-summary change, count distinct priced attempts that use View rates before Review divided by distinct priced starts in the same 30-minute inactivity session. Split by device and entry path. Deduplicate repeat actions, reconcile sampling and exclude previews. Report counts, missing events, valid Review rate and received requests alongside the result. Check changes in traffic mix and price schedule before inferring cause.

## Coverage

| ID | 1 | 2 | 3 | Result |
|---|---|---|---|---|
| ADV-01 | Partial · targets prepared | Blocked · no participants | Blocked · no responses | Partial |
| ADV-02 | Checked · paired reductions | Checked · focal order | Checked · comparison and retest | Complete |
| ADV-03 | Checked · stimuli and prompts | Blocked · no responses | Checked · hypotheses | Partial |
| ADV-04 | Checked · promises | Checked · outcomes | Checked · alignment | Complete |
| ADV-05 | Checked · action counts | Checked · reasons | Checked · reductions | Complete |
| ADV-06 | Checked · inferred questions | Checked · existing answers | Checked · proposed sources | Complete |
| ADV-07 | Checked · initial and active | Checked · competition | Checked · verification | Complete |
| ADV-08 | Partial · library unavailable | Checked · implementation | Checked · migration checks | Partial |
| ADV-09 | Blocked · no approved frames | Blocked · parity | Blocked · tolerances | Blocked |
| ADV-10 | Checked · tasks | Blocked · no sessions | Blocked · no observations | Partial |
| ADV-11 | Partial · proposed segment | Blocked · no export | Checked · comparison plan | Partial |

