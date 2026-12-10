"""Build the K-Beauty Export Radar static site from exports.csv.

Usage: python build_site.py <exports.csv> <out_dir>
Pages: index.html, one page per country (top 30 by latest YTD), sitemap.xml, robots.txt.
All numbers are computed here from Korea Customs Service data; no AI-written text.
"""
import csv, json, os, sys, collections, datetime, html

SRC, OUT = sys.argv[1], sys.argv[2]
BASE = "https://gkstmdgjs84.github.io/kbeauty-export-radar"
ETSY = "https://www.etsy.com/listing/4634401959/k-beauty-import-profit-calculator-uk-eu"
GUMROAD = "https://gkstmdgjs.gumroad.com/l/vrnmi"
CAT = {"330499": "Skincare", "330410": "Lip makeup", "330420": "Eye makeup", "330430": "Nail",
       "330491": "Powders", "3303": "Fragrance", "3305": "Hair care", "3307": "Body, bath & other"}
EN = {"US": "United States", "CN": "China", "JP": "Japan", "HK": "Hong Kong", "VN": "Vietnam",
      "RU": "Russia", "TW": "Taiwan", "TH": "Thailand", "GB": "United Kingdom", "PL": "Poland",
      "AE": "UAE", "CA": "Canada", "MY": "Malaysia", "SG": "Singapore", "ID": "Indonesia",
      "PH": "Philippines", "AU": "Australia", "KZ": "Kazakhstan", "KG": "Kyrgyzstan",
      "DE": "Germany", "FR": "France", "NL": "Netherlands", "ES": "Spain", "IT": "Italy",
      "SA": "Saudi Arabia", "MX": "Mexico", "BR": "Brazil", "IN": "India", "MN": "Mongolia",
      "UZ": "Uzbekistan", "TR": "Turkey", "IL": "Israel", "NZ": "New Zealand", "CL": "Chile",
      "PE": "Peru", "CO": "Colombia", "AR": "Argentina", "EG": "Egypt", "ZA": "South Africa",
      "NG": "Nigeria", "KW": "Kuwait", "QA": "Qatar", "OM": "Oman", "BH": "Bahrain",
      "CZ": "Czechia", "HU": "Hungary", "RO": "Romania", "SE": "Sweden", "DK": "Denmark",
      "NO": "Norway", "FI": "Finland", "BE": "Belgium", "AT": "Austria", "CH": "Switzerland",
      "IE": "Ireland", "PT": "Portugal", "GR": "Greece", "UA": "Ukraine", "KH": "Cambodia",
      "MM": "Myanmar", "LA": "Laos", "BD": "Bangladesh", "PK": "Pakistan"}
UKEU = {"GB", "DE", "FR", "NL", "PL", "ES", "IT", "IE", "BE", "DK", "SE", "RO", "CZ", "HU",
        "AT", "FI", "PT", "GR", "NO", "CH"}

rows = [r for r in csv.DictReader(open(SRC)) if r["hs"] in CAT]
last = max(r["ym"] for r in rows)
ly, lm = int(last[:4]), int(last[5:])
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
period = f"Jan–{months[lm-1]} {ly}"
prevp = f"Jan–{months[lm-1]} {ly-1}"

mon = collections.defaultdict(lambda: collections.defaultdict(float))     # country -> ym -> usd
cat = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0]))  # c -> cat -> [prev, cur]
for r in rows:
    c, ym, v = r["country"], r["ym"], float(r["exp_usd"])
    mon[c][ym] += v
    y, m = int(ym[:4]), int(ym[5:])
    if m <= lm and y in (ly, ly - 1):
        cat[c][CAT[r["hs"]]][0 if y == ly - 1 else 1] += v

def ytd(c, y): return sum(v for ym, v in mon[c].items() if int(ym[:4]) == y and int(ym[5:]) <= lm)
def full(c, y): return sum(v for ym, v in mon[c].items() if int(ym[:4]) == y)
def g(a, b): return None if not b else a / b - 1
def M(v): return f"${v/1e6:,.1f}M" if v < 1e9 else f"${v/1e9:,.2f}B"
def P(v): return "–" if v is None else f"{v*100:+.0f}%"

countries = sorted(mon, key=lambda c: -ytd(c, ly))
top = countries[:30]
tot_cur = sum(ytd(c, ly) for c in countries); tot_prev = sum(ytd(c, ly - 1) for c in countries)
fast = sorted([c for c in countries if ytd(c, ly) >= 10e6], key=lambda c: -(g(ytd(c, ly), ytd(c, ly - 1)) or -9))[:10]
updated = datetime.date.today().isoformat()

CSS = """
:root{--ink:#1f2a37;--muted:#667085;--line:#e4e7ec;--bg:#fbf8f6;--accent:#1f3a5f;--rose:#c9736c;--up:#0f7b4f;--down:#b42318}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}
header{background:var(--accent);color:#fff;padding:18px 0}header a{color:#fff;text-decoration:none;font-weight:700;letter-spacing:.3px}
.wrap{max-width:960px;margin:0 auto;padding:0 20px}h1{font-size:30px;line-height:1.2;margin:28px 0 8px}h2{font-size:20px;margin:32px 0 10px}
.lead{color:var(--muted);margin:0 0 18px}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:18px 0}
.kpi{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}.kpi b{display:block;font-size:24px}.kpi span{color:var(--muted);font-size:13px}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden;font-size:14.5px}
th,td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:right}th:first-child,td:first-child{text-align:left}th{background:#f2f4f7;font-weight:600}
td a{color:var(--accent);text-decoration:none}.up{color:var(--up)}.down{color:var(--down)}
.cta{background:#fff;border:1px solid var(--line);border-left:4px solid var(--rose);border-radius:10px;padding:16px 18px;margin:28px 0}
.cta a{display:inline-block;margin:8px 10px 0 0;padding:8px 14px;border-radius:8px;background:var(--accent);color:#fff;text-decoration:none;font-weight:600;font-size:14px}
.cta a.alt{background:#fff;color:var(--accent);border:1px solid var(--accent)}svg{width:100%;height:auto;background:#fff;border:1px solid var(--line);border-radius:10px}
.tool{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:18px 0}
.tool .row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:6px 0;border-bottom:1px solid #f2f4f7}
.tool label{font-size:14px}.tool input,.tool select{width:150px;padding:6px 8px;border:1px solid var(--line);border-radius:6px;font-size:14px;background:#fffbea}
.tool .out{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:14px}.tool .out div{background:var(--bg);border-radius:8px;padding:10px}
.tool .out span{display:block;font-size:12px;color:var(--muted)}.tool .out b{font-size:22px}.small{font-size:12.5px;color:var(--muted)}
.ft input{width:90px}.ft td,.ft th{text-align:left}pre.tpl{white-space:pre-wrap;background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px;font:14px/1.5 inherit}
.guides a{display:block;padding:8px 0;color:var(--accent);text-decoration:none;border-bottom:1px solid var(--line)}
footer{color:var(--muted);font-size:13px;margin:40px 0 30px;border-top:1px solid var(--line);padding-top:14px}
"""

def cls(v): return "" if v is None else ("up" if v >= 0 else "down")

def page(title, desc, body, path):
    canon = f"{BASE}/{path}" if path != "index.html" else f"{BASE}/"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<style>{CSS}</style></head><body><header><div class="wrap"><a href="{BASE}/">K-Beauty Export Radar</a></div></header>
<main class="wrap">{body}</main><footer class="wrap">Data: Korea Customs Service export statistics by item and country (HS 3303, 3304, 3305, 3307), through {months[lm-1]} {ly}.
Values in US dollars, not adjusted for inflation. Updated {updated}. Independent site, not affiliated with the Korea Customs Service.</footer></body></html>"""

ETSY_BY = {"US": "https://www.etsy.com/listing/4635936478/k-beauty-import-profit-calculator-us",
           "CA": "https://www.etsy.com/listing/4635935771/k-beauty-import-profit-calculator-canada",
           "AU": "https://www.etsy.com/listing/4635936251/k-beauty-import-profit-calculator"}

EXAMPLES = {
    "GB": '<p style="margin:10px 0 6px">Example: a Korean rice toner bought at <b>$4.20</b> and sold on Amazon UK for <b>£16.99</b> leaves only <b>£3.48 profit per unit</b> after shipping, VAT, marketplace fee, fulfilment and ads. Below <b>£11.90</b> you lose money.</p>',
    "US": '<p style="margin:10px 0 6px">Example: a Korean rice toner bought at <b>$4.20</b> and sold on Amazon US for <b>$18.99</b> leaves <b>$5.40 profit per unit</b> after shipping, the tariff on Korean goods, marketplace fee, FBA and ads. Below <b>$12.63</b> you lose money.</p>',
    "CA": '<p style="margin:10px 0 6px">Example: a Korean rice toner bought at <b>US$4.20</b> and sold on Amazon.ca for <b>C$25.99</b> leaves about <b>C$8 profit per unit</b> after shipping, exchange rate, marketplace fee, fulfilment and ads. Below <b>C$16.52</b> you lose money.</p>',
    "AU": '<p style="margin:10px 0 6px">Example: a Korean rice toner bought at <b>US$4.20</b> and sold on Amazon AU for <b>A$27.99</b> leaves <b>A$6.20 profit per unit</b> after shipping, GST, marketplace fee, fulfilment and ads. Below <b>A$19.82</b> you lose money.</p>',
}

GUM_BY = {"US": "https://gkstmdgjs.gumroad.com/l/lfwgyl",
          "CA": "https://gkstmdgjs.gumroad.com/l/jswzw",
          "AU": "https://gkstmdgjs.gumroad.com/l/phuftt"}
GUM_BUNDLE = "https://gkstmdgjs.gumroad.com/l/upnnn"

def cta(country=None):
    etsy = ETSY_BY.get(country, ETSY if country else "https://www.etsy.com/listing/4636625047/k-beauty-import-profit-calculator-bundle")
    gum = GUM_BY.get(country, GUMROAD if country else GUM_BUNDLE)
    name = EN.get(country, country) if country else None
    hook = (f"Demand for K-beauty in {name} is clear. The real question: would <i>you</i> make money selling it?"
            if name else "Demand is the easy part. The real question: would <i>you</i> make money selling it?")
    return f"""<div class="cta"><b>{hook}</b>
{EXAMPLES.get(country, EXAMPLES["GB"])}
<p style="margin:0 0 4px">The <b>K-Beauty Import Profit Planner</b> spreadsheet runs this for your own products:</p>
<ul style="margin:4px 0 6px 18px;padding:0">
<li>Profit, margin, ROI and break-even price for up to 20 products, with VAT, duty, FX and fees for your market</li>
<li>Order planner: compare supplier MOQ tiers, cash needed and months of stock</li>
<li>Cosmetics compliance checklist for your market, with official links</li></ul>
<a href="{etsy}" rel="nofollow">Get the planner on Etsy</a><a class="alt" href="{gum}" rel="nofollow">Get it on Gumroad</a>
<div style="color:var(--muted);font-size:13px;margin-top:8px">Editions for the US, Canada, Australia and UK &amp; EU. Excel and Google Sheets. Instant download.</div></div>"""

def chart(c):
    ys = sorted(mon[c])[-24:]
    vals = [mon[c][y] for y in ys]
    W, H, pl, pb, pt = 900, 300, 60, 40, 20
    mx = max(vals) or 1
    bw = (W - pl - 20) / len(vals)
    bars, labels = [], []
    for i, (y, v) in enumerate(zip(ys, vals)):
        h = (H - pb - pt) * v / mx
        x = pl + i * bw
        fill = "#1f3a5f" if y.startswith(str(ly)) else "#9fb3c8"
        bars.append(f'<rect x="{x+2:.1f}" y="{H-pb-h:.1f}" width="{bw-4:.1f}" height="{h:.1f}" fill="{fill}"><title>{y}: {M(v)}</title></rect>')
        if y.endswith("-01") or i == 0 or i == len(ys) - 1:
            labels.append(f'<text x="{x+bw/2:.1f}" y="{H-pb+18}" font-size="12" text-anchor="middle" fill="#667085">{months[int(y[5:])-1]} {y[2:4]}</text>')
    grid = "".join(f'<line x1="{pl}" x2="{W-20}" y1="{H-pb-(H-pb-pt)*f:.1f}" y2="{H-pb-(H-pb-pt)*f:.1f}" stroke="#eef0f3"/>'
                   f'<text x="{pl-8}" y="{H-pb-(H-pb-pt)*f+4:.1f}" font-size="12" text-anchor="end" fill="#667085">{M(mx*f)}</text>' for f in (0.5, 1.0))
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Monthly exports to {EN.get(c,c)}">{grid}{"".join(bars)}{"".join(labels)}</svg>'

PRODUCTS = {
    "margin": ("Beauty Seller Marketplace Fee & Margin Calculator", "Compare profit per product on Amazon, TikTok Shop, Etsy, Shopify and wholesale for up to 30 products, with a price finder for your target margin.",
               "https://www.etsy.com/listing/4636752475/amazon-tiktok-shop-etsy-fee-margin", "https://gkstmdgjs.gumroad.com/l/atzyvr"),
    "kit": ("Korean Supplier Outreach Kit", "7 bilingual English + Korean email templates (quote, samples, documents, negotiation, order, follow-up), a supplier comparison sheet and a document checklist.",
            "https://www.etsy.com/listing/4636627264/korean-supplier-email-templates-k-beauty", "https://gkstmdgjs.gumroad.com/l/xiyymx"),
    "tracker": ("Inventory & Expiry Tracker for Skincare Sellers", "Batch and lot tracking, expiry and PAO flags, reorder points and stock value in one spreadsheet.",
                "https://www.etsy.com/listing/4636625935/inventory-and-expiry-tracker-for", "https://gkstmdgjs.gumroad.com/l/wwqyk"),
}
def product_cta(key):
    name, blurb, etsy, gum = PRODUCTS[key]
    return f"""<div class="cta"><b>{name}</b><p style="margin:8px 0 4px">{blurb}</p>
<a href="{etsy}" rel="nofollow">Get it on Etsy</a><a class="alt" href="{gum}" rel="nofollow">Get it on Gumroad</a>
<div style="color:var(--muted);font-size:13px;margin-top:8px">Excel and Google Sheets. Instant download.</div></div>"""

os.makedirs(OUT, exist_ok=True)
slug = lambda c: EN.get(c, c).lower().replace(" ", "-") + ".html"

# country pages
for c in top:
    name = EN.get(c, c)
    cur, prev = ytd(c, ly), ytd(c, ly - 1)
    gr = g(cur, prev)
    rank = countries.index(c) + 1
    share = cur / tot_cur
    crow = sorted(cat[c].items(), key=lambda kv: -kv[1][1])
    trs = "".join(f"<tr><td>{k}</td><td>{M(a)}</td><td>{M(b)}</td><td class='{cls(g(b,a))}'>{P(g(b,a))}</td><td>{(b/cur*100 if cur else 0):.0f}%</td></tr>" for k, (a, b) in crow if a or b)
    fastest = max(((k, g(b, a)) for k, (a, b) in crow if a >= 1e6), key=lambda kv: kv[1] or -9, default=(None, None))
    lead = (f"South Korea exported {M(cur)} of cosmetics to {name} in {period}, "
            f"{'up' if (gr or 0) >= 0 else 'down'} {abs((gr or 0)*100):.0f}% on {prevp}. "
            f"{name} is the #{rank} market for Korean cosmetics this year ({share*100:.1f}% of exports).")
    if fastest[0]:
        lead += f" The fastest-growing category is {fastest[0].lower()} ({P(fastest[1])})."
    body = f"""<h1>Korean cosmetics exports to {name} ({ly})</h1><p class="lead">{lead}</p>
<div class="kpis"><div class="kpi"><b>{M(cur)}</b><span>{period}</span></div><div class="kpi"><b class="{cls(gr)}">{P(gr)}</b><span>vs {prevp}</span></div>
<div class="kpi"><b>#{rank}</b><span>market for K-beauty exports</span></div><div class="kpi"><b>{M(full(c, ly-1))}</b><span>full year {ly-1}</span></div></div>
<h2>Monthly exports, last 24 months</h2>{chart(c)}
<h2>By category</h2><table><tr><th>Category</th><th>{prevp}</th><th>{period}</th><th>Growth</th><th>Share</th></tr>{trs}</table>
{cta(c) if c in UKEU or c in ETSY_BY else cta()}
<p><a href="{BASE}/">← All markets</a></p>"""
    open(os.path.join(OUT, slug(c)), "w").write(page(
        f"Korean Cosmetics Exports to {name} {ly} — K-Beauty Trade Data",
        f"South Korea exported {M(cur)} of cosmetics to {name} in {period} ({P(gr)} year on year). Monthly data and category breakdown from Korea Customs Service.",
        body, slug(c)))

# guides & tools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guides import GUIDES
for gd in GUIDES:
    k = gd["cta"]
    c_html = product_cta(k) if k in PRODUCTS else cta({"planner": None, "US": "US", "UK": "GB", "CA": "CA", "AU": "AU"}[k])
    body_g = f'<h1>{gd["h1"]}</h1><p class="lead">{gd["lead"]}</p>{gd["body"]}{c_html}<p><a href="{BASE}/">← K-Beauty Export Radar</a></p>'
    open(os.path.join(OUT, gd["slug"]), "w").write(page(gd["title"], gd["desc"], body_g, gd["slug"]))
guides_html = '<h2>Free tools & guides for K-beauty sellers</h2><div class="guides">' + "".join(
    f'<a href="{gd["slug"]}">{gd["h1"]}</a>' for gd in GUIDES) + "</div>"

# index
rows_html = "".join(
    f"<tr><td>{i+1}</td><td><a href='{slug(c)}'>{EN.get(c,c)}</a></td><td>{M(ytd(c, ly-1))}</td><td>{M(ytd(c, ly))}</td>"
    f"<td class='{cls(g(ytd(c,ly),ytd(c,ly-1)))}'>{P(g(ytd(c,ly),ytd(c,ly-1)))}</td></tr>" for i, c in enumerate(top))
fast_html = "".join(f"<tr><td><a href='{slug(c)}'>{EN.get(c,c)}</a></td><td>{M(ytd(c, ly))}</td><td class='up'>{P(g(ytd(c,ly),ytd(c,ly-1)))}</td></tr>"
                    for c in fast if c in top)
allcat = collections.defaultdict(lambda: [0.0, 0.0])
for c in countries:
    for k, (a, b) in cat[c].items(): allcat[k][0] += a; allcat[k][1] += b
cat_html = "".join(f"<tr><td>{k}</td><td>{M(b)}</td><td class='{cls(g(b,a))}'>{P(g(b,a))}</td><td>{b/tot_cur*100:.0f}%</td></tr>"
                   for k, (a, b) in sorted(allcat.items(), key=lambda kv: -kv[1][1]))
gt = g(tot_cur, tot_prev)
body = f"""<h1>Where Korean cosmetics are selling: {period}</h1>
<p class="lead">South Korea exported {M(tot_cur)} of cosmetics to the {len(countries)} markets tracked here in {period}, {P(gt)} on {prevp}. Updated monthly from Korea Customs Service data.</p>
<div class="kpis"><div class="kpi"><b>{M(tot_cur)}</b><span>{period}, {len(countries)} markets</span></div><div class="kpi"><b class="{cls(gt)}">{P(gt)}</b><span>vs {prevp}</span></div>
<div class="kpi"><b>{EN.get(fast[0],fast[0])}</b><span>fastest growth ({P(g(ytd(fast[0],ly),ytd(fast[0],ly-1)))})</span></div></div>
{guides_html}
<h2>Fastest-growing markets</h2><p class="lead">Markets with at least $10M of exports this year.</p>
<table><tr><th>Market</th><th>{period}</th><th>Growth</th></tr>{fast_html}</table>
<h2>Top 30 markets</h2><table><tr><th>#</th><th>Market</th><th>{prevp}</th><th>{period}</th><th>Growth</th></tr>{rows_html}</table>
<h2>By category, all markets</h2><table><tr><th>Category</th><th>{period}</th><th>Growth</th><th>Share</th></tr>{cat_html}</table>
{cta()}"""
open(os.path.join(OUT, "index.html"), "w").write(page(
    f"K-Beauty Export Radar — Korean Cosmetics Exports by Country ({ly})",
    f"Korean cosmetics exports by country and category, {period}: {M(tot_cur)} ({P(gt)}). Monthly data from Korea Customs Service.",
    body, "index.html"))

urls = [f"{BASE}/"] + [f"{BASE}/{gd['slug']}" for gd in GUIDES] + [f"{BASE}/{slug(c)}" for c in top]
open(os.path.join(OUT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
    "".join(f"<url><loc>{u}</loc><lastmod>{updated}</lastmod></url>" for u in urls) + "</urlset>")
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")
import shutil, glob
for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "*")):
    shutil.copy(f, OUT)
print("built", len(top) + 1, "pages; data through", last)
