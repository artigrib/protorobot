# Build Season · participant and partner journeys

20 December 2026 · Czech and English · baseline `4cf3099`

## What the visitor sees

The main homepage action opens the participant form directly. A visitor may arrive without reading the programme. On the baseline at 320 × 640 the bottom 42 pixels of the preceding partner submit button are still in the viewport. The participant heading does not name the event or the month.

The previous optional profile puts the first sharing checkbox 2,006 pixels below the disclosure in Czech and 2,082 in English at that width. At 390 × 844 the distances are 1,634 and 1,611 pixels. A closed disclosure says the profile can be skipped even after a recipient has been selected. These are measurements in Chromium with the site fonts loaded. They describe the interface, not visitor behaviour.

## Decisions in priority order

| Entry | Question to answer | Acceptance check |
| --- | --- | --- |
| Homepage → #prereg-sec | What am I applying for? | Show Build Season, March–April 2027, no commitment, what email to expect and a link back to the programme. Show the first field without another interaction. No competing company submit button. |
| Programme | Can I join solo, with my own idea, or remotely? | Explain both tracks before the timetable. Identify the in-person final for simulation finalists. Choosing a track fills only that answer. It stays editable and an undecided visitor can proceed. |
| Optional contact sharing | Who will receive my contact? | Give hiring companies and project partners separate, unchecked controls. Show the actual recipient groups when collapsed. Seeking a job must never opt anyone in. Changing a choice after an error creates a fresh submission ID. |
| Company → #partners or #partner-contact | How can we contribute? | Distinguish proposing a challenge, providing technology and hosting a team. Keep a direct route to a short call request with the four existing required answers. |

## Page and data constraints

Keep the introduction focused on pre-registration and company participation. At widths up to 820 px, show the tracks immediately after the introduction and skip downloading the photo. On wider screens, show the REVEL Robotics hand with a dated Brno caption and no link. The community note under “Who it is for” links to the Brno archive.

Keep January workshops distinct from the main programme. Exact hackathon dates, workshop access, prizes and residency hosts are not confirmed. Preserve the existing form endpoint, language-specific privacy links, input names, submission lock, timeout, hidden equipment rules and contact fallback. Do not add trackers, local storage or additional required answers.

The participant form precedes the company section. Both form anchors remain usable without JavaScript. Keep the detailed experience questions optional and allow an optional radio answer to be cleared. Maintain the shared header and footer through the existing generator.

## Checks and research

Regenerate both pages twice. Verify the same files on the second pass. Follow the links from both homepages and event calendars. Exercise narrow portrait and landscape screens, desktop, keyboard, enlarged text, disabled scripts, late responses, errors and retries. Intercept every submission locally. No live spreadsheet writes, email or backend deployment are needed.

For a moderated check, ask a solo visitor to choose a remote project and describe any travel, a job seeker to express interest without sharing contact details, and a company to offer equipment. Ask what email they expect, which dates are confirmed and who can receive their details. Record wrong turns and misunderstandings before discussing the design. Distinguish a confirmed form response from a click and deduplicate unchanged retries in any future measurement.

## Implementation review

The page source is `tools/pages/gen_hackathon.py`. Run `python3 tools/pages/gen_hackathon.py .` from the repository root. Repeating the generation and applying the header generator left the checked output unchanged.

| Browser observation | Czech | English |
| --- | --- | --- |
| First sharing checkbox below its own disclosure at 320 × 640 | 71 px | 71 px |
| Same measurement at 390 × 844 | 71 px | 71 px |
| Submit button top relative to the 320 × 640 viewport after opening #prereg-sec, optional groups closed | 1,214 px | 1,214 px |
| Same measurement before the change | 1,280 px | 1,282 px |

These are layout distances in CSS pixels. The shorter path to the sharing controls comes from making them independently expandable. The form still requires scrolling on phones.

The Chromium pass covered 25 viewport sizes per language. Additional checks at five sizes doubled content text. The three track choices and all four recipient combinations were exercised at widths of 320, 390 and 1,440 px. After revoking consent, the next simulated submission carried the updated flags and a new request ID. Retrying identical answers kept the ID. The optional profile can be left closed in every case.

The reproducible static checks run with `python3 -m unittest discover -s tools/pages -p 'test_*.py'`. The separate Apps Script checks run with `node --test tools/forms/preregistration.test.js`. Browsers used simulated network responses. Live delivery and conversion rates were not measured.
