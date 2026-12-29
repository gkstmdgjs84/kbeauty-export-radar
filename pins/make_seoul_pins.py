"""Adds pins for the Seoul K-Beauty Shopping Guide (Etsy 4648216763) to pins/queue.json.
Facts come from the listing's own 'What's inside' list. Run: python3 pins/make_seoul_pins.py"""
import json, pathlib
from playwright.sync_api import sync_playwright

LINK = "https://www.etsy.com/listing/4648216763"
NAVY = "#1f3a5f"; PINK = "#e39a93"
CSS = f"""*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1000px;height:1500px;background:linear-gradient(160deg,#fbf4f1 0%,#f3dcd6 100%);font-family:'Noto Sans CJK KR',sans-serif;color:#333;position:relative}}
h1{{font-family:'Liberation Serif',serif;font-weight:700;color:{NAVY};font-size:96px;line-height:1.0;padding:80px 62px 0;letter-spacing:-1px}}
.sub{{font-size:34px;line-height:1.4;color:#555;padding:36px 62px 0}}
.wrap{{padding:44px 62px 0}}
.card{{background:#fffaf8;border-radius:18px;box-shadow:0 10px 30px rgba(31,58,95,.12);padding:28px 32px;margin-bottom:22px;border-left:8px solid {PINK}}}
.card b{{display:block;color:{NAVY};font-size:38px;font-weight:700}}
.card i{{display:block;font-style:italic;color:{PINK};font-size:22px;margin-top:2px}}
.card span{{display:block;font-size:28px;color:#444;margin-top:4px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}.grid .card{{margin:0}}
.pills{{position:absolute;left:62px;bottom:68px;display:flex;gap:20px}}
.pills div{{font-weight:700;font-size:34px;padding:12px 30px;border-radius:40px;color:#fff;background:{NAVY}}}
.pills div+div{{background:{PINK}}}"""

def card(b, i="", s=""):
    return f"<div class=card><b>{b}</b>{f'<i>{i}</i>' if i else ''}{f'<span>{s}</span>' if s else ''}</div>"

def page(h1, sub, cards, pills, grid=False):
    c = "".join(card(*x) for x in cards)
    p = "".join(f"<div>{x}</div>" for x in pills)
    return f"<h1>{h1}</h1><div class=sub>{sub}</div><div class=wrap><div class={'grid' if grid else 'list'}>{c}</div></div><div class=pills>{p}</div>"

PINS = [
 ("seoul_labels", page("Read Korean skincare labels", "The words you'll see on every box, with what they mean.",
   [("수분", "su-bun", "Moisture / hydrating"), ("진정", "jin-jeong", "Soothing"), ("미백", "mi-baek", "Brightening"),
    ("주름개선", "ju-reum gae-seon", "Wrinkle care"), ("자외선 차단", "ja-oe-seon cha-dan", "UV protection"),
    ("민감성", "min-gam-seong", "For sensitive skin")], ["18 label words", "Printable PDF"], grid=True),
  "How to Read Korean Skincare Labels: Words to Know Before You Shop in Seoul",
  "Shopping for skincare in Korea? Learn the Korean words printed on every box: moisture, soothing, brightening, wrinkle care, UV protection and more. Part of a printable Seoul K-beauty shopping guide made by a Seoul local."),
 ("seoul_store_tips", page("How Korean beauty stores work", "A local's quick guide before you walk in.",
   [("Try the testers", "", "Testers sit right on the shelf. Try before you buy."), ("Look for 1+1 deals", "", "Bundle deals are everywhere. Check the shelf tags."),
    ("Know the sections", "", "Skincare, makeup, masks, sun care: plan your route."), ("Bring a list", "", "Shopping lists by skin type keep you on budget.")],
   ["Seoul shopping guide", "Made by a Seoul local"]),
  "How Korean Beauty Stores Work: Testers, 1+1 Deals and a Shopping Plan for Seoul",
  "First time in a Korean beauty chain store? How testers, 1+1 deals and store sections work, plus shopping lists by skin type. From a printable Seoul K-beauty shopping guide made by a Seoul local."),
 ("seoul_tax_refund", page("Tax refund in Korea, step by step", "At the counter or at the airport: what to do.",
   [("Bring your passport", "", "You'll need it at the counter to shop tax-free."), ("택스 리펀 돼요?", "Taekseu ripeon dwaeyo?", "Can I get a tax refund here?"),
    ("Instant refund at the counter", "", "Many stores take the tax off on the spot."), ("Or claim at the airport", "", "Keep your receipts and claim before you fly home.")],
   ["Tax refund guide", "Printable PDF"]),
  "Korea Tax Refund for Beauty Shopping: Instant Refund vs Airport, Step by Step",
  "Buying skincare in Seoul? How the Korean tax refund works when you shop: bring your passport, ask for an instant refund at the counter, or claim at the airport. From a printable Seoul K-beauty shopping guide."),
 ("seoul_areas", page("Where to shop K&#8209;beauty in Seoul", "Four areas with big beauty stores, with subway exits in the guide.",
   [("Myeongdong", "명동", "Classic shopping street, packed with beauty stores"), ("Seongsu", "성수", "Trendy pop-ups and concept stores"),
    ("Gangnam", "강남", "Big stores near Gangnam Station"), ("Hongdae", "홍대", "Lively student area, great for an evening")],
   ["4 areas", "Subway exits"], grid=True),
  "Where to Shop K-Beauty in Seoul: Myeongdong, Seongsu, Gangnam and Hongdae",
  "Planning a skincare shopping day in Seoul? Four areas with big beauty stores, Myeongdong, Seongsu, Gangnam and Hongdae, with subway exits in a printable Seoul K-beauty shopping guide made by a Seoul local."),
 ("seoul_sale_calendar", page("Time your Seoul trip for the big beauty sales", "Korea's beauty chains run big chain-wide sale weeks.",
   [("Sale calendar", "", "When the big sale weeks usually happen"), ("Budget planner in won", "", "Plan your haul and keep a running total"),
    ("Shopping list", "", "Know what you want before the crowds"), ("Pre-trip checklist", "", "Packing, customs and the last checks")],
   ["Sale calendar", "Budget in won"]),
  "Korea Beauty Sale Calendar: Plan Your Seoul Skincare Haul Around the Big Sales",
  "Going to Korea for skincare? See when the big chain-wide beauty sale weeks usually happen, then plan your haul with a budget planner in won and a shopping list. Printable Seoul K-beauty shopping guide."),
]

root = pathlib.Path(__file__).parent; qd = root / "queue"; qf = root / "queue.json"
q = json.loads(qf.read_text())
nid = max(e["id"] for e in q) + 1
have = {e["image"] for e in q}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1000, "height": 1500})
    for name, body, title, desc in PINS:
        if any(name in h for h in have):
            continue
        assert len(title) <= 100 and len(desc) <= 500, title
        fn = f"{nid:02d}_{name}.jpg"
        pg.set_content(f"<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body>{body}</body></html>")
        pg.screenshot(path=str(qd / fn), type="jpeg", quality=88)
        q.append(dict(id=nid, image=f"pins/queue/{fn}", title=title, description=desc, link=LINK, posted=None))
        nid += 1
    b.close()
qf.write_text(json.dumps(q, indent=2, ensure_ascii=False) + "\n")
print("queue size", len(q))
