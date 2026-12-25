import requests
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36", "Referer": "https://www.bseindia.com/"}
url = "https://api.bseindia.com/BseIndiaAPI/api/HomeBulkblockDealNew/w?scripcode="
r = requests.get(url, headers=HEAD, timeout=30)
print(r.status_code, len(r.text))
print(r.text[:3000])
