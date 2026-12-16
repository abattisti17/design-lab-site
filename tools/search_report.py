"""Weekly search report for designlab.fyi from Google Search Console and Bing Webmaster Tools.

Reads two optional secrets from the environment:
  GSC_SERVICE_ACCOUNT_JSON  the JSON key of a Google Cloud service account that
                            has been added as a user on the Search Console property
  or, instead, signing in as the site owner's own Google account:
  GSC_OAUTH_CLIENT_ID, GSC_OAUTH_CLIENT_SECRET, GSC_OAUTH_REFRESH_TOKEN
                            an OAuth client and a refresh token for the
                            webmasters.readonly scope. Used when all three are set.
  BING_WEBMASTER_API_KEY    the API key from Bing Webmaster Tools > Settings > API access

Optional overrides (repo variables):
  GSC_SITE_URL   e.g. "sc-domain:designlab.fyi" or "https://designlab.fyi/"
  BING_SITE_URL  e.g. "https://designlab.fyi/"

If a secret is missing or a call fails, that part of the report says so and the
rest still runs. The script never fails the job and never prints a key.

Writes report.md and report.json into the folder given as the first argument
(default: search-report-out/). It prints only a status line, never numbers,
because the site repo and its Actions logs are public.

Usage:  python3 tools/search_report.py [out_dir]
"""
import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.parse

import requests

DOMAIN = "designlab.fyi"
SITEMAP_URLS_FALLBACK = [f"https://{DOMAIN}/"]
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITEMAP = ROOT / "designlab_html" / "sitemap.xml"
WINDOW_DAYS = 28
GSC_LAG_DAYS = 3  # Search Console data is final about 2 to 3 days later
TIMEOUT = 60

SECRETS = []  # values to scrub from any text that ends up in the report


def scrub(text):
    text = str(text)
    for s in SECRETS:
        if s:
            text = text.replace(s, "***")
    return text


def sitemap_urls():
    try:
        locs = re.findall(r"<loc>([^<]+)</loc>", SITEMAP.read_text())
        return [l.strip() for l in locs if l.strip()] or SITEMAP_URLS_FALLBACK
    except OSError:
        return SITEMAP_URLS_FALLBACK


def short(url):
    p = urllib.parse.urlparse(url)
    return p.path or "/"


def fmt_pos(p):
    return "n/a" if p is None else f"{p:.1f}"


def pct(a, b):
    return "n/a" if not b else f"{100.0 * a / b:.1f}%"


def change(now, before):
    d = now - before
    return f"{'+' if d >= 0 else ''}{d}"


# ---------------------------------------------------------------- Google


def google_section(today):
    out = {"status": "skipped", "notes": []}
    scope = ["https://www.googleapis.com/auth/webmasters.readonly"]
    oauth = {k: os.environ.get(k, "").strip() for k in
             ("GSC_OAUTH_CLIENT_ID", "GSC_OAUTH_CLIENT_SECRET", "GSC_OAUTH_REFRESH_TOKEN")}
    raw = os.environ.get("GSC_SERVICE_ACCOUNT_JSON", "").strip()

    if all(oauth.values()):
        SECRETS.extend([oauth["GSC_OAUTH_CLIENT_SECRET"], oauth["GSC_OAUTH_REFRESH_TOKEN"]])
        try:
            from google.oauth2.credentials import Credentials
            from google.auth.transport.requests import AuthorizedSession, Request

            creds = Credentials(
                None,
                refresh_token=oauth["GSC_OAUTH_REFRESH_TOKEN"],
                client_id=oauth["GSC_OAUTH_CLIENT_ID"],
                client_secret=oauth["GSC_OAUTH_CLIENT_SECRET"],
                token_uri="https://oauth2.googleapis.com/token",
                scopes=scope,
            )
            creds.refresh(Request())
            SECRETS.append(creds.token or "")
            s = AuthorizedSession(creds)
        except Exception as e:  # noqa: BLE001
            out["status"] = "error"
            out["notes"].append(
                "Couldn't sign in with the Google OAuth secrets. The refresh token may have "
                f"expired or been revoked; make a new one. Detail: {scrub(e)}"
            )
            return out
        account = "your Google account"
    elif raw:
        try:
            info = json.loads(raw)
            SECRETS.append(info.get("private_key", ""))
            SECRETS.append(info.get("private_key_id", ""))
        except ValueError:
            out["status"] = "error"
            out["notes"].append("GSC_SERVICE_ACCOUNT_JSON isn't valid JSON. Paste the whole downloaded key file into the secret.")
            return out
        try:
            from google.oauth2 import service_account
            from google.auth.transport.requests import AuthorizedSession

            creds = service_account.Credentials.from_service_account_info(info, scopes=scope)
            s = AuthorizedSession(creds)
        except Exception as e:  # noqa: BLE001
            out["status"] = "error"
            out["notes"].append(f"Couldn't sign in with the service account: {scrub(e)}")
            return out
        out["service_account"] = info.get("client_email", "")
        account = out["service_account"]
    else:
        out["notes"].append(
            "Not set up yet: add either GSC_SERVICE_ACCOUNT_JSON or the three "
            "GSC_OAUTH_* secrets to the repo."
        )
        return out

    base = "https://www.googleapis.com/webmasters/v3"

    # Which property can this account see?
    site = os.environ.get("GSC_SITE_URL", "").strip()
    try:
        r = s.get(f"{base}/sites", timeout=TIMEOUT)
        r.raise_for_status()
        entries = r.json().get("siteEntry", [])
    except Exception as e:  # noqa: BLE001
        out["status"] = "error"
        out["notes"].append(
            "Couldn't list Search Console properties. Check that the Search Console API "
            f"is enabled in the Google Cloud project. Detail: {scrub(e)}"
        )
        return out
    usable = [
        e["siteUrl"] for e in entries
        if DOMAIN in e.get("siteUrl", "") and e.get("permissionLevel") != "siteUnverifiedUser"
    ]
    out["properties_seen"] = [e.get("siteUrl") for e in entries]
    if not site:
        pref = [u for u in usable if u.startswith("sc-domain:")] + [u for u in usable if not u.startswith("sc-domain:")]
        site = pref[0] if pref else ""
    if not site:
        out["status"] = "error"
        out["notes"].append(
            f"The sign-in works, but {account} can't see the {DOMAIN} property in "
            "Search Console yet (it isn't a user there, or the property isn't verified)."
        )
        return out
    out["property"] = site
    enc = urllib.parse.quote(site, safe="")

    end = today - dt.timedelta(days=GSC_LAG_DAYS)
    start = end - dt.timedelta(days=WINDOW_DAYS - 1)
    prev_end = start - dt.timedelta(days=1)
    prev_start = prev_end - dt.timedelta(days=WINDOW_DAYS - 1)
    out["window"] = [start.isoformat(), end.isoformat()]

    def query(body):
        r = s.post(f"{base}/sites/{enc}/searchAnalytics/query", json=body, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json().get("rows", [])

    def totals(a, b):
        rows = query({"startDate": a.isoformat(), "endDate": b.isoformat()})
        if not rows:
            return {"clicks": 0, "impressions": 0, "position": None}
        x = rows[0]
        return {"clicks": int(x["clicks"]), "impressions": int(x["impressions"]), "position": x.get("position")}

    try:
        out["totals"] = totals(start, end)
        out["totals_previous"] = totals(prev_start, prev_end)
        out["pages"] = [
            {"page": r["keys"][0], "clicks": int(r["clicks"]), "impressions": int(r["impressions"]), "position": r.get("position")}
            for r in query({"startDate": start.isoformat(), "endDate": end.isoformat(), "dimensions": ["page"], "rowLimit": 100})
        ]
        qrows = query({"startDate": start.isoformat(), "endDate": end.isoformat(), "dimensions": ["query", "page"], "rowLimit": 500})
        qrows.sort(key=lambda r: (-r["impressions"], -r["clicks"]))
        out["queries"] = [
            {"query": r["keys"][0], "page": r["keys"][1], "clicks": int(r["clicks"]), "impressions": int(r["impressions"]), "position": r.get("position")}
            for r in qrows
        ]
    except Exception as e:  # noqa: BLE001
        out["status"] = "error"
        out["notes"].append(f"Search analytics call failed: {scrub(e)}")
        return out

    try:
        r = s.get(f"{base}/sites/{enc}/sitemaps", timeout=TIMEOUT)
        r.raise_for_status()
        out["sitemaps"] = [
            {"path": m.get("path"), "lastDownloaded": m.get("lastDownloaded"), "errors": m.get("errors"), "warnings": m.get("warnings")}
            for m in r.json().get("sitemap", [])
        ]
    except Exception as e:  # noqa: BLE001
        out["notes"].append(f"Couldn't read sitemaps: {scrub(e)}")

    out["index"] = []
    for url in sitemap_urls():
        try:
            r = s.post(
                "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
                json={"inspectionUrl": url, "siteUrl": site},
                timeout=TIMEOUT,
            )
            r.raise_for_status()
            st = r.json().get("inspectionResult", {}).get("indexStatusResult", {})
            out["index"].append({
                "url": url,
                "verdict": st.get("verdict"),
                "coverage": st.get("coverageState"),
                "lastCrawl": st.get("lastCrawlTime"),
            })
        except Exception as e:  # noqa: BLE001
            out["index"].append({"url": url, "error": scrub(e)})
    out["status"] = "ok"
    return out


# ---------------------------------------------------------------- Bing

BING = "https://ssl.bing.com/webmaster/api.svc/json"
DATE_RE = re.compile(r"/Date\((-?\d+)")


def bing_date(v):
    m = DATE_RE.search(str(v or ""))
    if not m:
        return None
    d = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(milliseconds=int(m.group(1)))
    return d.date() if d.year > 1900 else None  # Bing uses 0001-01-01 for "never"


def bing_section(today):
    out = {"status": "skipped", "notes": []}
    key = os.environ.get("BING_WEBMASTER_API_KEY", "").strip()
    if not key:
        out["notes"].append("Not set up yet: the repo secret BING_WEBMASTER_API_KEY is empty.")
        return out
    SECRETS.append(key)

    def call(method, **params):
        params["apikey"] = key
        try:
            r = requests.get(f"{BING}/{method}", params=params, timeout=TIMEOUT)
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(scrub(e)) from None
        if r.status_code != 200:
            raise RuntimeError(f"{method} returned HTTP {r.status_code}: {scrub(r.text[:200])}")
        return r.json().get("d")

    site = os.environ.get("BING_SITE_URL", "").strip()
    try:
        sites = call("GetUserSites") or []
    except Exception as e:  # noqa: BLE001
        out["status"] = "error"
        out["notes"].append(f"Couldn't list Bing sites. Check the API key. Detail: {scrub(e)}")
        return out
    out["sites_seen"] = [x.get("Url") for x in sites]
    if not site:
        mine = [x for x in sites if DOMAIN in (x.get("Url") or "")]
        verified = [x for x in mine if x.get("IsVerified")]
        pick = (verified or mine)
        site = pick[0]["Url"] if pick else ""
    if not site:
        out["status"] = "error"
        out["notes"].append(f"The key works, but {DOMAIN} isn't in this Bing Webmaster account yet.")
        return out
    out["site"] = site
    since = today - dt.timedelta(days=WINDOW_DAYS)
    out["window"] = [since.isoformat(), today.isoformat()]

    def agg(rows, keyname):
        acc = {}
        for r in rows or []:
            d = bing_date(r.get("Date"))
            if d is None or d < since:
                continue
            k = r.get(keyname)
            a = acc.setdefault(k, {"clicks": 0, "impressions": 0, "_pos": 0.0, "_w": 0})
            imp = int(r.get("Impressions") or 0)
            a["clicks"] += int(r.get("Clicks") or 0)
            a["impressions"] += imp
            p = r.get("AvgImpressionPosition")
            if p is not None and p >= 0:
                a["_pos"] += p * imp
                a["_w"] += imp
        res = []
        for k, a in acc.items():
            res.append({
                "key": k, "clicks": a["clicks"], "impressions": a["impressions"],
                "position": (a["_pos"] / a["_w"]) if a["_w"] else None,
            })
        res.sort(key=lambda x: (-x["impressions"], -x["clicks"]))
        return res

    ok = True
    try:
        traffic = call("GetRankAndTrafficStats", siteUrl=site) or []
        recent = [t for t in traffic if (bing_date(t.get("Date")) or dt.date.min) >= since]
        out["totals"] = {
            "clicks": sum(int(t.get("Clicks") or 0) for t in recent),
            "impressions": sum(int(t.get("Impressions") or 0) for t in recent),
        }
    except Exception as e:  # noqa: BLE001
        ok = False
        out["notes"].append(f"Traffic stats failed: {scrub(e)}")
    try:
        out["queries"] = agg(call("GetQueryStats", siteUrl=site), "Query")
    except Exception as e:  # noqa: BLE001
        ok = False
        out["notes"].append(f"Query stats failed: {scrub(e)}")
    try:
        out["pages"] = agg(call("GetPageStats", siteUrl=site), "Query")
    except Exception as e:  # noqa: BLE001
        ok = False
        out["notes"].append(f"Page stats failed: {scrub(e)}")
    try:
        crawl = call("GetCrawlStats", siteUrl=site) or []
        crawl.sort(key=lambda c: bing_date(c.get("Date")) or dt.date.min)
        if crawl:
            c = crawl[-1]
            out["crawl"] = {
                "date": str(bing_date(c.get("Date"))),
                "in_index": c.get("InIndex"),
                "crawled_pages": c.get("CrawledPages"),
                "crawl_errors": c.get("CrawlErrors"),
                "in_links": c.get("InLinks"),
            }
    except Exception as e:  # noqa: BLE001
        ok = False
        out["notes"].append(f"Crawl stats failed: {scrub(e)}")
    out["urls"] = []
    for url in sitemap_urls():
        try:
            u = call("GetUrlInfo", siteUrl=site, url=url) or {}
            out["urls"].append({
                "url": url,
                "http_status": u.get("HttpStatus"),
                "last_crawled": str(bing_date(u.get("LastCrawledDate")) or ""),
                "discovered": str(bing_date(u.get("DiscoveryDate")) or ""),
            })
        except Exception as e:  # noqa: BLE001
            out["urls"].append({"url": url, "error": scrub(e)})
    out["status"] = "ok" if ok else "partial"
    return out


# ---------------------------------------------------------------- report


def render(today, g, b):
    L = [f"# Search report for {DOMAIN}, {today.isoformat()}", ""]

    L += ["## Google", ""]
    if g["status"] in ("ok",):
        t, p = g["totals"], g["totals_previous"]
        L.append(f"Property {g['property']}, {g['window'][0]} to {g['window'][1]} (28 days, vs the 28 days before).")
        L.append("")
        L.append(f"- Clicks: {t['clicks']} ({change(t['clicks'], p['clicks'])})")
        L.append(f"- Impressions: {t['impressions']} ({change(t['impressions'], p['impressions'])})")
        L.append(f"- Click rate: {pct(t['clicks'], t['impressions'])}")
        L.append(f"- Average position: {fmt_pos(t['position'])}")
        L.append("")
        L.append("### Pages")
        L.append("")
        if g["pages"]:
            for x in g["pages"]:
                L.append(f"- {short(x['page'])}: {x['impressions']} impressions, {x['clicks']} clicks, position {fmt_pos(x['position'])}")
        else:
            L.append("- No page showed up in Google results in this window.")
        L.append("")
        L.append("### Searches that showed the site (top 25 by impressions)")
        L.append("")
        if g["queries"]:
            for x in g["queries"][:25]:
                L.append(f"- \"{x['query']}\" on {short(x['page'])}: {x['impressions']} impressions, {x['clicks']} clicks, position {fmt_pos(x['position'])}")
            if len(g["queries"]) > 25:
                L.append(f"- {len(g['queries']) - 25} more in report.json")
        else:
            L.append("- None yet. Google hides rare searches, so small numbers can show up as pages with no searches.")
        L.append("")
        L.append("### Indexing")
        L.append("")
        for x in g["index"]:
            if "error" in x:
                L.append(f"- {short(x['url'])}: couldn't check ({x['error']})")
            else:
                crawl = (x.get("lastCrawl") or "never")[:10]
                L.append(f"- {short(x['url'])}: {x.get('coverage') or x.get('verdict') or 'unknown'}, last crawled {crawl}")
        if g.get("sitemaps") is not None:
            if g["sitemaps"]:
                for m in g["sitemaps"]:
                    L.append(f"- Sitemap {m['path']}: last read {(m.get('lastDownloaded') or 'never')[:10]}, {m.get('errors') or 0} errors")
            else:
                L.append("- No sitemap submitted in Search Console.")
    L += [f"- {n}" for n in g["notes"]]
    L.append("")

    L += ["## Bing", ""]
    if b["status"] in ("ok", "partial"):
        L.append(f"Site {b['site']}, last 28 days. Bing reports queries by week, so the edges are rough.")
        L.append("")
        if "totals" in b:
            t = b["totals"]
            L.append(f"- Clicks: {t['clicks']}")
            L.append(f"- Impressions: {t['impressions']}")
            L.append(f"- Click rate: {pct(t['clicks'], t['impressions'])}")
        if b.get("crawl"):
            c = b["crawl"]
            L.append(f"- Pages in Bing's index: {c['in_index']} (crawl errors {c['crawl_errors']}, as of {c['date']})")
        L.append("")
        L.append("### Pages")
        L.append("")
        if b.get("pages"):
            for x in b["pages"]:
                L.append(f"- {short(x['key'])}: {x['impressions']} impressions, {x['clicks']} clicks, position {fmt_pos(x['position'])}")
        else:
            L.append("- No page showed up in Bing results in this window.")
        L.append("")
        L.append("### Searches that showed the site (top 25 by impressions)")
        L.append("")
        if b.get("queries"):
            for x in b["queries"][:25]:
                L.append(f"- \"{x['key']}\": {x['impressions']} impressions, {x['clicks']} clicks, position {fmt_pos(x['position'])}")
        else:
            L.append("- None yet.")
        L.append("")
        L.append("### Crawling")
        L.append("")
        for x in b.get("urls", []):
            if "error" in x:
                L.append(f"- {short(x['url'])}: couldn't check ({x['error']})")
            else:
                status = f", HTTP {x['http_status']}" if x.get("http_status") else ""
                L.append(f"- {short(x['url'])}: last crawled {x['last_crawled'] or 'never'}{status}")
    L += [f"- {n}" for n in b["notes"]]
    L.append("")
    return "\n".join(L)


def main():
    out_dir = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "search-report-out")
    out_dir.mkdir(parents=True, exist_ok=True)
    today = dt.date.today()
    try:
        g = google_section(today)
    except Exception as e:  # noqa: BLE001
        g = {"status": "error", "notes": [f"Unexpected error: {scrub(e)}"]}
    try:
        b = bing_section(today)
    except Exception as e:  # noqa: BLE001
        b = {"status": "error", "notes": [f"Unexpected error: {scrub(e)}"]}
    md = scrub(render(today, g, b))
    data = scrub(json.dumps({"date": today.isoformat(), "google": g, "bing": b}, indent=2, default=str))
    (out_dir / "report.md").write_text(md)
    (out_dir / "report.json").write_text(data + "\n")
    # The site repo is public, so its Actions logs are too: print status only, never numbers.
    print(f"Report written. Google: {g.get('status')}. Bing: {b.get('status')}.")


if __name__ == "__main__":
    main()
