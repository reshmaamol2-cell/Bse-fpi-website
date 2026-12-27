import requests, pandas as pd, os, json, re, string
from io import StringIO
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def norm(s):
    s = re.sub(r"[^A-Z0-9 ]", " ", str(s).upper())
    s = re.sub(r"\b(LTD|LIMITED|LLC|LP|PLC|INC|CORP|COMPANY|CO|PTE|PVT|PRIVATE)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()

# CDSL Registered FII/FPI list A-Z
fpi = {}
for letter in string.ascii_uppercase:
    for param in ["Index", "index", "Alphabet", "Letter"]:
        try:
            url = f"https://www.cdslindia.com/Publications/RegForeignInstInvstr.aspx?{param}={letter}"
            r = requests.get(url, headers=HEAD, timeout=30)
            text = re.sub(r"<[^>]+>", " ", r.text)
            text = re.sub(r"\s+", " ", text)
            names = re.findall(r"\d+\.\s*Name\s+(.+?)\s+Registration No\.", text)
            if names:
                for n in names:
                    fpi[norm(n)] = n.strip()
                print(letter, param, len(names))
                break
        except Exception as e:
            print("CDSL error", letter, e)
print("CDSL FPI total", len(fpi))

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
        client = str(x["Client Name"]).strip()
        key = norm(client)
        is_fpi = key in fpi
        rows.append({
            "date": str(x["Date"]).strip(),
            "symbol": str(x["Symbol"]).strip(),
            "company": str(x["Security Name"]).strip(),
            "client": client,
            "is_fpi": is_fpi,
            "fpi_name": fpi.get(key, ""),
            "side": str(x["Buy/Sell"]).strip().upper(),
            "qty": qty,
            "price": price,
            "value_cr": round(qty * price / 10000000, 2),
            "type": name,
            "exchange": "NSE",
            "total_shares": 0
        })

rows.sort(key=lambda d: d["value_cr"], reverse=True)
os.makedirs("data", exist_ok=True)
with open("data/deals.json", "w") as f:
    json.dump(rows, f, indent=1)
print("total", len(rows))
print("FPI matched", sum(1 for d in rows if d["is_fpi"]))
print([d for d in rows if d["is_fpi"]][:5])
