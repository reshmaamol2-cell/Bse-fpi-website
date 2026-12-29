import requests, pandas as pd, os, json, re, math
from io import StringIO

HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", "Accept-Language": "en-US,en;q=0.9"}

FPI = ["GOLDMAN SACHS","MORGAN STANLEY","BLACKROCK","VANGUARD","FIDELITY","VALIANT","JPMORGAN","JP MORGAN","CITIGROUP","HSBC","UBS","NOMURA","SOCIETE GENERALE","BNP PARIBAS","BARCLAYS","DEUTSCHE BANK","ABU DHABI","NORGES","CALIFORNIA PUBLIC","GOVERNMENT OF SINGAPORE","MONETARY AUTHORITY OF SINGAPORE","KUWAIT INVESTMENT","QATAR INVESTMENT","CANADA PENSION","OTTAWA","ALLSPRING","DIMENSIONAL","T. ROWE","WELLINGTON","CAPITAL WORLD","CAPITAL INTERNATIONAL","AMUNDI","SCHRODER","ABERDEEN","INVESCO","FRANKLIN","TEMPLETON","MATTHEWS","POLAR CAPITAL","HDFC INTERNATIONAL","ICICI PRUDENTIAL INTERNATIONAL"]

def num(v):
    try:
        n = float(str(v).replace(",", "").strip())
        return n if math.isfinite(n) else 0
    except Exception:
        return 0

session = requests.Session()
session.headers.update(HEAD)
try:
    session.get("https://www.nseindia.com", timeout=20)
except Exception as e:
    print("home", e)

cache = {}
def total_shares(symbol):
    if symbol in cache:
        return cache[symbol]
    total = 0
    try:
        r = session.get("https://www.nseindia.com/api/quote-equity", params={"symbol": symbol}, timeout=20)
        print("quote", symbol, r.status_code)
        data = r.json()
        total = int(num(data.get("securityInfo", {}).get("issuedSize")))
    except Exception as e:
        print("quote error", symbol, e)
    cache[symbol] = total
    return total

rows = []
for name in ["bulk", "block"]:
    url = f"https://nsearchives.nseindia.com/content/equities/{name}.csv"
    r = requests.get(url, headers=HEAD, timeout=30)
    print(name, r.status_code, len(r.text))
    df = pd.read_csv(StringIO(r.text))
    df.columns = [c.strip() for c in df.columns]
    for _, x in df.iterrows():
        qty = num(x["Quantity Traded"])
        price = num(x.iloc[6])
        client = str(x["Client Name"]).strip()
        matched = [k for k in FPI if re.search(r"\b" + re.escape(k) + r"\b", client.upper())]
        symbol = str(x["Symbol"]).strip()
        rows.append({
            "date": str(x["Date"]).strip(),
            "symbol": symbol,
            "company": str(x["Security Name"]).strip(),
            "client": client,
            "is_fpi": bool(matched),
            "fpi_name": matched[0] if matched else "",
            "side": str(x["Buy/Sell"]).strip().upper(),
            "qty": qty,
            "price": price,
            "value_cr": round(qty * price / 10000000, 2),
            "type": name,
            "exchange": "NSE",
            "total_shares": total_shares(symbol)
        })

# juna data joda, delete karu naka
old = []
if os.path.exists("data/deals.json"):
    try:
        old = json.load(open("data/deals.json"))
        if isinstance(old, dict):
            old = old.get("deals", [])
    except Exception as e:
        print("old", e)

seen = set()
merged = []
for d in rows + old:
    d["qty"] = num(d.get("qty"))
    d["price"] = num(d.get("price"))
    d["value_cr"] = num(d.get("value_cr")) or round(d["qty"] * d["price"] / 10000000, 2)
    d["total_shares"] = int(num(d.get("total_shares")))
    k = (d.get("date"), d.get("symbol"), d.get("client"), d.get("side"), d.get("qty"), d.get("price"))
    if k in seen:
        continue
    seen.add(k)
    merged.append(d)

merged.sort(key=lambda d: num(d.get("value_cr")), reverse=True)
os.makedirs("data", exist_ok=True)
json.dump(merged, open("data/deals.json", "w"), indent=1, allow_nan=False)
print("total", len(merged))
print("FPI matched", sum(1 for d in merged if d.get("is_fpi")))
for d in merged:
    if d.get("is_fpi"):
        print(d["symbol"], d["side"], d["qty"], d["client"], d.get("total_shares"))
