# SPEC-v1: search ads test for Specloop (draft, nothing is running)

Specloop is a sacrificial concept: an agent that runs every review round on a project's spec. The product isn't built. This test asks one thing: will project architects and spec writers leave an email or book a call for it?

- Page: `https://designlab.fyi/specloop/` (noindex, not in `sitemap.xml`)
- No ad account, budget or spend is set up. This file is the draft for when you decide to run it.
- Suggested size: about $150, split across the two markets below, until each has 150 or more visits.

## Tracking

- Final URLs with UTM tags (the form saves `utm_*` to the `signups` table):
  - US: `https://designlab.fyi/specloop/?utm_source=google&utm_medium=cpc&utm_campaign=spec-v1-us`
  - UK, Ireland, Australia: `https://designlab.fyi/specloop/?utm_source=google&utm_medium=cpc&utm_campaign=spec-v1-uk`
- Sign-ups: `signups` table, `test = spec-v1`, `page = lp-specloop`.
- Calls: go links `spec1-call-top` and `spec1-call-bottom` (AWStats, Pages-URL), then bookings in Proton Calendar.

## Pass and kill (starting guesses, set before launch)

- Pass: 5% or more of ad visitors leave an email, or two or more book a call.
- Kill: under 2% after 150 or more visits, and no calls.

## US keywords (phrase match)

1. "specification review architects"
2. "construction specification software"
3. "spec writing software architects"
4. "masterformat specification software"
5. "construction spec coordination"
6. "bid addendum software"
7. "bidder questions construction"
8. "masterspec alternative"

## UK, Ireland, Australia keywords (phrase match)

1. "specification software architects"
2. "nbs chorus alternative"
3. "nbs specification collaboration"
4. "tender queries management"
5. "tender clarifications software"
6. "specification coordination consultants"
7. "quantity surveyor specification review"

## Ad A (the agent)

- Headlines: AI Agent for Spec Reviews | Stop Chasing Spec Comments | One Spec, Every Consultant
- Descriptions: Specloop sends consultants their sections, chases late replies and merges comments. / You only see the conflicts. Free on one live project during the 2027 pilot.

## Ad B (the conflicts)

- Headlines: Catch Conflicts Before Bids | Every Change Priced by Your QS | Change Log on Every Revision
- Descriptions: When the contractor's swap breaks the fire rating, you hear first, with the cost. / Join the pilot: an agent that runs spec review rounds for architects. No card needed.

## Ad C (bids and tenders)

- Headlines: Bidder Questions, Answered | Addenda Drafted From Your Spec | Spec Q&A During Bidding
- Descriptions: Specloop answers bidder questions from your spec and drafts the addendum for sign-off. / For architects running bids or tenders with many consultants. Join the 2027 pilot.
