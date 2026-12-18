# Makayla Moon · Website audit

**December 16–17, 2026 · Local visitor preview · 52 modules · 24 distinct findings**

**Fix the mobile Contact transition, preserve the selected price and correct signup status first.** All 19 sample routes reached a receipt. At phone width, all three engines placed the first field under the header. A priced request loses its quote and checking rates triggers another age gate. The inline email preview announces membership without sending anything.

The clearest technical saving is **81.4% of booking HTML**. Removing two unused image payloads from a browser-only test response reduced it from 4,486,326 to 835,290 bytes. [Eight full-page screenshot hashes matched](evidence/compare.txt) across four states and two widths. This is a tested candidate. The website remains unchanged.

## Coverage

| Report | Complete for scope | Partial | Blocked | Material gap |
|---|---:|---:|---:|---|
| [01 · Design](../design/Audit.html) | 8 | 0 | 0 | Local sample and inferred brand intent |
| [02 · UX](../ux/Audit.html) | 6 | 3 | 0 | Real devices, assistive technology and provider outcomes |
| [03 · Conversion](../conversion/Audit.html) | 5 | 2 | 1 | Funnel data unavailable. Benchmarking left pending by request |
| [04 · Content](Content.html) | 7 | 0 | 0 | Owner verification of business terms still needed |
| [05 · Technical](Technical.html) | 5 | 4 | 0 | Field performance, hosting, backend and analytics verification |
| [06 · Additional methods](Methods.html) | 5 | 5 | 1 | Participants, analytics, component library and approved frames |
| **Total** | **36** | **14** | **2** | **Overall partial** |

Each report records its three checks per module. [Kit reconciliation](evidence/stats.txt) confirms identical module contents in all six packs and the master kit. [Evidence index](Evidence.html) includes the new logs, traces and repeat scripts. [Revision queue CSV](Queue.csv) carries the same IDs and checks below.

## Evidence that changes the priority

<div class="comparison"><figure><a href="evidence/chromium390contact.png"><img src="evidence/chromium390contact.png" alt="Mobile Contact with the first label covered"></a><figcaption>390 × 844 · Label covered</figcaption></figure><figure><a href="evidence/chromium1440contact.png"><img src="evidence/chromium1440contact.png" alt="Wide Contact with heading and full name label visible"></a><figcaption>1440 × 900 · Heading and label visible</figcaption></figure></div>

[Firefox](evidence/firefox390contact.png) and [WebKit](evidence/webkit390contact.png) confirm the same narrow overlap. The top of the input sits at 62.6–63.2 px under a 64 px bar. The heading and label are above it. The form remains usable after scrolling.

## Prioritized revision queue

Order reflects reach, decision risk and dependencies. Impact is inferred. The rows reference the canonical finding in the linked report. Conditional items require the stated environment or policy before implementation. No confirmed critical blocker for the preview.

| Rank | ID | Priority and action | Observable acceptance check |
|---|---|---|---|
| 1 | VIS-05-01 | Medium · clear the sticky header on step changes | Continue, Back and Edit show heading and first label at both widths in all three engines. |
| 2 | UX-04-01 | Medium · repeat duration, price and confirmed currency | Rate row, accessible name, Plans and Review agree after a service change. Inquiries show quote status. |
| 3 | UX-05-01 | Medium · correct preview and confirmation copy | Both previews say nothing was sent. Only confirmed membership uses success wording. |
| 4 | MKT-04-01 | Medium · separate sample and live privacy notices | Both local notices agree. Verify sender, providers, retention and deletion before collecting data. |
| 5 | MKT-02-01 | High if hosted signup is required · verify service configuration | Open config enables signup. Missing and closed configurations explain next steps. Verify delivery and opt-out in staging. |
| 6 | TECH-04-02 | Conditional medium · account for partial sends | Confirm API contract. SMS failure is named and retry avoids resending successful email. |
| 7 | UX-09-01 | Medium · trim required text | Spaces in City or Full name stop progression and focus the field. |
| 8 | UX-09-02 | Medium · validate phone preference | Reject abc, accept supported test numbers, drop stale phone when switching to email. |
| 9 | CNT-06-01 | Medium · display texting eligibility | Direct service 15 shows the restriction before Contact and on Review. |
| 10 | MKT-04-02 | Medium · explain payment exceptions | Owner-approved examples resolve local, coffee, flight and international costs and cancellation routes. |
| 11 | CNT-01-01 | Medium · reconcile quarterly VIP and 30-day use | Reader can derive the owner's example expiry dates. |
| 12 | CNT-02-01 | Medium · define driving fee boundaries | Owner and reader agree at 45, 90, 120 and 180 minutes. |
| 13 | TECH-07-01 | Medium · slim the booking build | Below 900,000 bytes for the same content. Eight matching renders and all routes pass. |
| 14 | TECH-06-01 | Medium · share service definitions with stable IDs | Existing IDs 0–18 retain labels, requirements and Review mappings. Coordinate with rank 2. |
| 15 | TECH-04-01 | Medium · point receipt return to the home file | Both file and HTTP return to the gate. |
| 16 | UX-09-03 | Medium · replace technical network errors | Offline recovery preserves selections, offers retry and avoids false success. |
| 17 | VIS-03-01 | Medium · wrap long selections | Duration and price visible at 320–390 px with no horizontal scroll. Combine with rank 2. |
| 18 | VIS-08-01 | Medium · skip unavailable Support | One action from Etiquette to Letters while empty. Restore when enabled. |
| 19 | TECH-01-02 | Medium · stabilize newsletter loading | Five cold runs per state stay within the proposed 0.10 shift budget. |
| 20 | TECH-01-01 | Medium · stabilize the gate | Lower median shift and no run above 0.10 in five cold trials per width. |
| 21 | TECH-07-02 | Medium · defer gallery originals on hosted pages | Fewer entry bytes and unchanged approved crops. Verify return caching. |
| 22 | UX-08-01 | Low · declare personal input purposes | Name, email and phone work with a synthetic autofill profile where intended. |
| 23 | VIS-07-01 | Low · protect the Letters photo credit | Full credit, face and caption visible wherever the image appears. |
| 24 | MKT-03-01 | Optional · test a direct rates shortcut | Compare discovery and valid requests while preserving platform access and eligibility. |

## Run and interpretation

MM-OH commit c691702358969786c6b57ed2fa600d51ef89d580. Anonymous adult visitor role, synthetic data, Windows, 1×. The December 16 reports cover file preview, standard and reduced motion, keyboard and emulated touch. December 17 adds local HTTP, intercepted responses, source review and Playwright browser engines at 390×844 and 1440×900. Primary task assumed to be reviewing a request, secondary signup, with platform discovery retained. The kit supplied no completed site brief.

**Observed** means rendered, measured, captured in source or returned by the named fixture. **Inferred** covers severity, priorities, comprehension and likely visitor effects. No measured conversion loss, live performance rating, participant response, legal certification or production readiness claim.

**Resolution of differences.** Local file signup is a preview. Static HTTP without an API shows unavailable despite the README local-preview wording. The API fixture demonstrates conditional behavior only. The earlier UX report requested mixed-channel and delayed checks. Those are now covered for a finite delay and simulated responses. Actual delivery and indefinite stalls remain unverified. The design review uses Lyra as the project reference. tools/build.py explicitly names Moonrise as the title mark. Neither proves approved frame parity.

The public deployment, external accounts, Studio runtime and real messages were outside this local audit. No production traffic, account changes or real submissions were needed. Retest the ranked items on a revised build using the same conditions and the original ID. Preserve unresolved owner decisions and do not replace missing measurements with sample dashboard data.
