import os, csv, json, datetime
from bseindia import equity

os.makedirs("data", exist_ok=True)
rows = []

def pick(d, words):
    for k, v in d.items():
        if any(w in k.lower() for w in words):
            return v
    return ""

def add(df, kind):
    if df is None: return
    print(kind, list(df.columns), len(df))
    for d in df.to_dict("records"):
        date = str(pick(d, ["date"]))[:10]
        qty = str(pick(d, ["quantity", "qty"])).replace(",", "")
        price = str(pick(d, ["price"])).replace(",", "")
        try: value = round(float(qty) * float(price) / 1e7, 2)
        except: value = ""
        side = str(pick(d, ["deal type", "type", "buy"])).strip().upper()
        side = "BUY" if side in ("B", "P", "BUY", "PURCHASE") else "SELL" if side in ("S", "SELL", "SALE") else side
        rows.append({
            "Date": date, "Bulk / Block": kind,
            "Security Code": pick(d, ["code"]),
            "Stock Name": pick(d, ["security name", "company", "scrip", "name"]),
            "Client Name": pick(d, ["client"]),
            "Buy / Sell": side, "Quantity": qty,
            "Price": price, "Value (Cr)": value})

try: add(equity.bulk_deal_as_on_today(), "Bulk")
except Exception as e: print("Bulk error:", e)
try: add(equity.block_deal_as_on_today(), "Block")
except Exception as e: print("Block error:", e)

print("Total rows:", len(rows))
if rows:
    print(rows[0])
    month = rows[0]["Date"][:7] if len(rows[0]["Date"]) >= 7 else datetime.date.today().strftime("%Y-%m")
    path = f"data/{month}.csv"
    old = []
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            old = list(csv.DictReader(f))
    seen = {tuple(r.values()) for r in old}
    new = [r for r in rows if tuple(str(v) for v in r.values()) not in seen]
    allrows = old + new
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(allrows)
    with open("data/latest.json", "w", encoding="utf-8") as f:
        json.dump(allrows[-500:], f)
    print("New added:", len(new), "File:", path)
