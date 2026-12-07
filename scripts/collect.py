"""Collect Korean cosmetics exports (HS 33xx, 3304 6-digit) by country and month
from the Korea Customs Service open API (data.go.kr 15100475)."""
import csv, json, os, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

KEY = os.environ["KCS_KEY"]
URL = "https://apis.data.go.kr/1220000/nitemtrade/getNitemtradeList"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "raw")
os.makedirs(OUT, exist_ok=True)

COUNTRIES = ("US CN JP HK VN RU TW TH GB PL AE CA MY SG ID PH AU KZ KG DE FR NL ES IT "
             "SA MX BR IN MN UZ TR IL NZ CL PE CO AR EG ZA NG KW QA OM BH CZ HU RO SE "
             "DK NO FI BE AT CH IE PT GR UA KH MM LA BD PK").split()
import datetime
THIS_YEAR = datetime.date.today().year
YEARS = list(range(2023, THIS_YEAR + 1))
# the current and previous year are revised monthly, so always re-fetch them
REFRESH = {THIS_YEAR, THIS_YEAR - 1}
HS = ["33", "3304"]


def fetch(cnty, year, hs):
    path = os.path.join(OUT, f"{cnty}_{year}_{hs}.json")
    if os.path.exists(path) and year not in REFRESH:
        return json.load(open(path))
    end = 12
    q = urllib.parse.urlencode({"serviceKey": KEY, "strtYymm": f"{year}01",
                                "endYymm": f"{year}{end:02d}", "hsSgn": hs, "cntyCd": cnty})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(f"{URL}?{q}", timeout=30) as r:
                root = ET.fromstring(r.read())
            code = root.findtext(".//resultCode")
            if code != "00":
                raise RuntimeError(root.findtext(".//resultMsg"))
            rows = [{c.tag: c.text for c in it} for it in root.findall(".//item")]
            json.dump(rows, open(path, "w"), ensure_ascii=False)
            return rows
        except Exception as e:
            print("retry", cnty, year, hs, e, file=sys.stderr)
            time.sleep(2 * (attempt + 1))
    # fall back to the cached copy if the API is down
    return json.load(open(path)) if os.path.exists(path) else None


def main():
    out = []
    for c in COUNTRIES:
        for y in YEARS:
            for hs in HS:
                rows = fetch(c, y, hs)
                if rows is None:
                    print("FAILED", c, y, hs, file=sys.stderr)
                    continue
                for r in rows:
                    if r.get("year") in (None, "총계") or r.get("hsCd") in (None, "-"):
                        continue
                    if hs == "33" and r["hsCd"] == "3304":
                        continue  # take 3304 at 6-digit from the other call
                    out.append({"country": c, "country_kr": r["statCdCntnKor1"],
                                "ym": r["year"].replace(".", "-"), "hs": r["hsCd"],
                                "item_kr": r["statKor"], "exp_usd": int(r["expDlr"] or 0),
                                "exp_kg": int(r["expWgt"] or 0)})
                time.sleep(0.15)
        print("done", c, file=sys.stderr)
    with open(os.path.join(ROOT, "exports.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    print("rows", len(out))


if __name__ == "__main__":
    main()
