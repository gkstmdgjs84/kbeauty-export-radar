"""Builds the daily Pinterest pin queue: pins/queue/NN_name.jpg + pins/queue.json.
Each pin's facts come from the site's guide pages or the product files."""
import json, subprocess, pathlib

NAVY = "#1f3a5f"; PINK = "#e8a8a0"; BG = "#f5f0ee"
CSS = f"""*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1000px;height:1500px;font-family:Arial,Helvetica,sans-serif;background:{BG};color:#222}}
.top{{background:{NAVY};height:520px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:0 70px}}
.top h1{{color:#fff;font-size:64px;line-height:1.25;font-weight:700}}
.top p{{color:{PINK};font-size:36px;margin-top:24px}}
.band{{background:{NAVY};margin:50px 60px 0;padding:26px 0;text-align:center}}
.band b{{display:block;color:#fff;font-size:34px}}
.band i{{display:block;color:{PINK};font-size:34px;font-style:normal;font-weight:700;margin-top:6px}}
.pill{{display:table;margin:24px auto 0;background:{PINK};color:{NAVY};font-weight:700;font-size:26px;padding:10px 24px;border-radius:30px}}
h2{{color:{NAVY};text-align:center;font-size:56px;line-height:1.18;margin-top:32px;padding:0 60px}}
.card{{background:#fff;border:2px solid #e4dedc;border-radius:16px;margin:36px 84px 0;padding:22px 30px}}
.card .t{{text-align:center;color:{NAVY};font-weight:700;font-size:24px}}
.cols{{display:flex;margin-top:20px}}.cols div{{flex:1;text-align:center;border-left:2px solid #eee}}.cols div:first-child{{border:0}}
.cols span{{display:block;color:#666;font-size:22px}}.cols strong{{display:block;font-size:46px;margin-top:10px}}
.note{{text-align:center;color:#666;font-size:19px;margin-top:16px}}
.li{{font-size:25px;line-height:1.3;margin:13px 0;padding-left:40px;position:relative}}
.li:before{{content:"";position:absolute;left:4px;top:8px;width:18px;height:18px;border-radius:50%;background:{PINK}}}
.foot{{text-align:center;font-size:27px;margin-top:40px}}.foot2{{text-align:center;font-size:20px;color:#666;margin-top:12px}}"""

SITE = "https://gkstmdgjs84.github.io/kbeauty-export-radar/"
ETSY = "https://www.etsy.com/listing/"

def facts(top, sub, band2, pill, h2, items, foot):
    lis = "".join(f"<div class=li>{x}</div>" for x in items)
    return (f"<div class=top><h1>{top}</h1><p>{sub}</p></div><div class=band><b>K-BEAUTY SELLER TOOLS</b><i>{band2}</i></div>"
            f"<div class=pill>{pill}</div><h2>{h2}</h2><div class=card>{lis}</div>"
            f"<div class=foot>{foot}</div><div class=foot2>Made in Seoul for K-beauty sellers worldwide</div>")

def edition(top, sub, ed, cur, price, profit, be, tax):
    return (f"<div class=top><h1>{top}</h1><p>{sub}</p></div><div class=band><b>K-BEAUTY IMPORT</b><i>PROFIT PLANNER</i></div>"
            f"<div class=pill>{ed}</div><h2>Know your profit<br>before you order.</h2>"
            f"<div class=card><div class=t>Example: Korean rice toner</div><div class=cols>"
            f"<div><span>Sells at</span><strong>{cur}{price}</strong></div>"
            f"<div><span>Profit / unit</span><strong style='color:#1c7a4a'>{cur}{profit}</strong></div>"
            f"<div><span>Break-even</span><strong style='color:#b0281e'>{cur}{be}</strong></div></div>"
            f"<div class=note>after duty, {tax}, marketplace fee, fulfilment &amp; ads</div></div>"
            f"<div class=foot>Excel &nbsp;·&nbsp; Google Sheets &nbsp;·&nbsp; Instant download</div>"
            f"<div class=foot2>Landed cost · Margin · Break-even · MOQ planner · Compliance checklist</div>")

Q = [
 ("us_tariff", facts("US tariff on Korean cosmetics: the 3 layers", "December 2026 · free guide", "FREE GUIDE", "NO SIGN-UP",
   "Price for the tariff<br>before you order.",
   ["Regular duty: often 0% under KORUS with an origin statement", "Plus an additional tariff on Korean goods (reported 10–12.5%)",
    "No $800 de minimis for commercial shipments", "Run your margin at 0%, 12.5% and 15%"], "Read the free guide"),
  "US Tariff on Korean Cosmetics in 2026: What K-Beauty Importers Pay",
  "Free guide: how US duty works on Korean skincare in 2026 — KORUS, the additional tariff on Korean goods, the end of de minimis for commercial shipments, and why you should price at more than one tariff rate.",
  SITE + "us-tariff-korean-cosmetics.html"),
 ("supplier_email", facts("Free email template for Korean skincare suppliers", "English + Korean, copy and paste", "FREE TEMPLATE", "ENGLISH + KOREAN",
   "Get replies from<br>Korean brands.",
   ["Short, numbered questions in both languages", "Ask about wholesale, MOQ and price list", "Korean office hours: 9:00–18:00 KST, Mon–Fri",
    "Follow up after 5–7 business days"], "Copy the free template"),
  "Free Email Template to Contact Korean Skincare Suppliers (English + Korean)",
  "A free bilingual first-contact email for Korean skincare brands and wholesalers: ask about wholesale, MOQ, price list and lead time. Plus tips on Korean office hours and follow-ups.",
  SITE + "korean-supplier-email-template.html"),
 ("mocra", facts("Selling Korean skincare in the US? MoCRA checklist", "FDA rules in plain English", "FREE GUIDE", "US · FDA",
   "Six things to check<br>before you sell.",
   ["Facility registration & product listing (small-business exemption)", "Safety substantiation for every product",
    "Serious adverse events reported within 15 business days", "English labelling", "SPF sunscreens are drugs in the US"], "Read the free checklist"),
  "FDA MoCRA Checklist for Selling Korean Skincare in the US",
  "Free plain-English MoCRA checklist for K-beauty importers and resellers: facility registration and product listing, safety substantiation, adverse event reporting, English labels and why SPF products are drugs in the US.",
  SITE + "fda-mocra-korean-skincare.html"),
 ("margin_amazon", facts("Amazon Beauty fee: 8% or 15%? Your price decides", "Compare Amazon · TikTok Shop · Etsy · Shopify", "MARGIN CALCULATOR", "SPREADSHEET",
   "Find the channel that<br>pays you most.",
   ["Amazon Beauty: 8% up to $10, 15% above", "TikTok Shop: creator commission often costs more than the fee",
    "Etsy: about 10% in fees, plus Offsite Ads on some sales", "Price Finder: the price you need for your target margin"], "Excel · Google Sheets · Instant download"),
  "Amazon vs TikTok Shop vs Etsy vs Shopify Margin Calculator for Beauty Sellers",
  "Spreadsheet that compares your profit per unit on Amazon, TikTok Shop, Etsy, Shopify and wholesale, and finds the price you need for your target margin. Excel and Google Sheets.",
  ETSY + "4636752475"),
 ("uk_eu", facts("Selling Korean cosmetics in the UK or EU? The checklist", "Responsible Person · notification · labels", "FREE GUIDE", "UK + EU",
   "What you need<br>before the first sale.",
   ["A UK or EU Responsible Person", "Safety assessment and Product Information File", "SCPN (GB) or CPNP (EU) notification",
    "Labels with INCI, batch and PAO", "Origin statement for the 0% FTA rate"], "Read the free checklist"),
  "UK & EU Cosmetics Import Checklist for Korean Skincare Sellers",
  "Free checklist for selling Korean cosmetics in Great Britain and the EU: Responsible Person, safety assessment, SCPN and CPNP notification, labelling and the 0% FTA rate.",
  SITE + "uk-eu-cosmetics-import-checklist.html"),
 ("bundle", facts("Selling K-beauty in more than one country?", "US · Canada · Australia · UK & EU", "PROFIT CALCULATOR BUNDLE", "4 EDITIONS",
   "One planner<br>per market.",
   ["Duty, VAT or GST set up for each market", "Landed cost, profit and break-even per product", "Supplier MOQ order planner",
    "Compliance checklist for each country"], "Excel · Google Sheets · Instant download"),
  "K-Beauty Profit Calculator Bundle: US, Canada, Australia, UK & EU Editions",
  "All four K-beauty import profit planners in one bundle: landed cost, profit per unit, break-even, MOQ planning and a compliance checklist for the US, Canada, Australia and the UK & EU.",
  ETSY + "4636625047"),
 ("canada", facts("Selling Korean skincare in Canada? The checklist", "Health Canada · labels · CKFTA", "FREE GUIDE", "CANADA",
   "Steps before and after<br>your first sale.",
   ["Cosmetic Notification Form within 10 days of first sale", "Check ingredients against the Hotlist", "Bilingual English + French labels",
    "SPF products need a DIN or NPN", "CKFTA: usually duty-free with an origin statement"], "Read the free guide"),
  "Selling Korean Skincare in Canada: Health Canada Notification & Labelling",
  "Free guide for selling K-beauty in Canada: the Cosmetic Notification Form, the Ingredient Hotlist, bilingual labels, sunscreen licensing and duty-free entry under CKFTA.",
  SITE + "health-canada-cosmetic-notification.html"),
 ("tracker", facts("Stop running out of bestsellers", "And stop holding expired stock", "INVENTORY & EXPIRY TRACKER", "SPREADSHEET",
   "Know what to reorder<br>and what to clear.",
   ["Batch and lot tracking", "Nearest expiry date for every product", "Reorder point and days of cover", "Dashboard of what needs action now"],
   "Excel · Google Sheets · Instant download"),
  "Cosmetics Inventory & Expiry Tracker Spreadsheet for Skincare Sellers",
  "Spreadsheet for small skincare and K-beauty sellers: batch and lot tracking, nearest expiry per product, reorder point, days of cover and a dashboard of what needs action.",
  ETSY + "4636625935"),
 ("landed_formula", facts("What does one unit really cost you?", "Free landed cost calculator", "FREE CALCULATOR", "NO SIGN-UP",
   "Landed cost,<br>in one line.",
   ["(Supplier price + freight) × exchange rate × (1 + duty)", "Net price = shelf price ÷ (1 + VAT/GST)",
    "Profit = net price − fees − fulfilment − ads − landed cost", "Works for US, UK, EU, Canada and Australia"], "Try the free calculator"),
  "How to Calculate Landed Cost for Korean Skincare Imports (Free Calculator)",
  "The landed cost formula for K-beauty importers, with a free online calculator: supplier price, freight, exchange rate, duty, VAT or GST, marketplace fees and break-even price.",
  SITE + "landed-cost-calculator.html"),
 ("uk_edition", edition("Selling Korean skincare in the UK? VAT takes 1/6 of your price", "VAT · fees · fulfilment · break-even",
   "UK &amp; EU EDITION", "£", "16.99", "3.48", "11.90", "VAT"),
  "K-Beauty Import Profit Calculator for UK & EU Sellers: VAT, Fees & Break-even",
  "Selling Korean skincare in the UK or EU? This planner shows your landed cost, profit per unit and break-even price after VAT, marketplace fees, fulfilment and ads. Excel and Google Sheets.",
  ETSY + "4634401959"),
 ("australia", facts("Importing Korean skincare into Australia?", "AICIS · TGA · labels · KAFTA", "FREE GUIDE", "AUSTRALIA",
   "Three regulators<br>to know.",
   ["Register with AICIS before importing", "SPF and therapeutic products go through the TGA",
    "Full ingredient list on the pack (ACCC standard)", "KAFTA: usually duty-free with an origin declaration"], "Read the free guide"),
  "Importing Korean Skincare into Australia: AICIS, TGA and Labelling",
  "Free guide for importing K-beauty into Australia: AICIS importer registration, TGA rules for sunscreens, the ingredient labelling standard and duty-free entry under KAFTA.",
  SITE + "australia-aicis-cosmetics-import.html"),
 ("tiktok_fee", facts("TikTok Shop vs Amazon for beauty: who pays more?", "Free fee calculator", "FREE CALCULATOR", "NO SIGN-UP",
   "Compare four channels<br>side by side.",
   ["Amazon Beauty: 8% up to $10, 15% above", "TikTok Shop: 8% plus creator commission", "Etsy: transaction + processing fees",
    "Shopify: card processing only"], "Try the free calculator"),
  "TikTok Shop vs Amazon vs Etsy Fees for Beauty Sellers (Free Calculator)",
  "Free calculator comparing what beauty sellers keep per unit on Amazon, TikTok Shop, Etsy and Shopify after fees, creator commission, fulfilment and ads.",
  SITE + "amazon-tiktok-etsy-fee-calculator.html"),
 ("us_edition", edition("Tariff changed? Re-check your K-beauty margin", "Landed cost · tariff · fees · break-even",
   "US EDITION", "$", "18.99", "5.40", "12.63", "tariff"),
  "Korean Skincare Import Profit Calculator (US): Tariff, Fees & Break-even",
  "Selling Korean skincare in the US? Change the tariff rate and see your landed cost, profit per unit and break-even price update. Includes an MOQ planner and compliance checklist.",
  ETSY + "4635936478"),
 ("kit", facts("Korean suppliers not replying?", "Write the way Korean export teams expect", "SUPPLIER OUTREACH KIT", "ENGLISH + KOREAN",
   "Seven emails,<br>ready to send.",
   ["Bilingual English + Korean templates", "Price quote, sample and document requests", "Supplier comparison sheet with scoring",
    "Korean B2B glossary"], "PDF + Excel · Instant download"),
  "Korean Skincare Supplier Email Templates (English + Korean) & Comparison Sheet",
  "Seven bilingual email templates for contacting Korean skincare suppliers: price quotes, samples and documents, plus a supplier comparison sheet and a Korean B2B glossary.",
  ETSY + "4636627264"),
]

root = pathlib.Path(__file__).parent; qd = root / "queue"; qd.mkdir(exist_ok=True); tmp = pathlib.Path("/tmp/pinq"); tmp.mkdir(exist_ok=True)
out = []
for i, (name, body, title, desc, link) in enumerate(Q, 1):
    fn = f"{i:02d}_{name}.jpg"; h = tmp / f"{name}.html"; png = tmp / f"{name}.png"
    h.write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body>{body}</body></html>")
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--window-size=1000,1500",
                    f"--screenshot={png}", h.as_uri()], check=True, capture_output=True)
    subprocess.run(["convert", str(png), "-quality", "88", str(qd / fn)], check=True)
    assert len(title) <= 100, title
    out.append(dict(id=i, image=f"pins/queue/{fn}", title=title, description=desc, link=link, posted=None))
(root / "queue.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(len(out), "pins")
