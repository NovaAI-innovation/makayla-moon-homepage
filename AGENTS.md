# Makayla Moon project operating guide

## Project completion standards

- Complete the approved objective and every requested deliverable. Define observable acceptance criteria before execution and verify each against the finished work.
- Keep changes proportionate to the request. Reuse existing capabilities, preserve unrelated behaviour and resolve routine implementation decisions independently.
- Base conclusions on current source, verified evidence and explicit owner decisions. Identify assumptions, sample data and limitations accurately.
- Deliver usable, integrated work through the normal project entry points. Preserve canonical sources, dependencies and compatibility with existing callers. Remove superseded implementations when authorised.
- Validate the affected functionality, responsive presentation and accessibility using applicable project checks. Inspect real output, including desktop and mobile renders for visual changes. Record failed or unperformed checks and their impact.
- Finish revisions and retesting within the approved scope. Report any outstanding blocker, unresolved owner decision or verification gap clearly. Distinguish local, tested, committed, published and live-verified states.
- Keep project context accurate and concise. Update the plan and relevant persistent records when verified changes affect them. Protect private drafts and credentials.

## Operational workflow

Apply these phases to each substantive task. Scale the effort to its complexity, combine lightweight phases when appropriate, and revisit earlier phases as evidence changes.

| Phase | Actions and required outcome |
| --- | --- |
| **1. Intake** | Establish the user objective, deliverables, scope, constraints, dependencies and acceptance criteria. Resolve ambiguity from existing context before asking for clarification. |
| **2. Review and analysis** | Retrieve relevant project context. Inspect current source, behaviour and prior decisions. Establish the baseline, identify root causes and gather evidence appropriate to the task. |
| **3. Planning** | Choose the simplest suitable approach. Identify affected components, sequence, verification steps and estimated test runtime. Establish rollback and obtain approval before destructive changes. |
| **4. Execution** | Implement or produce the approved deliverables in the canonical locations. Preserve unrelated work, handle errors and communicate material changes in direction. |
| **5. Assessment** | Compare actual results with the acceptance criteria and baseline. Run relevant tests and inspect rendered output where applicable. Inspect logs if a test exceeds its estimated runtime, and stop the test if logs are unavailable. Record discrepancies, regressions and evidence. |
| **6. Revision (if needed)** | Correct identified deficiencies within scope and repeat assessment of affected areas. Escalate only decisions requiring owner input or a scope change. |
| **7. Quality assurance and closeout** | Critically review the integrated result against each acceptance criterion, including functional correctness, visual relationships between adjacent elements, responsive behaviour and applicable accessibility. Verify deliverables are usable, clean up temporary or superseded artifacts, update relevant context, and report outcomes with unresolved items. |

An incomplete task remains open until acceptance criteria are satisfied or a specific blocker prevents further authorised progress. A deployment is complete when the published result has been verified, if publication was requested and authorised.

## Project conventions

- Use [PLAN.md](PLAN.md) as the project plan and [README.md](README.md) for build and verification commands.
- Keep the page templates in `src/` as the only versioned copies. Run `python -I tools/build.py` for local output in `dist/`. The Pages workflow publishes all three pages, including Creator Studio at `studio.html`.
- Treat built HTML, copied media, and screenshots as temporary generated artifacts. Keep superseded audit and design implementations outside the active repository. Search and index the canonical source paths, using generated output only for verification.
- Treat `src/content.json` and its referenced media as the published content source. Creator Studio keeps drafts in the browser. Keep backups private. Bring approved Studio edits back into the source files before rebuilding.
- Preserve owner-approved masthead variant A (no silk ribbon), crest dimensions, photo crop and relative visitor asset paths. Keep existing section anchors and booking service IDs stable. Verify changes on desktop and mobile, including reduced motion for navigation changes.
- Booking uses sample data; nothing is sent. Keep payment features out of scope unless the owner approves a new plan.
- The newsletter is removed entirely, including `newsletter.html` and legacy confirmation and opt-out links (owner decision D14, 2026-12-26). Do not add a subscription flow or restore the route without a new owner decision.
- The planned booking and Studio backend is a separate TypeScript Cloudflare Workers + Supabase repository (owner decisions D11/D12, 2026-12-26). Nothing is implemented or deployed; free plans are a strategy, not a capacity guarantee. Numeric performance targets are deferred until after delivery (D13).

| Area | Canonical paths |
| --- | --- |
| Editable introductions, links, page images and collections | `src/content.json`, `src/media/` |
| Service IDs, rates and terms | `src/scripts/shared/services.js` |
| Homepage and chapter navigation | `src/pages/index.html`, `src/partials/home/`, `src/scripts/home/`, `src/styles/base.css`, `src/styles/home.css` |
| Gallery and photo-derived colour | `src/scripts/home/gallery.js`, `src/scripts/shared/content.js`, `src/styles/editorial.css` |
| Masthead, hero and approved crest | `look/looks.js`, `look/looks.css`, `look/Makayla-Moon-Canonical.png`, `look/silk-left.png`, `look/silk-right.png` |
| Booking preview | `src/pages/booking.html`, `src/scripts/booking/request.js`, `src/styles/booking.css` |
| Creator Studio | `src/pages/studio.html`, `src/scripts/studio/editor.js`, `src/styles/studio.css` |
| Builds, publishing, photo derivatives and checks | `tools/build.py`, `.github/workflows/pages.yml`, `tools/thumbs.py`, `tests/` |

When a source photo changes, update `src/media/tiles/` and `src/media/thumbs/` with `tools/thumbs.py` before rebuilding.
