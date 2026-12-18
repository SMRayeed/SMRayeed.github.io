#!/usr/bin/env python3
"""Fetch citation statistics from a public Google Scholar profile into data/scholar.json.

Run daily by .github/workflows/scholar.yml. Also runs by hand from any machine:
    python3 scripts/update_scholar.py
Uses only the standard library. On any failure the old file is kept, so a blocked request never breaks the
site, and the script exits with status 1 so the failed run is visible.
"""
import datetime, html, json, os, re, sys, time, urllib.request

USER = "Xv0o0F4AAAAJ"
URL = f"https://scholar.google.com/citations?user={USER}&hl=en&pagesize=100"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "scholar.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def fetch():
    last = None
    for wait in (0, 20, 60):
        time.sleep(wait)
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
            with urllib.request.urlopen(req, timeout=30) as r:
                page = r.read().decode("utf-8", "replace")
            if "gsc_rsb_st" in page:
                return page
            last = "profile table not found (likely a captcha page)"
        except Exception as e:  # network error or HTTP 429
            last = repr(e)
    raise RuntimeError(last)


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def parse(page):
    table = re.search(r'<table id="gsc_rsb_st".*?</table>', page, re.S).group(0)
    since = re.findall(r"<th[^>]*>(.*?)</th>", table, re.S)
    since_label = text(since[-1]) if since else "Since"
    rows = {}
    for tr in re.findall(r"<tr>(.*?)</tr>", table, re.S):
        name = re.search(r'class="gsc_rsb_sc1"[^>]*>(.*?)</td>', tr, re.S)
        vals = re.findall(r'class="gsc_rsb_std">(\d*)</td>', tr)
        if name and len(vals) == 2:
            rows[text(name.group(1)).lower()] = [int(v or 0) for v in vals]
    years = [int(y) for y in re.findall(r'class="gsc_g_t"[^>]*>(\d{4})</span>', page)]
    cites = [0] * len(years)
    for style, n in re.findall(r'class="gsc_g_a"[^>]*style="([^"]*)"[^>]*>\s*<span class="gsc_g_al">(\d+)</span>', page):
        z = re.search(r"z-index:\s*(\d+)", style)
        if z and years:
            cites[-int(z.group(1))] = int(n)
    pubs = []
    for tr in re.findall(r'<tr class="gsc_a_tr">(.*?)</tr>', page, re.S):
        t = re.search(r'class="gsc_a_at"[^>]*>(.*?)</a>', tr, re.S)
        c = re.search(r'class="gsc_a_ac[^"]*"[^>]*>(\d*)</a>', tr)
        y = re.search(r'class="gsc_a_h gsc_a_hc[^"]*">(\d{4})?</span>', tr)
        if t:
            pubs.append({"title": text(t.group(1)), "cited_by": int(c.group(1)) if c and c.group(1) else 0,
                         "year": int(y.group(1)) if y and y.group(1) else None})
    get = lambda k: rows.get(k, [0, 0])
    return {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
        "profile": f"https://scholar.google.com/citations?user={USER}",
        "since_label": since_label,
        "citations": {"all": get("citations")[0], "since": get("citations")[1]},
        "h_index": {"all": get("h-index")[0], "since": get("h-index")[1]},
        "i10_index": {"all": get("i10-index")[0], "since": get("i10-index")[1]},
        "by_year": [{"year": y, "citations": c} for y, c in zip(years, cites)],
        "publications": pubs,
    }


def main():
    try:
        data = parse(fetch())
    except Exception as e:
        print(f"Scholar fetch failed, keeping the old file: {e}")
        # Fail the run so the Actions tab shows it and GitHub sends a notice.
        return 1
    if data["citations"]["all"] == 0 and os.path.exists(OUT):
        print("Parsed zero citations, keeping the old file.")
        return 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print(f"Wrote {OUT}: {data['citations']['all']} citations, h-index {data['h_index']['all']}, "
          f"i10-index {data['i10_index']['all']}, {len(data['by_year'])} years")
    return 0


if __name__ == "__main__":
    sys.exit(main())
