import requests, re
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
base = "https://www.bseindia.com"
print(requests.get(base + "/env.js", headers=HEAD, timeout=30).text[:2000])
r = requests.get(base + "/markets/equity/EQReports/bulk_deals.aspx", headers=HEAD, timeout=30)
main = [f for f in re.findall(r'["\']([^"\']+\.js)["\']', r.text) if "main-" in f][0]
t = requests.get(base + "/" + main.lstrip("/"), headers=HEAD, timeout=30).text
for m in re.finditer(r'.{0,200}Bulkblock.{0,200}', t):
    print(m.group(0))
    print("---")
