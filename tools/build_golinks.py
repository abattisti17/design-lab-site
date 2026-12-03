"""Builds tracking links (go links) for designlab.fyi from golinks.csv.

Each row becomes designlab_html/go/<slug>/index.html: a tiny page that
forwards to the destination. The server log records the visit to /go/<slug>/,
so AWStats shows how many people clicked that link. Everyone who got the same
email gets the same link, so this counts clicks per email step, never per person.

Usage (from the repo root):  python3 tools/build_golinks.py
Then commit and push to main to deploy. See GOLINKS.md.
"""
import csv, html, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "golinks.csv"
OUT = ROOT / "designlab_html" / "go"
SLUG_OK = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8" />
<title>Redirecting | Design Lab</title>
<meta name="robots" content="noindex, nofollow" />
<meta name="referrer" content="no-referrer" />
<meta http-equiv="refresh" content="0; url={dest}" />
<script>location.replace({dest_js});</script>
</head><body><p>Taking you there. <a href="{dest}">Continue</a>.</p></body></html>
"""

def main():
    rows = list(csv.DictReader(REGISTRY.open()))
    seen = set()
    for r in rows:
        slug, dest = r["slug"].strip(), r["destination"].strip()
        if not SLUG_OK.match(slug):
            sys.exit(f"Bad slug '{slug}': use lowercase letters, numbers and dashes.")
        if slug in seen:
            sys.exit(f"Duplicate slug '{slug}'. Slugs are permanent; pick a new one.")
        if not (dest.startswith("/") or dest.startswith("https://")):
            sys.exit(f"Destination for '{slug}' must start with / or https://")
        seen.add(slug)
        d = OUT / slug
        d.mkdir(parents=True, exist_ok=True)
        js = '"' + dest.replace("\\", "\\\\").replace('"', '\\"') + '"'
        (d / "index.html").write_text(PAGE.format(dest=html.escape(dest, quote=True), dest_js=js))
    print(f"Built {len(rows)} go links in {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
