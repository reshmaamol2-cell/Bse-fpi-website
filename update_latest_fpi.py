import requests, json
from datetime import date, timedelta

FPI_WORDS = ["FUND","PTE","LLC","MAURITIUS","SINGAPORE","LUXEMBOURG","IRELAND","GLOBAL","INTERNATIONAL","CAPITAL","PARTNERS","HOLDINGS","INVESTMENT","OFFSHORE","EMERGING","FOREIGN"]
BLOCK_WORDS = ["MUTUAL FUND","LIC","SBI","HDFC","ICICI","KOTAK","AXIS","NIPPON","UTI","TATA","BIRLA","DSP","MIRAE","INDIA FUND"]

def is_fpi(name):
    n = name.upper()
    if any(w in n for w in BLOCK_WORDS):
        return False
    return any(w in n for w in FPI_WORDS)

headers = {"User-Agent":"Mozilla/5.0","Referer":"https://www.bseindia.com/"}
today = date.today()
from_date = (today - timedelta(days=30)).strftime("%d/%m/%Y")
to_date = today.strftime("%d/%m/%Y")

result = []
for deal in [1, 2]:
    url = f"https://api.bseindia.com/BseIndiaAPI/api/BulkDealData_ng/w?DealType={deal}&scripcode=&FDate={from_date}&TDate={to_date}"
    try:
        data = requests.get(url, headers=headers, timeout=30).json()
        rows = data.get("Table", []) if isinstance(data, dict) else []
    except Exception as e:
        print("Error", deal, e)
        rows = []
    for r in rows:
        client = str(r.get("ClientName",""))
        if not is_fpi(client):
            continue
        qty = float(r.get("Qty") or r.get("Quantity") or 0)
        price = float(r.get("Price") or 0)
        result.append({
            "date": str(r.get("DealDate",""))[:10],
            "stock": r.get("ScripName",""),
            "code": r.get("ScripCode",""),
            "type": "BUY" if str(r.get("DealType","")).upper() in ["P","B","BUY"] else "SELL",
            "qty": int(qty),
            "price": price,
            "value_cr": round(qty * price / 10000000, 2),
            "deal": "Bulk" if deal == 1 else "Block"
        })

result = sorted(result, key=lambda x: x["date"], reverse=True)
with open("latest_fpi.json","w") as f:
    json.dump(result, f, indent=2)
print("Total FPI deals:", len(result))
