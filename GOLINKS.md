# Go links (tracking links for campaigns and experiments)

Short links like `designlab.fyi/go/arch2-1/` that forward to a page. Each one is used in exactly one place (one email step, one post, one ad), so the server log tells us how many clicks that one placement got.

## Privacy
- Everyone who gets the same email gets the same link. We learn "email 1 got 9 clicks", never who clicked.
- No cookies, no scripts that collect anything, no per-person links. The forwarding page sends no referrer.
- Keep Instantly's own click tracking OFF. It gives every recipient a unique link, which is the per-person tracking we don't want.

## Add links for a new campaign or experiment
1. Add one row per placement to `golinks.csv`:
   - `slug`: short, neutral, permanent. Pattern: segment + version + step, e.g. `arch3-1`. Never reuse a slug, never put words like "sale" in it (recipients can see it).
   - `destination`: a site path (`/architecture/`) or a full `https://` URL.
   - `experiment`: the experiment ID from the project folder (e.g. `ARCH-v3-QUESTION`).
   - `step`: where the link is used (e.g. `M1 page link`).
2. Run `python3 tools/build_golinks.py`.
3. Commit and push to `main`. The deploy uploads `designlab_html/go/`.
4. Check the link works: open `https://designlab.fyi/go/<slug>/`.
5. In the email, keep the visible text the same (e.g. "designlab.fyi/architecture") and set the hyperlink to `https://designlab.fyi/go/<slug>/`.

## Read the results
- AWStats (Electric Embers control panel > Metrics > Awstats) > Pages-URL > Full list. Each `/go/<slug>/` row is that link's clicks for the month.
- Clicks on a go link also show up as a view of the destination page, so don't add them together.
- Email security scanners sometimes open links automatically. Compare steps against each other rather than reading the raw number as people.

## Retire a link
Leave the row and the page in place, so old emails keep working. Add "retired YYYY-MM-DD" to `notes`.
