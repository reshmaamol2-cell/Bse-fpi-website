import os, csv, json, datetime, io
import requests, pandas as pd

os.makedirs("data", exist_ok=True)
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
URLS = {
 "Bulk": "https://beta.bseindia.com/static/markets/equity/EQReports/tra_Bulk_Deals.aspx",
 "Block": "https://beta.bseindia.com/static/markets/equity/EQReports/tra_Block_Deals.aspx",
}
rows = []
for kind, url in URLS.items():
    try:
        r = requests.get(url, headers=HEAD, timeout=30)
        print(kind, r.status_code, len(r.text))
        tables = pd.read_html(io.StringIO(r.text))
        print(kind, "tables:", len(tables))
        for t in tables:
            cols = [str(c).lower() for c in t.columns]
            if not any("client" in c for c in cols):
                continue
            print(kind, list(t.columns), len(t))
            for d in t.to_dict("records"):
                v = list(d.values())
                if len(v) < 7: continue
                date, code, name, client, side, qty, price = [str(x).strip() for x in v[:7]]
                if "date" in date.lower() or date == "nan": continue
                try:
                    dt = datetime.datetime.strptime(date, "%d/%m/%Y")
                    date = dt.strftime("%Y-%m-%d")
                except: pass
                q = qty.replace(",", ""); p = price.replace(",", "")
                try: value = round(float(q) * float(p) / 1e7, 2)
                except: value = ""
                side = "BUY" if side.upper() in ("B", "P") else "SELL"
                rows.append({"Date": date, "Bulk / Block": kind,
                    "Security Code": code, "Stock Name": name,
                    "Client Name": client, "Buy / Sell": side,
                    "Quantity": q, "Price": p, "Value (Cr)": value})
    except Exception as e:
        print(kind, "error:", e)

print("Total rows:", len(rows))
if rows:
    print(rows[0])
    month = rows[0]["Date"][:7]
    path = f"data/{month}.csv"
    old = []
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            old = list(csv.DictReader(f))
    seen = {tuple(r.values()) for r in old}
    new = [r for r in rows if tuple(str(x) for x in r.values()) not in seen]
    allrows = old + new
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(allrows)
    with open("data/latest.json", "w", encoding="utf-8") as f:
        json.dump(allrows[-500:], f)
    print("New added:", len(new), "File:", path)
