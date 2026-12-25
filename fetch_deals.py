import requests
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
for name in ["bulk", "block"]:
    url = f"https://nsearchives.nseindia.com/content/equities/{name}.csv"
    r = requests.get(url, headers=HEAD, timeout=30)
    print(name, r.status_code, len(r.text))
    print(r.text[:1500])
    print("---")
