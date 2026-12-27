import requests, pandas as pd, os, json
from io import StringIO
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

FPI = ["GOLDMAN SACHS","MORGAN STANLEY","BLACKROCK","VANGUARD","FIDELITY","JPMORGAN","JP MORGAN","UBS","CITIGROUP","CITIBANK","HSBC","BARCLAYS","DEUTSCHE","BNP PARIBAS","SOCIETE GENERALE","CREDIT SUISSE","NOMURA","MACQUARIE","CLSA","JEFFERIES","BANK OF AMERICA","MERRILL LYNCH","WELLS FARGO","STATE STREET","NORTHERN TRUST","BNY","ABU DHABI INVESTMENT","ADIA","QATAR INVESTMENT","QATAR HOLDING","GOVERNMENT OF SINGAPORE","GIC","TEMASEK","NORGES BANK","CANADA PENSION","CPPIB","ONTARIO TEACHERS","CALPERS","T ROWE PRICE","T. ROWE PRICE","CAPITAL GROUP","CAPITAL INTERNATIONAL","WELLINGTON","ALLIANCEBERNSTEIN","PIMCO","INVESCO","FRANKLIN","TEMPLETON","SCHRODERS","ABERDEEN","ABRDN","AMUNDI","AXA","ALLIANZ","LEGAL & GENERAL","L&G","AVIVA","PRUDENTIAL","MANULIFE","SUN LIFE","DWS","PINEBRIDGE","EASTSPRING","MIRAE","SAMSUNG","KOREA INVESTMENT","NATIONAL PENSION SERVICE","APG","PGGM","AUSTRALIANSUPER","AWARE SUPER","HILLHOUSE","TIGER GLOBAL","COATUE","D E SHAW","DE SHAW","CITADEL","MILLENNIUM","POINT72","TWO SIGMA","RENAISSANCE","AQR","BRIDGEWATER","SOROS","TUDOR","MARSHALL WACE","ELEVATION CAPITAL","PEAK XV","SEQUOIA","LIGHTSPEED","ACCEL","TIGER","SOFTBANK","VISION FUND","SAUDI","PUBLIC INVESTMENT FUND","MUBADALA","KUWAIT INVESTMENT","OMERS","CDPQ","HOOPP","PSP INVESTMENTS","OTPP","FAIRFAX","PREM WATSA","HAMBLIN WATSA","COPTHALL","MAURITIUS","SINGAPORE PTE","CAYMAN","LUXEMBOURG SICAV","IRISH COLLECTIVE","ODI","FPI","FOREIGN PORTFOLIO"]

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
        matched = [k for k in FPI if k in client.upper()]
        rows.append({
            "date": str(x["Date"]).strip(),
            "symbol": str(x["Symbol"]).strip(),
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
            "total_shares": 0
        })

rows.sort(key=lambda d: d["value_cr"], reverse=True)
os.makedirs("data", exist_ok=True)
json.dump(rows, open("data/deals.json", "w"), indent=1)
print("total", len(rows))
print("FPI matched", sum(1 for d in rows if d["is_fpi"]))
for d in rows:
    if d["is_fpi"]:
        print(d["symbol"], d["side"], d["qty"], d["client"])
