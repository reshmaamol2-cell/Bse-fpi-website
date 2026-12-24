import requests, json, re
from html import unescape

KEYWORDS = ["FUND","FPI","FOREIGN","PENSION","MUTUAL","INVESTMENT","CAPITAL","ASSET","GLOBAL","EMERGING","TRUST","BANK","SECURITIES","PORTFOLIO","MAURITIUS","SINGAPORE","LUXEMBOURG","IRELAND","CAYMAN","LIMITED","LTD","LLC","PLC","GMBH","PTE","INC"]
def is_fpi(name):
    return any(k in name.upper() for k in KEYWORDS)

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"}
s = requests.Session()
s.headers.update(headers)

pages = [
    ("Bulk", "https://www.bseindia.com/markets/equity/EQReports/bulk_deals.aspx?expandable=3"),
    ("Block", "https://www.bseindia.com/markets/equity/EQReports/block_deals.aspx?expandable=3"),
]
result = []
for deal, url in pages:
    try:
        r = s.get(url, timeout=30)
        print(deal, "status", r.status_code, "len", len(r.text))
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", r.text, re.S | re.I)
        print(deal, "rows", len(rows))
        for row in rows:
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)
            cells = [unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in cells]
            if len(cells) < 7:
                continue
            print(cells)
            date, code, stock, client, typ, qty, price = cells[:7]
            if not is_fpi(client):
                continue
            q = float(qty.replace(",", "") or 0)
            p = float(price.replace(",", "") or 0)
            result.append({"date": date, "stock": stock, "code": code, "client": client, "type": "BUY" if typ.upper().startswith("B") else "SELL", "qty": int(q), "price": p, "value_cr": round(q*p/10000000, 2), "deal": deal})
    except Exception as e:
        print("Error", deal, e)

with open("latest_fpi.json", "w") as f:
    json.dump(result, f, indent=2)
print("Total FPI deals:", len(result))
