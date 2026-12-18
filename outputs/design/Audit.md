# Makayla Moon · Lyra
## Design audit · VIS-01 through VIS-08

**Fix the booking transition first.** On two phone sizes, Continue leaves the visitor looking at a filled name field with its label and the new step heading hidden. The sample request still reaches a receipt. Two other visual defects and one navigation issue follow. No confirmed core-task blocker.

**Run** · December 16, 2026 local time · MM-OH at `c691702358969786c6b57ed2fa600d51ef89d580` · root HTML files opened locally in Chromium 145.0.7632.6, CSS pixels, 1×, mouse and keyboard. Main pair 390×844 and 1440×900. Additional checks at 360×740 and 320×844. Anonymous preview, built-in sample details only. No live delivery, external links, production, Studio or physical devices tested.

The supplied brief was blank. I treated discovery and booking as the main visitor journey and Moon Letters as the secondary journey. README and the rendered Lyra design supply the reference. No signed-off brand guide, market benchmark or audience study was supplied. Visual observations are direct. Attention order, impact and priority are expert judgments.

## Revision queue

### 1 · VIS-05-01 · Contact opens under the header
**Medium · Defect · VIS-01, VIS-05, VIS-08**  
Observed on booking.html after Fill example → Continue. At [360](evidence/settled360.png) and [390](evidence/settled390.png), the 64 px header covers the legend at y=0 and Full name at y=35. The input starts at y=63. The step indicator is above the viewport. At [1440](evidence/settled1440.png) the legend begins at y=143. The mobile result repeated after two seconds. See src/booking-script.js lines 77–94, where go() scrolls the fieldset to the top.

Visitors may have to scroll back to identify the field. Scroll the step indicator below the sticky header, allowing the existing 15 px gap, and keep focus on the fieldset. **Retest** both phones and desktop with Continue and Back. After settling, the active step, legend and first label must be fully visible without scrolling. Keep the Review summary visible.

### 2 · VIS-03-01 · The selected duration loses its unit
**Medium · Defect · VIS-03, VIS-05**  
Observed in booking.html → Plans → Service. [320](evidence/long320.png) shows “The Ideal Rendezvous · 2” in the closed 236 px field. [390](evidence/long390.png) shows “2 hours” in 297 px. The cut occurs inside the native select even though the page fits.

Visitors cannot verify the duration at a glance. Show the duration on a separate line below the select when space is tight, or shorten the displayed choice while preserving its meaning. **Retest** at 320, 390 and 1440 with this choice and “Texting subscription · 30 days”. Require complete name and duration visible with the control closed, aligned with City, without horizontal scrolling.

### 3 · VIS-08-01 · Navigation promotes unavailable Support
**Medium · Usability issue · VIS-01, VIS-02, VIS-08**  
Observed in [Menu](evidence/menu1440.png) and [Next · Support](evidence/etiquette390.png). Both advertise a numbered destination whose only message is [“Support options are currently unavailable”](evidence/payments1440.png). Support also appears separately from the six image cards.

The invitation leads to a dead end and interrupts the route to Letters. When there are no options, suppress the section and its navigation entries together. **Retest** with zero options at both widths. Etiquette should lead to Letters, the menu should omit Support and the progress totals should agree. With an option enabled, restore the section and verify the option appears.

### 4 · VIS-07-01 · Letters crops the photographer’s mark
**Low · Defect · VIS-06, VIS-07, VIS-08**  
Observed on [#letters at 1440](evidence/letters1440.png). The 4032×2688 photo fills a 545×522 frame at 50% 25%. The left edge cuts through the black credit near the bottom. Compare the intact mark on a different [In Bloom portrait](evidence/bloom1440.png). The inline photo is omitted on mobile.

The fragment looks accidental. Preserve the credit and subject by fitting the full image or using an approved alternate with adequate margins. **Retest** at 1440 and the narrowest width showing the photo. Require the full mark, face and caption to remain visible. Leave the hero unchanged. Obtain owner approval for any substitute photograph.

## Hierarchy and composition

Intended order is inferred from each task. Each observed sequence is a judgment of the first three visual draws in the named captures, without eye tracking.

| View | Intended | 390 | 1440 |
|---|---|---|---|
| gate | Identity → restriction → decision | Name → crest → Enter | Name → crest → Enter |
| stable hero | Identity → role → explore | Portrait → name → role | Portrait → name → gold crest |
| services | Offer → choices → request | Title → rows → request | Portrait → title → rows |
| booking | Request → conditions → plan | Title → preview → Service | Title → preview → stepper |
| settled Contact | Step → heading → name | Name value → remaining fields → Review request | Stepper → heading → name |
| letters | Offer → email → join | Title → field → Join | Photo → title → field |
| newsletter | Offer → channel → preview | Crest → title → form heading | Title → crest → form heading |

The wide hero’s 245 px crest and horizontal gold ornament compete with the small Menu. On scroll the mast contracts from 279 to 101 px and the crest to 71 px. Mobile keeps a 64 px bar. The high-contrast Services action remains visible in both collapsed views. Expanding In person moves it down but exposes selectable rates. Preserve the portrait-led layout. Reassess Contact after VIS-05-01 and the Etiquette handoff after VIS-08-01. If direct booking is the owner's primary goal, test whether first-time visitors can find Services from the hero unaided before changing its navigation.

Services and Letters use 23 px mobile and 86 px desktop outer margins. At desktop, alternating 545 px images and 621 px text columns share a top line. Mobile removes supporting pictures and keeps the forms in reading order. Booking centers a 640 px column, with two 270 px fields and an 18 px gap collapsing to one column. The standalone newsletter uses a tighter 12 px mobile margin for its nested card. These differences serve the layout. No document overflow appeared in the sampled states.

## Component and type references

| Component | Observed comparison and disposition |
|---|---|
| Actions | Gate Enter 50 px high, mobile Join 46, standalone Preview 50. Gold fill switches to brown with ivory text on Join hover. The light Services panel reverses the palette. Keep these functional variants. |
| Links and focus | Underlined secondary links in Letters and booking, outlined Back to site on Tab in long, visible check plus new field in selected. Retain non-color cues. Resolve the Support exception in VIS-08-01. |
| Cards and feedback | Menu uses a border, raised image and arrow for the current card. Gallery uses a framed thumbnail, rule and accent. Booking uses a bold underlined step, then an explicit sample receipt. Keep the distinctions. |
| Spacing | Mobile Services and Letters start their kickers at y=100, 36 px below the bar. Booking Contact breaks the clearance pattern. See VIS-05-01. |

Sizes below are CSS font size / line height, narrow then wide. Weights are numeric.

| Role and sample | Family, weight | 390 | 1440 |
|---|---|---|---|
| Hero “Makayla Moon” | Cormorant Garamond 400 | 85.8 / 74.6 | 146.9 / 127.8 |
| Letters section title | Cormorant Garamond 400 | 35.1 / 35.1 | 51.8 / 51.8 |
| Letters introduction | Inter 400 | 15 / 24 | 15 / 24 |
| Email address | Inter 400 | 14 / 23.1 | 14 / 23.1 |
| Service value | Inter 400 | 16 / 22.4 | 16 / 22.4 |
| Newsletter kicker | Inter 500 | 12 / 16.8 | 13 / 18.1 |
| Letters photo caption | Inter 500 | hidden | 13 / 18.1 |

“A note from me when a new collection lands…” takes three lines in 343 px and two in 621 px, about 46 and 79 characters on the longest lines. At 320 it wraps to four lines without clipping. Removing embedded font faces in a temporary page makes the wordmark wider and heavier but keeps two legible lines at both main sizes. Preserve the display style and fix the specific select in VIS-03-01.

## Color and contrast

Observed CSS colors and sampled backgrounds. Ratios use relative luminance in sRGB. The comparison uses [WCAG 2.2 text contrast](https://www.w3.org/TR/WCAG22/#contrast-minimum) at 4.5 to 1 for normal text and [non-text contrast](https://www.w3.org/TR/WCAG22/#non-text-contrast) at 3 to 1 for meaningful control boundaries. These are sample checks, not a site-wide conformance assessment.

| Role and state | Foreground / background | Ratio |
|---|---|---|
| Join default | #09140F / #F2D18A | 12.75 |
| Join hover | #FFF9EE / #8B6229 | 5.17 |
| Services kicker | #795823 / #F1EBDF | 5.47 |
| Services body | #444C46 / #F1EBDF | 7.47 |
| Request a date | #FFF9EE / #795823 | 6.20 |
| Field border against fill | #929E92 / #12271F | 5.64 |
| Selected email field placeholder | #A5B7AD / #12271F | 7.47 |
| Checked email box and tick | #F2D18A / #10221E | 11.23 |
| Hero location, 390 / 1440 | #F1D6A8 over #1F2B1F / #16241F | 10.48 / 11.43 |
| Hero descriptor, 390 / 1440 | #FFF8ED over #13221D / #172019 | 15.62 / 15.83 |

All listed pairs clear their comparison thresholds. For hero text, backdrop captures hide the labels while retaining the photograph and gradients. Each reported background is the brightest pixel within the corresponding text rectangle. The scroll cue looks faint, so the nominal Scroll values in [calculation output](ratios.txt) are excluded from pass claims. No palette change proposed. Ignoring hue, a checkmark and revealed field indicate selection, weight and underline indicate the current step, and explicit text identifies preview and unavailable states.

## Brand and image inventory

The README explicitly identifies the Lyra crest, Cormorant Garamond and Inter, and a demonstration experience. The crescent portrait and red rose recur on the gate, mast, booking and newsletter. The navy gate shifts to forest green, ivory and gold, with photo-specific accents in the gallery. I interpret this as an intimate editorial direction. The serif and italic pairing and restrained controls support it. No confirmed breach of an approved brand specification. The credit fragment and empty Support destination are visible finish concerns. Owner validation is needed for creative changes.

| Evidence at 390 and 1440 | Purpose and observed crop | Disposition |
|---|---|---|
| gate, stable | Identity and forest hero. The 2313×2993 portrait moves from above the name to the right. Gold ornament overlaps the raised arm, clear of the eyes. | Keep |
| platforms | Cooler shop portrait. Mobile crops to face and hand, wide shows more surroundings. | Keep |
| gallery | Evergreen cover, 343×346 then 586×594. Face stays clear of lower title fade. Three small previews distinguish sets. | Keep |
| bloom, duty | First viewer frames. White blossoms and a shop interior vary lighting and scale. Both keep the face clear and controls outside the portrait. | Keep |
| services, etiquette | Seated interior and foliage portraits alternate sides on wide screens. Hidden on phones. | Keep |
| letters | White floral portrait on desktop, omitted on phones. | VIS-07-01 |
| menu, newsletter | Six navigation images use lower shading for labels. Signup uses the crest alone. | Keep |

No obvious stretching or source softness at 1× in these views. The clipped credit is a framing issue. No approved crop specification was supplied.

## Coverage

Each numbered column corresponds to that module's three checks. All eight are **complete for the stated sample**. The brand assessment uses the pack's candidate-mismatch approach. Live behavior, actual visitor attention, owner approval, high-density screens and unreviewed gallery frames remain outside this result.

| Module | 1 | 2 | 3 | Completion evidence |
|---|---|---|---|---|
| VIS-01 hierarchy | Checked | Checked | Checked | Order table, mast change, VIS-05-01 and VIS-08-01 |
| VIS-02 consistency | Checked | Checked | Checked | Component table, menu and Support |
| VIS-03 typography | Checked | Checked | Checked | Type table, fallback and long, VIS-03-01 |
| VIS-04 contrast | Checked | Checked | Checked | Role matrix, backdrop and selected, no replacement pairs needed |
| VIS-05 layout | Checked | Checked | Checked | Grid measurements, settled and long |
| VIS-06 brand | Checked | Checked | Checked | README mapping, VIS-07-01, owner decisions |
| VIS-07 imagery | Checked | Checked | Checked | Image inventory and credit retest |
| VIS-08 finish | Checked | Checked | Checked | Ranked queue and acceptance checks, review and receipt |

## Evidence index

Open a width to inspect its screenshot. The matching JSON files in evidence contain DOM measurements, including some offscreen and collapsed descendants. Use screenshots for visibility. Row order is element, text excerpt or placeholder, x, y, width, height, font family, size, weight, line height, foreground, background, border, opacity, intrinsic image width and height, object position. “Stable” is the settled hero. “Settled” repeats Contact after scrolling. “Long” uses the selected two-hour service and Tab. The displayed Alex Example details are built-in fixtures.

### Captures

- **backdrop**  [390](evidence/backdrop390.png) · [1440](evidence/backdrop1440.png)
- **bloom**  [390](evidence/bloom390.png) · [1440](evidence/bloom1440.png)
- **booking**  [390](evidence/booking390.png) · [1440](evidence/booking1440.png)
- **contact**  [390](evidence/contact390.png) · [1440](evidence/contact1440.png)
- **duty**  [390](evidence/duty390.png) · [1440](evidence/duty1440.png)
- **etiquette**  [390](evidence/etiquette390.png) · [1440](evidence/etiquette1440.png)
- **fallback**  [390](evidence/fallback390.png) · [1440](evidence/fallback1440.png)
- **gallery**  [390](evidence/gallery390.png) · [1440](evidence/gallery1440.png)
- **gate**  [390](evidence/gate390.png) · [1440](evidence/gate1440.png)
- **home**  [390](evidence/home390.png) · [1440](evidence/home1440.png)
- **hover**  [320](evidence/hover320.png) · [390](evidence/hover390.png) · [1440](evidence/hover1440.png)
- **letters**  [390](evidence/letters390.png) · [1440](evidence/letters1440.png)
- **long**  [320](evidence/long320.png) · [390](evidence/long390.png) · [1440](evidence/long1440.png)
- **menu**  [390](evidence/menu390.png) · [1440](evidence/menu1440.png)
- **newsletter**  [390](evidence/newsletter390.png) · [1440](evidence/newsletter1440.png)
- **payments**  [390](evidence/payments390.png) · [1440](evidence/payments1440.png)
- **platforms**  [390](evidence/platforms390.png) · [1440](evidence/platforms1440.png)
- **rates**  [390](evidence/rates390.png) · [1440](evidence/rates1440.png)
- **receipt**  [390](evidence/receipt390.png) · [1440](evidence/receipt1440.png)
- **review**  [390](evidence/review390.png) · [1440](evidence/review1440.png)
- **selected**  [390](evidence/selected390.png) · [1440](evidence/selected1440.png)
- **services**  [390](evidence/services390.png) · [1440](evidence/services1440.png)
- **settled**  [360](evidence/settled360.png) · [390](evidence/settled390.png) · [1440](evidence/settled1440.png)
- **stable**  [390](evidence/stable390.png) · [1440](evidence/stable1440.png)
