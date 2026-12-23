# ADS-v1: search ads test for Mullion (draft, nothing is running)

Two landing pages, same product, two audiences. Each has the $100 deposit button and an email sign-up for people not ready to pay. Both pages are `noindex` and left out of `sitemap.xml`, so they don't compete with `/architecture/` in search.

- Architects: `https://designlab.fyi/fees/architects/`
- Engineers: `https://designlab.fyi/fees/engineers/`

No ad account, budget or spend is set up. This file is the draft for when you decide to run it.

## Tracking

- Final URL with UTM tags, so sign-ups record where they came from (the form saves `utm_*` to the `signups` table):
  - `https://designlab.fyi/fees/architects/?utm_source=google&utm_medium=cpc&utm_campaign=ads-v1-arch`
  - `https://designlab.fyi/fees/engineers/?utm_source=google&utm_medium=cpc&utm_campaign=ads-v1-eng`
- Deposit clicks: go links `lp-arch-claim-top`, `lp-arch-claim-bottom`, `lp-eng-claim-top`, `lp-eng-claim-bottom` (AWStats, Pages-URL).
- Sign-ups: `signups` table, `test = ads-v1`, `page = lp-architects` or `lp-engineers`.

## Architects

### Keywords (phrase match)

1. "architecture fee tracking"
2. "architect project budget tracking"
3. "track hours against fee architecture"
4. "phase fee tracking architects"
5. "fixed fee project tracking architecture firm"
6. "architecture project over budget"
7. "small architecture firm project management software"
8. "monograph alternative"
9. "bqe core alternative"

### Ad A

- Headlines: See Which Phases Are Over Fee | Fee Check for Architects | $49 a Month, No Demo Needed
- Descriptions: Mullion compares hours to each phase fee and emails you the phases losing money. / For fixed-fee firms of 1 to 20 people. Works with Harvest, Clockify or a CSV.

### Ad B

- Headlines: Catch Fee Overruns in Week 2 | Phase Fees vs Hours, Weekly | Built for Small Firms
- Descriptions: Find out DD is over its fee while there's still time to fix it. Founding spots open now. / $100 refundable deposit, credited to your bill. Early access opens in February.

## Engineers (structural, civil, MEP)

### Keywords (phrase match)

1. "engineering firm project budget tracking"
2. "structural engineering project management software"
3. "MEP firm fee tracking"
4. "civil engineering project budget software"
5. "track hours against fee engineering"
6. "engineering consultant fee overrun"
7. "fixed fee project tracking engineering firm"
8. "ajera alternative"
9. "bqe core alternative small firm"

### Ad A

- Headlines: See Which Phases Are Over Fee | Weekly Fee Check for Engineers | $49 a Month, No Demo Needed
- Descriptions: Mullion compares hours to each phase fee and emails you the phases losing money. / For structural, civil and MEP firms of 1 to 20 people. Works with your time tracker.

### Ad B

- Headlines: Consultant Fee Running Out? | Phase Fees vs Hours, Weekly | Built for Small Firms
- Descriptions: Extra coordination rounds come out of your fee. See which phases are over, weekly. / $100 refundable deposit, credited to your bill. Early access opens in February.

## Negative keywords (both)

jobs, salary, career, course, degree, template, free, excel, calculator, hourly rate

## Notes

- Competitor names (Monograph, BQE Core, Ajera) are fine as keywords, but keep them out of the ad text.
- Google limits: headlines 30 characters, descriptions 90. All of the above fit.
