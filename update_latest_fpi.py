import json
import re
from html import unescape
import requests

KEYWORDS = [
    "FUND", "FPI", "FOREIGN", "PENSION", "MUTUAL", "INVESTMENT", "CAPITAL",
    "ASSET", "GLOBAL", "EMERGING", "TRUST", "BANK", "SECURITIES", "PORTFOLIO",
    "MAURITIUS", "SINGAPORE", "LUXEMBOURG", "IRELAND", "CAYMAN", "LIMITED",
    "LTD", "LLC", "PLC", "GMBH", "PTE", "INC",
]


def is_fpi(name: str) -> bool:
    upper = (name or "").upper()
    return any(k in upper for k in KEYWORDS)


def parse_number(val: str) -> float:
    cleaned = re.sub(r"[^0-9.-]", "", val or "")
    return float(cleaned) if cleaned not in ("", ".", "-") else 0.0


def fetch_bse_api(session: requests.Session, deal_type: str) -> list[dict]:
    """Try BSE JSON API endpoints for bulk/block deals."""
    endpoints = [
        (
            "https://api.bseindia.com/BseIndiaAPI/api/BulkBlockDeals/w",
            {"type": deal_type},
        ),
        (
            "https://api.bseindia.com/BseIndiaAPI/api/AnnGetData/w",
            {"strCat": "Bulk / Block Deals"},
        ),
    ]
    api_headers = {
        "Referer": "https://www.bseindia.com/",
        "Origin": "https://www.bseindia.com",
        "Accept": "application/json, text/plain, */*",
    }
    for url, params in endpoints:
        try:
            r = session.get(url, params=params, headers=api_headers, timeout=20)
            if r.status_code != 200:
                continue
            data = r.json()
            rows = data if isinstance(data, list) else data.get("Table") or data.get("data") or []
            if isinstance(rows, list) and rows:
                return rows
        except Exception:
            continue
    return []


headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.bseindia.com/",
}

s = requests.Session()
s.headers.update(headers)

try:
    s.get("https://www.bseindia.com/", timeout=20)
except Exception:
    pass

pages = [
    ("Bulk", "B", "https://www.bseindia.com/markets/equity/EQReports/bulk_deals.aspx?expandable=3"),
    ("Block", "BL", "https://www.bseindia.com/markets/equity/EQReports/block_deals.aspx?expandable=3"),
]

result = []

for deal, api_code, url in pages:
    added_from_api = 0
    api_rows = fetch_bse_api(s, api_code)
    if api_rows:
        print(deal, "API rows", len(api_rows))
        for item in api_rows:
            client = str(
                item.get("Client_Name")
                or item.get("CLIENT_NAME")
                or item.get("client_name")
                or item.get("Client")
                or ""
            ).strip()
            if not is_fpi(client):
                continue

            date = str(item.get("Deal_Date") or item.get("DT_TM") or item.get("date") or "").strip()
            code = str(item.get("Scrip_Code") or item.get("SCRIP_CD") or item.get("code") or "").strip()
            stock = str(item.get("Scrip_Name") or item.get("SCRIP_NAME") or item.get("stock") or "").strip()
            typ_raw = str(item.get("Buy_Sell") or item.get("BUY_SELL") or item.get("type") or "").strip().upper()
            side = "BUY" if typ_raw.startswith(("B", "P")) else "SELL"

            q = parse_number(str(item.get("Quantity") or item.get("QTY") or item.get("qty") or 0))
            p = parse_number(str(item.get("Price") or item.get("RATE") or item.get("price") or 0))

            result.append({
                "date": date,
                "stock": stock,
                "code": code,
                "client": client,
                "type": side,
                "qty": int(q),
                "price": p,
                "value_cr": round(q * p / 10000000, 2),
                "deal": deal,
            })
            added_from_api += 1

    if added_from_api > 0:
        continue

    try:
        r = s.get(url, timeout=30)
        print(deal, "status", r.status_code, "len", len(r.text))
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", r.text, re.S | re.I)
        print(deal, "rows", len(rows))

        if len(rows) == 0:
            preview = re.sub(r"\s+", " ", r.text)[:300]
            print(deal, "preview:", preview)
            continue

        for row in rows:
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)
            cells = [unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in cells]
            if len(cells) < 7:
                continue

            date, code, stock, client, typ, qty, price = cells[:7]
            if not is_fpi(client):
                continue

            q = parse_number(qty)
            p = parse_number(price)
            side = "BUY" if typ.strip().upper().startswith(("B", "P")) else "SELL"

            result.append({
                "date": date,
                "stock": stock,
                "code": code,
                "client": client,
                "type": side,
                "qty": int(q),
                "price": p,
                "value_cr": round(q * p / 10000000, 2),
                "deal": deal,
            })
    except Exception as e:
        print("Error", deal, e)

with open("latest_fpi.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print("Total FPI deals:", len(result))
