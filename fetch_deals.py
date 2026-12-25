import requests, re
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
base = "https://www.bseindia.com"
r = requests.get(base + "/markets/equity/EQReports/bulk_deals.aspx", headers=HEAD, timeout=30)
files = re.findall(r'["\']([^"\']+\.js)["\']', r.text)
print(files)
for f in files:
    url = f if f.startswith("http") else base + "/" + f.lstrip("/")
    try:
        t = requests.get(url, headers=HEAD, timeout=30).text
    except Exception as e:
        print(f, e); continue
    print(f, len(t))
    for m in re.finditer(r'.{0,80}[Bb]ulk.{0,120}', t):
        print(m.group(0)[:220])
