import requests
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
url = "https://beta.bseindia.com/static/markets/equity/EQReports/tra_Bulk_Deals.aspx"
r = requests.get(url, headers=HEAD, timeout=30)
print(r.status_code, len(r.text))
print(r.text)
