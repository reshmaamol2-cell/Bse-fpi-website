import requests, json
from datetime import date, timedelta

KEYWORDS = ["FUND","FPI","FOREIGN","PENSION","MUTUAL","INVESTMENT","CAPITAL","ASSET","GLOBAL","EMERGING","TRUST","BANK","SECURITIES","PORTFOLIO","MAURITIUS","SINGAPORE","LUXEMBOURG","IRELAND","CAYMAN","LIMITED","LTD","LLC","PLC","GMBH","S.A.","B.V.","N.V.","PTE","INC"]
def is_fpi(name):
    n = name.upper()
    return any(k in n for k in KEYWORDS)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.bseindia.com/",
    "Origin": "https://www.bseindia.com",
}
s = requests.Session()
s.headers.update(headers)
try:
    s.get("https://www.bseindia.com/", timeout=20)
    print("Home status ok")
except Exception as e:
    print("Home error", e)

to_date = date.today().strftime("%d/%m/%Y")
from_date = (date.today() - timedelta(days=7)).strftime("%d/%m/%Y")
result = []
for deal in [1, 2]:
    url = f"https://api.bseindia.com/BseIndiaAPI/api/BulkDealData_ng/w?DealType={deal}&scripcode=&FDate={from_date}&TDate={to_date}"
    try:
        r = s.get(url, timeout=30)
        print("Deal", deal, "status", r.status_code, r.text[:200])
        data = r.json()
        rows = data.get("Table", []) if isinstance(data, dict) else data
        print("Rows", len(rows))
    except Exception as e:
        print("Error", deal, e)
        rows = []
    for row in rows:
        client = str(row.get("ClientName", ""))
        if not is_fpi(client):
            continue
        qty = float(row.get("Qty") or row.get("Quantity") or 0)
        price = float(row.get("Price") or 0)
        result.append({
            "date": str(row.get("DealDate", ""))[:10],
            "stock": row.get("ScripName", ""),
            "code": row.get("ScripCode", ""),
            "client": client,
            "type": "BUY" if str(row.get("DealType", "")).upper().startswith("B") else "SELL",
            "qty": int(qty),
            "price": price,
            "value_cr": round(qty * price / 10000000, 2),
            "deal": "Bulk" if deal == 1 else "Block"
        })

result = sorted(result, key=lambda x: x["date"], reverse=True)
with open("latest_fpi.json", "w") as f:
    json.dump(result, f, indent=2)
print("Total FPI deals:", len(result))
