import requests
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36", "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.bseindia.com/markets/equity/EQReports/bulk_deals.aspx", "Origin": "https://www.bseindia.com"}
s = requests.Session(); s.headers.update(HEAD)
print("home", s.get("https://www.bseindia.com/", timeout=30).status_code)
for url in [
 "https://api.bseindia.com/BseIndiaAPI/api/HomeBulkblockDealNew/w?scripcode=",
 "https://www.bseindia.com/BseIndiaAPI/api/HomeBulkblockDealNew/w?scripcode=",
]:
    r = s.get(url, timeout=30)
    print(url, r.status_code, len(r.text))
    print(r.text[:1000])
