import requests
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
url = "https://www.bseindia.com/markets/equity/EQReports/bulk_deals.aspx"
r = requests.get(url, headers=HEAD, timeout=30)
print(r.status_code, len(r.text))
for line in r.text.splitlines():
    low = line.lower()
    if ".js" in low or "api" in low or "ajax" in low or "controller" in low:
        print(line.strip()[:300])
