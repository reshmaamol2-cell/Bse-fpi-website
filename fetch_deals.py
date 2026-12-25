import requests, pandas as pd
from io import StringIO
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
for name in ["bulk_deals", "block_deals"]:
    url = f"https://www.bseindia.com/markets/equity/EQReports/{name}.aspx"
    r = requests.get(url, headers=HEAD, timeout=30)
    print(name, r.status_code, len(r.text))
    tables = pd.read_html(StringIO(r.text))
    print("tables", len(tables))
    for i, t in enumerate(tables):
        print(i, t.shape)
        print(t.head(3).to_string())
