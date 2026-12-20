# PROTO ROBOT homepage decision plan

20 December 2026 · Czech and English · baseline `813ec5f`

## What we know

On the current homepage, an interested participant goes through a second landing page to reach the form. The calendar already has a shorter route. The event listing confirms a date for the Prague workshop and promises registration later on Luma. Build Season already accepts pre-registrations.

At 320 × 640 the workshop link starts at y = 637 in Czech and y = 658 in English. At 375 × 667 it starts at 623 and 644 respectively. These are Chromium measurements with the local Archivo fonts loaded. The old About section mentions a map but provides no map link. A keyboard user encounters 23 logo links before the About content. The logo list includes an internal archive reference. Its length is not a count of partners.

These are interface observations. We have no conversion baseline or evidence that one audience visits more frequently than another.

## Priority and user journeys

Give the single orange action to the open application. Keep the next dated event visible beside it or immediately below it. Use tasks as labels so someone who is both an engineer and a founder can follow either path.

| Intent | First decision and destination | A successful outcome |
| --- | --- | --- |
| Join without a team | Pre-register → /hackathon/#prereg-sec. Offer the format separately at /hackathon/ | The form heading and first field appear after one activation. Reading the format requires no commitment. |
| Fund hardware | Workshop details → /akce/#venture-workshop. Grants → /granty/ | The visitor distinguishes the confirmed date from the future booking and can find other funding. |
| Find a place to build | Makerspaces → city choices → /dilny/ or /dilny/brno/ | A Brno visitor can go straight to the Brno map without passing through Prague. |
| Support a team | Offer a challenge or equipment → /hackathon/#partner-contact. Talk or demo → #join | The company contact form is distinct from participant registration and the meetup contact. |

Use the same fragments under /en/. Keep the existing section IDs so saved links and language switching survive the change.

## Layout and information order

1. Pair the Archivo wordmark with the actual #0 demo photo of the humanoid. Use the existing responsive WebP files. The robot faces toward the text. Keep text on a dark field and the head clear of controls. State what the community does and name both cities.
2. Show the Build Season date range, solo eligibility, pre-registration and a quieter details link. Give the founder workshop a readable date, time, place, topic and a details action. Avoid treating a Luma follow as a reservation.
3. Use compact shortcuts and repurpose About for city selection, funding and partnership. Keep the archive, photos, testimonials and partner contact. Present attendance as the sum across two meetups. Put useful paths ahead of sponsor links and ensure logo links have visible focus.
4. Align titles, descriptions and navigation in both languages. Keep the shared header generator authoritative. Use native destinations that work offline with locally served pages and without JavaScript. Avoid a new client dependency or duplicate image request.

## Acceptance before publication

- At 320 × 640, 375 × 667 and 390 × 844 both event actions fit at default text size. Check 844 × 390, tablets, the 1139/1140 header switch and desktop up to 1920. At enlarged text, allow scrolling and wrapping without losing a control.
- Check both locales for one main heading, matching section order, real links and fragment targets, unique IDs, keyboard focus, 44 px action heights, back navigation and no horizontal overflow. Test reduced motion, disabled JavaScript, and font or photo failure.
- Check the loaded hero resource against the preload and repository image. Re-run shared chrome generation and form regressions with network requests intercepted. No real registrations, email or spreadsheet writes.
- Keep this change on the branch descended from the registration work. Review the full difference against main, including the registration changes, before a production release. The Apps Script deployment has its own lifecycle.

## Research after implementation

Recruit people with each of the four needs in both languages. First show the homepage for five seconds and ask what the group does and where. Then assign one neutral task per person, such as finding a place to solder in Brno or deciding whether a founder can reserve a January seat today. Rotate which task comes first. Record the first choice, wrong turns, completion without hints and what participants expect the action to do. Stop before a live submission.

Treat a mistaken booking or a partner entering the participant form as a critical failure. Review the wording and destination together if the same misunderstanding recurs. Keep mobile and desktop findings separate.

If measurement is later enabled, count unique homepage sessions reaching the intended destination divided by eligible homepage sessions. For form completion, divide confirmed successes by distinct started forms and count retries once. Separate workshop detail views, Luma exits and actual bookings. Compare matching periods and traffic sources within a locale and device category. Do not collect field values, names or email addresses. No tracking is part of this change.

## Implementation check

The two HTML files share `/home.css`. The hero links are ordinary anchors. The workshop row is a single link, and its visible text explains when registration will open. A static logo grid replaces the two animated tracks. The membership of the list and the published figure of 22 partners are unchanged.

The table gives the vertical bounds in CSS pixels from the top of the viewport, rounded to the nearest pixel. The new positions match across the two languages. Measurements use locally served files in Chromium at default text size.

| Viewport | Original workshop link start, CS / EN | New workshop link, top to bottom | New pre-registration button bottom |
| --- | --- | --- | --- |
| 320 × 640 | 637 / 658 | 422–544 | 406 |
| 375 × 667 | 623 / 644 | 433–556 | 417 |
| 390 × 844 | 672 / 672 | 510–640 | 488 |

On a short 568 × 320 screen the single-line wordmark brings the registration button into view at y = 277. The workshop continues below the fold there. The run covered keyboard navigation, the return path through browser history, switching languages at the city selector, a blocked photo and fonts, enlarged content text and JavaScript disabled. These browser checks do not replace testing with visitors or on physical devices.

Run `python3 tools/pages/test_home.py` from the repository root to verify the routes, fragments, headings and image preload. Run `python3 tools/pages/chrome.py` after changing the menu. A second generation should leave the HTML unchanged. The form script has separate offline tests under `node --test tools/forms/preregistration.test.js`.
