import requests, pandas as pd, os, json
from io import StringIO
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
rows = []
for name in ["bulk", "block"]:
    url = f"https://nsearchives.nseindia.com/content/equities/{name}.csv"
    r = requests.get(url, headers=HEAD, timeout=30)
    print(name, r.status_code, len(r.text))
    df = pd.read_csv(StringIO(r.text))
    df.columns = [c.strip() for c in df.columns]
    for _, x in df.iterrows():
        qty = float(str(x["Quantity Traded"]).replace(",", ""))
        price = float(str(x.iloc[6]).replace(",", ""))
        rows.append({
            "date": str(x["Date"]).strip(),
            "symbol": str(x["Symbol"]).strip(),
            "company": str(x["Security Name"]).strip(),
            "client": str(x["Client Name"]).strip(),
            "side": str(x["Buy/Sell"]).strip(),
            "qty": qty,
            "price": price,
            "value_cr": round(qty * price / 10000000, 2),
            "type": name,
            "exchange": "NSE",
        })
rows.sort(key=lambda d: d["value_cr"], reverse=True)
os.makedirs("data", exist_ok=True)
with open("data/deals.json", "w") as f:
    json.dump(rows, f, indent=1)
print("total", len(rows))
print("stocks", len(set(d["symbol"] for d in rows)))
print(rows[:2])
