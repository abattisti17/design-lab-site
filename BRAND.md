# Design Lab brand and design system

Version 0.3, "Drawing set", November 2026. Living reference: `designlab_html/styleguide/` (not linked from the site, `noindex`).

## The one rule

Pages use the tokens in `designlab_html/css/site.css`. Never write raw hex values, font names or pixel spacing into a page. If a token is missing, add it to `site.css` and the style guide first.

`css/styles.css` is the old Bootstrap theme. Leave it alone; `site.css` loads after it and overrides what matters.

## Direction

Borrowed from architects' own drawings: black linework on white, hatching for what's used, dimension strings for amounts, a redline revision cloud for what's wrong, trace paper for what's still being worked out, and a title block at the foot of every page. The audience reads drawings all day, so the page speaks their visual language.

Spend boldness in one place per page. On the Mullion page that's the Monday email in the hero, drawn as a transmittal sheet on grid paper (From / Sent / Subject header, then the phase bars). The full fee drawing sits lower on the page as supporting detail. Everything else stays quiet.

## Color

- `--paper #FFFFFF` page
- `--ink #000000` text, linework, buttons (21:1)
- `--pencil #5B6169` secondary text and captions (6.3:1)
- `--line-light #D4D4D4` minor rules
- `--trace #FFF6C2` the founding offer only
- `--redline #C8201A` over budget and markup only (5.7:1)

## Type

- Archivo variable, self-hosted in `assets/fonts/` (SIL OFL). No third-party font requests.
- Headlines: 118% width (`--wide`), weight 650 to 700, tight tracking.
- Body: normal width, weight 400, 18px, line height 1.55.
- Scale: 14, 16, 18, 22, 30, 40, 60px (`--text-xs` to `--text-3xl`).
- Sentence case everywhere, including buttons. Tabular figures by default.

## Shape and space

- Radius 2px on buttons and the trace sheet, nothing else.
- Lines are 1px black (`--line`). Hatching: `--hatch` (black) and `--hatch-red`.
- Spacing: 4px base. Steps 4, 8, 12, 16, 24, 32, 48, 72, 112.
- Reading width: 36rem (`--measure`).

## Components

In `site.css`, shown in the style guide: `.site-header`, `.wordmark`, `.btn` (`.btn-primary`, `.btn-outline`, `.btn-sm`), `.cta`, the fee drawing (`.drawing`, `.fee-run`, `.phase`, `.dim`, `.bar`, `.used`, `.over`, `.cloud`, `.markup`, `.legend`), `.problems`, `.work` (now and next panels), `.plate` (small drawing on grid paper), `.scribble` (open pencil sketch for what is next), `.process`, `.steps`, `.trace`, `.terms`, `.founder`, `.prose`, `.title-block`, door pages: `.features` (feature list with a mockup plate each), `.ui` mockup parts (`.ui-head`, `.ui-row`, `.ui-tag`, `.ui-bar`, `.ui-btn`, `.ui-check`), `.door-form`, `.lockup`, `.mark`, `.endorser`, `.mail-plate` and `.mail` (the Monday email visual), `.faq`, `.hero-grid`, guide pages: `.answer` (short answer), `.checklist`, `.ours` (marks our own suggestions), `.product-box`. The old door pages were archived Nov 29, 2026 (`archive/`); `tools/build_doors.py` is no longer used.

## Voice

- Plain, specific, short sentences, in the buyer's words (fees, phases, billing day).
- Say what it does and what it costs. No hype.
- No em dashes. No "it's X, not Y" constructions. No clever closing lines.

## What we don't do

These are the defaults of generated sites:

- Cream backgrounds, serif display headlines, purple or clay accents
- All-caps labels above headings, monospace data labels, arrows on links, middle-dot meta strings
- Rounded cards with soft shadows, gradient washes, icon-in-a-circle bullets
- Fake browser chrome around product shots

## Identity

- Design Lab is the umbrella brand: an incubator that spins out products. Wordmark "Design Lab" in Archivo at 125% width, weight 750.
- Design Lab favicon: white "DL" on a black square (`assets/favicon.svg`). Used on the homepage, privacy and terms.
- Voice: "we" on Design Lab pages. On product pages, the product is the subject ("Mullion emails you") and the founder is "I".

## Product sub-brands

Products are endorsed brands: the product name leads, "by Design Lab" is a small endorsement. When a product moves to its own domain, drop the endorser from the header and keep it only in the footer.

- **Lockup** (`.lockup`): mark + product name in `.wordmark` at `--text-lg`, then "by Design Lab" in `.endorser` (`--text-xs`, `--pencil`). Stacked below 576px. Mark + product name link to the product page; "by Design Lab" links to the homepage (Rosso's call, Nov 29, 2026).
- **Mark rules**: 32-unit grid, 2-unit strokes on odd coordinates so it stays crisp at 16px, ink only. Never red (red means over budget).
- **Assets** per product in `assets/<product>/`: `favicon.svg`, `favicon-32.png`, `favicon-180.png`. Social image at `assets/img/og-<page>.png`, 1200x630.
- **One descriptor per product**, used everywhere (footer, social image, page title, homepage card, structured data, Stripe).
- **The name must appear in**: header lockup, the product visual (e.g. the email's From line), footer, page title, social image, Stripe product name and statement descriptor.

### Mullion

- Name: Mullion (the bar dividing window panes). Descriptor: "The Monday fee check for architecture firms."
- Mark: a window elevation, one off-center mullion, a transom on the wider side, heavy sill line.
  `<svg viewBox="0 0 32 32"><path d="M7 3h18v22H7zM15 3v22M15 11h10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 28h26" stroke="currentColor" stroke-width="4"/></svg>`
- Favicon: the mark, black on a white rounded square (`assets/mullion/`).
- Page: designlab.fyi/architecture/. Stripe statement descriptor: DESIGNLAB* MULLION.

### Specloop

- Name: Specloop. Descriptor: "The agent that runs your spec reviews." (the footer line on every Specloop page).
- Mark: a sheet outline with a revision delta (triangle) inside it.
  `<svg viewBox="0 0 32 32"><path d="M7 3h18v26H7z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16 10l7 13H9z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>`
- Favicon: the mark, black on a white rounded square (`assets/specloop/`: `favicon.svg`, `favicon-32.png`, `favicon-180.png`). The pages link only the SVG for now.
- Social image: `assets/img/og-specloop.png`.
- Pages: designlab.fyi/specloop/ and its guides under /specloop/.

## LinkedIn company page

Files in `brand/linkedin/`, outside `designlab_html/`, so they are never uploaded to the site. Rebuild with `python3 tools/build_brand_files.py`.

- Logo: `design-lab-logo-400.png` (400x400), `@2x` at 800x800, SVG source. Same as the favicon: white "DL" on black.
- Banner: `design-lab-banner-4200x700.png` (4200x700, LinkedIn's current Page cover size), SVG source. Grid paper with a title block: Design Lab, Specloop, Mullion, each with its descriptor. All text sits in the middle half, right of center, because LinkedIn's cropper trims the edges and its logo covers the bottom left.
