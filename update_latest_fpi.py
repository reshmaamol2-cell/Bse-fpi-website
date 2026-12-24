import csv
import io
import json
import os
import re
from html import unescape
import requests

KEYWORDS = [
    "FUND", "FPI", "FOREIGN", "PENSION", "MUTUAL", "INVESTMENT", "CAPITAL",
    "ASSET", "GLOBAL", "EMERGING", "TRUST", "BANK", "SECURITIES", "PORTFOLIO",
    "MAURITIUS", "SINGAPORE", "LUXEMBOURG", "IRELAND", "CAYMAN", "LIMITED",
    "LTD", "LLC", "PLC", "GMBH", "PTE", "INC",
]

OUTPUT_FILE = "latest_fpi.json"


def is_fpi(name: str) -> bool:
    upper = (name or "").upper()
    return any(k in upper for k in KEYWORDS)


def parse_number(val: object) -> float:
    cleaned = re.sub(r"[^0-9.-]", "", str(val or ""))
    return float(cleaned) if cleaned not in ("", ".", "-") else 0.0


def build_record(
    date: object,
    code: object,
    stock: object,
    client: object,
    typ: object,
    qty: object,
    price: object,
    deal: str,
) -> dict:
    q = parse_number(qty)
    p = parse_number(price)
    typ_clean = str(typ or "").strip().upper()
    side = "BUY" if typ_clean.startswith(("B", "P")) else "SELL"
    return {
        "date": str(date or "").strip(),
        "stock": str(stock or "").strip(),
        "code": str(code or "").strip(),
        "client": str(client or "").strip(),
        "type": side,
        "qty": int(q),
        "price": p,
        "value_cr": round(q * p / 10000000, 2),
        "deal": deal,
    }


def fetch_bse_api(session: requests.Session, deal: str, api_code: str) -> list[dict]:
    endpoints = [
        (
            "https://api.bseindia.com/BseIndiaAPI/api/BulkBlockDeals/w",
            {"type": api_code},
        ),
        (
            "https://api.bseindia.com/BseIndiaAPI/api/BulkDeal/w",
            {"type": api_code},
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
            preview = re.sub(r"\s+", " ", r.text)[:180]
            print(f"{deal} API {url.split('/')[-2]} -> status {r.status_code} | {preview}")
            if r.status_code != 200:
                continue
            data = r.json()
            rows = data if isinstance(data, list) else (data.get("Table") or data.get("data") or [])
            if isinstance(rows, list) and rows:
                return rows
        except Exception as e:
            print(f"{deal} API error: {e}")
    return []


def parse_csv_if_present(text: str, deal: str) -> list[dict]:
    if "<html" in text.lower() or "<!doctype" in text.lower():
        return []
    records = []
    try:
        reader = csv.DictReader(io.StringIO(text))
        for row in reader:
            client = row.get("Client Name") or row.get("Client_Name") or row.get("CLIENT_NAME") or ""
            if not is_fpi(client):
                continue
            records.append(
                build_record(
                    date=row.get("Deal Date") or row.get("Date") or "",
                    code=row.get("Security Code") or row.get("Scrip Code") or "",
                    stock=row.get("Security Name") or row.get("Scrip Name") or "",
                    client=client,
                    typ=row.get("Deal Type") or row.get("Buy/Sell") or "",
                    qty=row.get("Quantity") or 0,
                    price=row.get("Trade Price") or row.get("Price") or 0,
                    deal=deal,
                )
            )
    except Exception:
        return []
    return records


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
except Exception as e:
    print("Warmup warning:", e)

pages = [
    ("Bulk", "B", "https://www.bseindia.com/markets/equity/EQReports/bulk_deals.aspx?expandable=3"),
    ("Block", "BL", "https://www.bseindia.com/markets/equity/EQReports/block_deals.aspx?expandable=3"),
]

result = []

for deal, api_code, url in pages:
    api_rows = fetch_bse_api(s, deal, api_code)
    added = 0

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
        result.append(
            build_record(
                date=item.get("Deal_Date") or item.get("DT_TM") or item.get("date") or "",
                code=item.get("Scrip_Code") or item.get("SCRIP_CD") or item.get("code") or "",
                stock=item.get("Scrip_Name") or item.get("SCRIP_NAME") or item.get("stock") or "",
                client=client,
                typ=item.get("Buy_Sell") or item.get("BUY_SELL") or item.get("type") or "",
                qty=item.get("Quantity") or item.get("QTY") or item.get("qty") or 0,
                price=item.get("Price") or item.get("RATE") or item.get("price") or 0,
                deal=deal,
            )
        )
        added += 1

    if added > 0:
        print(f"{deal} added from API: {added}")
        continue

    try:
        r = s.get(url, timeout=30)
        print(f"{deal} HTML status {r.status_code}, len {len(r.text)}")

        csv_records = parse_csv_if_present(r.text, deal)
        if csv_records:
            result.extend(csv_records)
            print(f"{deal} added from CSV: {len(csv_records)}")
            continue

        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", r.text, re.S | re.I)
        print(f"{deal} HTML rows: {len(rows)}")
        for row in rows:
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)
            cells = [unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in cells]
            if len(cells) < 7:
                continue
            date, code, stock, client, typ, qty, price = cells[:7]
            if not is_fpi(client):
                continue
            result.append(build_record(date, code, stock, client, typ, qty, price, deal))
    except Exception as e:
        print(f"Error {deal}: {e}")

print("Total FPI deals:", len(result))

if result or not os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"Saved {OUTPUT_FILE} ({len(result)} records)")
else:
    print(f"Skipped overwriting {OUTPUT_FILE} because 0 records were fetched.")
