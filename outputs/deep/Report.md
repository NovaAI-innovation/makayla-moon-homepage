# Makayla Moon

**Keep the art direction. Hold the public launch.** The portrait establishes an identity, but the page spends its first three screens directing attention everywhere except the request process. Once a visitor chooses a price, the form drops it. Checking it again can erase the draft. The newsletter goes further and declares success even when nothing was sent.

I treated browsing the work, checking rates and joining Moon Letters as the three main visitor goals. The owner has not ranked them. The functional findings stand under any ranking. The proposed order of links assumes that inquiries matter at least as much as outbound follows.

## 01   What to fix first

|Order|Decision|What proves the fix|
|---|---|---|
|1 · Entry|Make Exit work immediately. Queue a single Enter click or show a clear loading state.|On a paced cold load, one action is enough. Exit works before the gallery arrives.|
|2 · Trust|Call every demo a preview before asking for details. Retire the false membership and pending-review headlines.|A person reading only the buttons and result headings knows nothing was sent or reserved.|
|3 · Price|Carry the selected price and applicable exceptions through Plans and Review. Keep rates within the form.|All 16 priced choices match their rate row. Three inquiries say a quote is needed. Checking terms preserves typing.|
|4 · Input|Fix the hidden Contact heading, impossible times and unusable contact details.|In three engines, the heading and first label are visible and bad data stays on the relevant step.|
|5 · Publishing|Separate the creator workspace and make the export contract explicit.|A clean visitor package contains the intended routes, reflects edited copy and has no dependency on Studio.|
|6 · Navigation|Make the two most important internal destinations visible on phones. Remove empty Support.|A visitor can select Gallery or Services & rates without rotating cards. Compare actual first choices before changing the photography.|

**Scope distinction.** The repository describes a demonstration. The lack of a live booking service is intentional. An ignored click, lost input or misleading status still matters in a demonstration. Launch here means inviting the public to submit real requests or subscribe. I would continue using this build for a private design review with sample data.

## 02   The first click can disappear

**Observed · high · TECH-01, TECH-04, UX-05**  
I served the unchanged homepage twice over a loopback connection paced at 1,000,000 compressed bytes per second. Each run used a separate URL in Chromium at 390 × 844. The buttons were visible while their click handlers were still absent. Neither first click took effect, even after loading completed.

|Action|Visible|First click|After load|Second click|
|---|---|---|---|---|
|Enter|3.39 s|3.45 s|At 6.48 s the site remained hidden.|Opened Home.|
|Exit|3.37 s|3.38 s|At 6.45 s the gate remained visible.|Replaced the gate with a return button.|

These are two controlled reproductions, one per action. The timestamps show when I checked the state. They do not establish the exact instant the buttons became usable or a typical visitor delay.

**Cause and acceptance.** In `src/index.html` the gate precedes the embedded collection data and the script that binds both buttons. Put a tiny gate handler beside the controls. Allow immediate dismissal and remember one affirmative choice while the rest loads. Exit should cancel any pending entry. Repeat with keyboard and pointer during loading, after loading and after a failed load. The current Exit hides the gate in the same tab. Describe that behavior accurately.

**The gate also moves · TECH-02.** Five fresh narrow loads all moved the welcome block from y=166 to 210. In three runs the pre-input shift sum was 0.111, in two it was 0.065. Five wide runs measured 0.046 each. The look script replaces the initial crescent with the crest at runtime. Render the final crest geometry from the start and reserve the text area. Recheck five cold loads at each width, isolating font and crest changes separately. The moving element is confirmed. The contribution of each cause remains open. These lab sums are not field Core Web Vitals.

![Age check after loading. The controls looked ready before the handlers existed.](evidence/390-gate.jpg)

![After the first Enter click and loading, the gate still occupied the screen.](evidence/ignoredenter.jpg)

![The first Exit click also left the gate on screen.](evidence/ignoredexit.jpg)

## 03   The design gives the best space to the least useful choices

**Expert judgment · VIS-01, VIS-05, VIS-06, MKT-03, MKT-06**  
The strongest visual decision is the relationship between the fern greens, the portrait and the thin cream type. The weakest is the allocation of attention. On desktop, the bright ribbon runs almost the full screen and meets the raised arm. The crescent, face and name each compete to be the first thing seen. The tiny Menu looks like a fastening on the ribbon. The only visible shortcuts take people off-site.

![1440 × 900 · The portrait and title have a clear relationship. The gold band receives more visual weight than the navigation.](evidence/1440-hero.jpg)

Preserve the existing scene, crop and mark. First test two understated text links under the descriptor, **View collections** and **Services & rates**. Keep the social links available. Only after testing the links, try reducing the ribbon height by about a quarter while leaving the crest alone. This isolates whether the problem is missing information or visual competition.

**Mobile is the sharper problem · UX-03, UX-07, ADV-05.** At 390 px, the homepage gives the visitor a name, city and three roles. There is no obvious route for the digital art claim. Scrolling leads to 11 outbound destinations in five groups before the first collection. Services starts 2,598 px down at 390 × 844 and 2,744 px down at 1440 × 900. Both are just over three viewport heights. This layout favors following. If that is the primary business goal, keep Platforms early and test a prominent Follow route instead.

![The lower third has room for two descriptive links.](evidence/390-hero.jpg)

![Opened from Home. Gallery is selected at 03 / 06 and Services is the narrow slice on the right.](evidence/390-menu.jpg)

![The first scroll offers eleven external destinations before the portfolio or rates.](evidence/390-platforms.jpg)

**Observed · UX-03, VIS-08-01.** At 390 px only Gallery fits fully, spanning x=74–316. Services spans x=336–549. The bottom row gives space to Newsletter, unavailable Support and Shop. Letters is already one of the cards. The menu has six numbered destinations while the page has seven. The crest appears twice in the open dialog. This makes the menu an attractive gallery preview and a weak index.

The keyboard route works. Tab brought each of the six cards into view. Right Arrow then Enter reached Services from the initial menu in all three engines. Keep this behavior. Expose a plain list of destinations on small screens, use one name for Moon Letters and omit unavailable Support from the menu, Next links and count. Test at 320, 390 and 1440 px with keyboard and touch. Every destination should be identifiable before activation.

**Landscape · UX-06.** At 568 × 320 the location is cut by the bottom edge and the name is below it. At equal height, changing width from 760 to 761 moves the identity block from y=308 to y=98 and reduces the hero from 580 to 426 px. The desktop mast also moves the identity down 55 px between 979 and 980. Use the compact side-by-side treatment on short landscape screens where the text fits. Verify the full name, Menu and one route remain visible on both sides of each breakpoint.

![568 × 320 · The name falls below the initial view.](evidence/568-hero.jpg)

![761 × 390 · Side-by-side composition restores the identity. The Scroll cue still grazes the bottom.](evidence/761-hero.jpg)

## 04   The gallery has the voice the homepage needs

**Observed and editorial judgment · CNT-02, CNT-03, VIS-07, UX-08**  
“I followed a narrow trail into the ferns. For a little while, the whole afternoon was green.” This is the most distinctive writing in the sample. It describes a specific moment. “Content creator, digital artist & companion” classifies the work but gives no equivalent taste of it. Keep the concise descriptor and use the first line from the featured collection as an invitation near the cover. If digital art is a separate body of work, give it a named destination once approved material is available.

![Evergreen is both the cover and the first row. The row adds little information.](evidence/390-gallery.jpg)

![The first-person note works. The next collection control precedes the photo controls.](evidence/390-lightbox.jpg)

All ten photographs loaded across three collections at both reference widths. The problem is orientation. “Next collection” is above the thumbnails while “Next” below advances one photograph. Name the arrows “Next photo” and “Previous photo”, put the photo counter with the thumbnails and make the collection action specific, such as “Next collection · In Bloom”. Show “4 photographs” on the Evergreen cover. Keep the complete index if the featured row is marked as current.

**Retest.** Move one photo and then one collection using keyboard alone. The heading, selected thumbnail, position and caption should agree after each step. Preserve the photographer credit at wide crops, particularly Letters, where the baseline found a cut-off mark. Verify against an approved crop before changing imagery.

## 05   The price disappears precisely when it matters

**Observed · high · UX-04-01, UX-02, TECH-04, MKT-07**  
The price table is one of the clearest screens. Time, service and amount line up neatly. Choosing a row navigates immediately. The next page retains the service but strips away the amount, and “View rates” invites the visitor to leave the form to retrieve it.

![The $900 two-hour option. Coffee prepayment appears only below all nine choices.](evidence/390-rates.jpg)

![Contact after Continue. The first visible field has lost its heading and Full name label behind the mast.](evidence/past-contact.jpg)

![Review accepts a past time, a blank name and “abc” for texts. There is no $900 amount.](evidence/past-review.jpg)

1. Open Menu, press Right then Enter, expand In person and choose The Ideal Rendezvous, two hours, $900.
2. Use Fill example and add a note. Choose View rates. The gate returns. Enter again. Services opens with the relevant rate group collapsed.
3. Use browser Back. The service URL returns but the synthetic note is empty in Chromium, Firefox and WebKit. A separate Chromium loopback run without route interception also reloaded the document and lost the note. Browser cache restoration may differ. The form’s own Edit and Back actions are a distinct path.

**Repair the decision, not just the link.** Show the amount and relevant terms beside the selected option, inside a small disclosure on Plans, and again on Review. Include the amount in the rate button’s accessible name. Preserve typing while inspecting the disclosure without persisting personal data. At 320–370 px a long native selection also clips in the baseline. Use a separately wrapping summary and retest at 320, 390 and desktop.

**Positive control · TECH-06-01.** Direct query values 0–18 all selected the expected service in Chromium. All 19 form selections reached a sample receipt and reset. None of the 16 priced reviews showed the amount. The other three are inquiries. The two copies of the rate table currently agree. Generate both from one source and keep existing links stable. A blank `?service=` currently selects Coffee because an empty string converts to zero. Treat an empty or unknown value as unselected.

### Form decisions that need separate fixes

|Finding and evidence|Change and acceptance check|
|---|---|
|**High · UX-09.** With Edmonton time fixed at 13:00 on 17 December, 09:00 that day reached Review in all three engines. Only the calendar date has a minimum.|Validate the full local date and time again on Continue. Reject past times, accept a future time and recheck around midnight with the browser in another zone.|
|**High · UX-09-01/02.** Two spaces pass Full name and disappear when the summary trims them. A returning client can select text and enter “abc”.|Trim required text before validating. Check a usable phone number when required. Show the error at its field, preserve valid values and focus the first problem.|
|**High · VIS-05-01.** At 390 × 844 the 64 px header covers the Contact legend at y≈0–35. The first input begins at y=62.6–63.2.|Give the focused step a scroll offset equal to the mast plus spacing. Check Continue, Edit and Back with normal and reduced motion. Keep the first label and focus visible.|
|**Medium · MKT-04.** The $350 texting option is described as for established clients. A first meeting reached Review in all three engines.|Clarify whether this should be an inquiry or an eligible selection. Explain the restriction before Contact and test first-time and returning paths separately.|
|**Medium · CNT-06.** VIP inquiry can be reviewed with no plan or notes. Travel and Custom require definite timing and a location even for a question. Contact directs questions to that form.|Use a short inquiry branch with a question and flexible timing. Keep appointment requirements for definite dates. Test an undecided visitor without invented details.|
|**Medium · TECH-08.** Start over cleared visible fields but the hidden summary still held the sample note, email and name. Changing the inline email also left the prior address in hidden result text.|Clear rendered summaries and echoed addresses on reset. Verify fields and hidden text are empty. This is residual text in the open document. No remote disclosure or durable storage was observed.|

Source locations include `src/booking-script.js` in formMarkup, sync, review and go, the rate rows and initLetters in `src/site.js`, and the header in `src/booking.html`. The visible form also lacks specific autocomplete purposes for name, email and telephone. Test the intended autofill behavior on personal and shared devices before enabling it for sensitive fields.

## 06   The unanswered questions are about terms

**Content judgment · CNT-01, CNT-04–07, MKT-04-02, ADV-06**  
The guest needs an answer at the moment each choice becomes relevant. Today those answers are scattered across Services, Etiquette and the booking introduction. Do not turn ambiguous policies into automatic calculations.

|Visitor question|What the copy actually supports|Editorial decision before publishing|
|---|---|---|
|Is coffee prepaid or subject to the local deposit?|The $250 row is followed much later by a prepayment note. Another panel says local dates require 20%.|State the exception beside the row and specify whether prepayment replaces the deposit.|
|What is due for two hours in Edmonton?|The row says $900. A 20% deposit would be $180 if that rule applies. Hotel incall can require another deposit.|Confirm currency, when each amount is due and whether the hotel amount is credited or refundable. Display the base price separately.|
|Can I change plans two and a half days before?|The policy describes 24–48 hours and at least three days. For other windows it asks visitors to inquire.|Cover under 24 hours, the gap from 48 to 72 hours and exact boundaries. Provide a usable inquiry route if decisions are discretionary.|
|What will travel cost?|A one-to-two-hour drive is $100, otherwise $200 is listed, up to four hours. Short trips and the basis for distance are unclear.|Specify the under-one-hour case, one-way versus return calculation, and the difference between a domestic visit and a flight.|
|How does a quarterly arrangement work?|Time must be used within 30 days. Monthly and quarterly plans are offered.|Define whether a new allowance starts monthly and when unused time expires.|
|Can I enter at 18 and request a date?|Entry is 18+. Dates are 21+. These serve different purposes.|Keep both labels in context. Explain eligibility separately for remote offerings if different.|
|Who will see my details and when will I hear back?|Privacy and Terms identify themselves as drafts. The introduction says a reply usually comes within 24 hours. Contact offers a preview form.|Confirm actual recipients, retention, deletion, a monitored contact route and a supportable reply expectation before collecting anything.|

### Copy ready for the preview

|Location|Proposed text|
|---|---|
|Request action|Preview a date request|
|Before the first field|Use sample details only. This preview won’t send a request or reserve a time.|
|Selected rate|The Ideal Rendezvous · 2 hours · $900. View deposits and exceptions.|
|Receipt heading|Sample receipt · No request was sent|
|Inline signup|Preview Moon Letters signup|
|Inline result|Preview complete. No email was sent. A live signup would ask you to confirm within 24 hours.|
|Contact panel|Preview the request form. Messages are disabled in this demo.|

## 07   Two signup experiences give different answers

**Observed · high · UX-05-01, MKT-02-01, TECH-04-01**  
The homepage asks for an address and consent before its preview explanation. The result says “You’re on the list”, then says a confirmation would be needed and nothing was sent. The headline contradicts both statements. Hosting alone cannot activate this form. Its handler updates the page locally and the homepage connection policy blocks fetches.

![The warning follows Join the list and the link back to collections.](evidence/390-letters.jpg)

![The headline states membership before the disclaimer.](evidence/390-result.jpg)

![A long address forces horizontal overflow in the result.](evidence/long-mail.jpg)

**Choose one path.** In a private demo, label the action and result as previews. For a public release, route people to one verified signup flow and announce membership only after the corresponding confirmation succeeds. Keep email and text choices independent. Add one approved sample letter near the invitation to demonstrate the voice and actual content.

|Condition|Observed result|Retest target|
|---|---|---|
|Standalone file versus static host|File mode has a sample form. An HTTP config 404 produced unavailable status in all six baseline runs. README implies local HTTP falls back to preview.|Test the exact hosting path. The client expects `/api/newsletter/config` at the origin root. State whether the host provides a demo, a live form or neither.|
|Text input|A plus and seven periods passed the browser check and reached the intercepted request. This says nothing about server acceptance.|Require actual digits after normalizing formatting. Confirm a useful error, retained choices and no request for punctuation alone.|
|Pending request|I held a synthetic SMS request open, unchecked SMS and entered an email. Editing erased the pending notice. The response then cleared the new email even though the payload contained only SMS.|Freeze the submitted choices or preserve later edits separately. Name the channel in the result. Simulate delays, an interrupted connection and safe retry.|
|Mixed response · conditional|In the baseline, HTTP 200 with a failed SMS entry looked like full success and reset both fields. HTTP 502 with that entry retained email and named the issue.|Confirm the API contract. If partial success is possible on 200, show separate results and retry only the failed channel. Check expired links and independent opt-out with a controlled provider.|
|Long email · UX-09|A 124-character address expanded the 390 px document to 1,064 px. At 320, 768 and 1,024 px the widths became 1,060, 1,087 and 1,102. At 1,440 it fit.|Wrap or omit the echoed address. Check full-length input, reset and zoom. No horizontal page scroll should appear.|

The pending and punctuation tests used a mock endpoint. No messages were sent. The client code in `src/newsletter.html` also has no explicit request deadline. Test long waits with a recovery message that avoids claiming failure when delivery is uncertain.

## 08   Studio and the visitor package disagree

**Observed · high for publishing · TECH-04, TECH-06, TECH-08**  
A fresh browser could open Studio from the visitor footer and see the editor and clearly labelled sample metrics. The Studio backup panel instructs the owner to keep Studio and backups private. The exported homepage links to Studio too.

The clean session showed sample data. The build filters collections and referenced photographs, and drafts are local to a browser profile. I found no evidence that a visitor could read the owner’s separate draft or change the published site. The issue is that the visitor package includes a creator tool and makes sample business numbers visible. Separate the public files from the private workspace and remove the visitor link. Verify the resulting public file list as well as the footer.

### What happens when the owner exports

1. In a disposable Studio context I changed Booking introduction to “AUDIT EXAMPLE INTRO” and downloaded the website.
2. Studio produced one file named `Makayla-Moon-Editorial.html`. The marker appeared once in its embedded data. The file still pointed to `booking.html`, `newsletter.html` and `studio.html`. Those pages must be supplied separately for the corresponding links to work.
3. With the existing companion pages available, I reopened the export and chose the two-hour rate. The form displayed the old 24-hour reply introduction. The booking file gets its copy at build time. Its link back expects `index.html`, so a differently named export can also lead back to a prior homepage.

**Fix and acceptance.** Either call this “Export homepage” and explain its dependencies, or export the complete visitor set from one draft. Remove the booking editor field if it cannot affect the linked page. In an empty directory, verify all internal routes and the return trip using a unique edit in each supported field. The edited text must appear on the page where visitors actually read it. Update the README page list, sixth section, output filename and HTTP preview description. See `src/studio.js` lines 3, 196, 306–311 and 460, and `tools/build.py` lines 30–36 and 75–96.

![Visitor footer → Studio. Metrics explicitly say they are samples.](evidence/studio.jpg)

![Section six is unavailable Support. The README still describes Booking.](evidence/390-payments.jpg)

![Mocked signup waiting for an SMS response. The edited form shows only email and has lost its status message.](evidence/pending.jpg)

## 09   Reduce transfer without changing the design

**Measured experiment · TECH-07-01.** I removed two large embedded PNG data strings from an in-memory copy of the booking document. Its initial full-page Chromium screenshots matched the original byte for byte at both 390 × 844 and 1440 × 900. The two images are the crescent and fern backgrounds included in shared CSS. This experiment did not remove anything from the repository.

|Booking document|Original|Diagnostic copy|Reduction|
|---|---:|---:|---:|
|Raw bytes|4,486,326|835,290|81.4%|
|Gzip level 6 bytes|3,239,847|606,504|81.3%|

Split the booking CSS during the build so unused backgrounds never enter the page. Recheck every step, error, receipt and responsive state before shipping. The experiment establishes a size saving for this build, not an 81% improvement in perceived speed.

The original homepage was 6,144,895 bytes under the same compression. Together, home and booking transfer about 9.38 MB before protocol overhead. Removing those two booking assets alone brings this pair to about 6.75 MB. A hosted build could load collection photos on demand while preserving a self-contained offline option. Do not defer the entrance or Exit controls behind those photos.

**Search and measurement · TECH-05, TECH-09.** All three visitor pages use noindex,nofollow. That is coherent for a preview. If public discovery is intended, decide which routes should be indexed, add suitable descriptions and canonical URLs and verify the deployed responses. No live search or audience outcome is established. Keep demonstration actions out of conversion counts.

## 10   How to judge the next revision

**Acceptance checks before further visual work**

- Click Enter and Exit during a slow first load. Test with pointer and keyboard. Verify both the early and settled states.
- Choose each priced service and each inquiry. Compare the selected row, accessible name, Plans and Review. Inspect terms without losing any input.
- At 320, 390 and 1440 px test valid, invalid, corrected and reset states. Check the hidden summaries after reset. Repeat the primary flow across all three engines.
- Open a fresh visitor package in an empty directory. Follow every internal return path. Confirm the edited introduction is current and that Studio is absent.
- Run the preview and the intended hosted signup separately. Test a delayed request, one failed channel, repeat submission, confirmation, expiry and opt-out. Use authorized test recipients only for actual delivery.

**Three questions for a later usability session · ADV-01, ADV-03, ADV-10, ADV-11.** With unfamiliar, eligible adults and synthetic details, ask “Where would you go to see the work?”, “What would a two-hour visit cost, and what is due now?” and “What has actually been sent or reserved?” Record the first action, unassisted completion and the person’s exact explanation. Compare the current hero with the two-link variant while holding the photograph and copy constant. Separate people looking to follow from people looking to inquire. A drop in outbound clicks alone would not establish an improvement.

If authorized analytics become available, measure the share of priced Plans sessions that revisit rates before Review, then the share reaching Review with and without that detour. Separate service changes from price checks. For Letters, count confirmed subscriptions by channel separately from requests. Exclude previews and contact contents. No abandonment, revenue or sentiment figures can be inferred from these tests.

### Evidence and limits

**17 December 2026 · MM-OH · c691702**  
The four root documents matched their dist copies by SHA-256. This report extends the same-revision kit review. It includes fresh testing of the visitor routes, the Studio footer and export boundary. It does not certify the whole editor or reclassify incomplete research.

|Record in the evidence package|What it establishes|
|---|---|
|deep/views.log|Hashes, 19 viewport sizes, menu geometry, 20 photo loads, rate names, sample results and export links.|
|deep/flows.log|Desktop Chromium 145, Firefox 146 and WebKit 26 at phone width. Synthetic booking flows with a fixed Edmonton clock, return path, all 19 Chromium form choices and stress input.|
|deep/delivery.log|Local paced gzip, loopback navigation, screenshot hashes, edited export, 19 direct query selections, long address widths and mock SMS request. Timings in milliseconds.|
|deep/repeat.log|Five fresh Chromium gate loads per reference size, keyboard Tab positions and hidden text after reset.|
|kit-review/Report.html and coverage.html|Earlier six-pack baseline with 52 modules. 35 complete for local scope, 16 partial, one blocked. Includes numbered checks, comparison references and prior fixtures.|

The screenshots embedded here are selected examples. The archive includes the full capture set and the scripts behind the four new logs. To reproduce, use the same checkout with Python and the Playwright browsers installed. Run each matching Python file from the project root. Use a separate copy for a repeat run to retain the original evidence.

**Still open.** Real mobile hardware, assistive technology, live hosting and provider behavior, field performance, actual traffic, participants and approved comparison frames were unavailable or outside this local pass. Desktop engines at phone dimensions approximate layout. They cannot certify a physical phone. The visual and business recommendations are editorial judgments, with tests proposed above.
