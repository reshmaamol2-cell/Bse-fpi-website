import os, time, csv, io
from datetime import date, timedelta
import requests
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
     "Referer": "https://www.bseindia.com/", "Origin": "https://www.bseindia.com",
     "Accept": "application/json, text/plain, */*"}
SECTORS = ["Automobile and Auto Components","Capital Goods","Chemicals",
"Construction","Construction Materials","Consumer Durables","Consumer Services",
"Diversified","Fast Moving Consumer Goods","Financial Services","Forest Materials",
"Healthcare","Information Technology","Media, Entertainment & Publishing",
"Metals & Mining","Oil, Gas & Consumable Fuels","Power","Realty","Services",
"Telecommunication","Textiles"]
CACHE = {"t": 0, "data": None}

def bhavcopy():
    for i in range(10):
        d = date.today() - timedelta(days=i)
        url = f"https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_{d:%Y%m%d}_F_0000.CSV"
        try:
            r = requests.get(url, headers=H, timeout=30)
            if r.status_code == 200 and b"FinInstrmId" in r.content:
                rows = list(csv.DictReader(io.StringIO(r.text)))
                return d.isoformat(), {x["FinInstrmId"].strip(): x for x in rows}
        except Exception:
            pass
    return None, {}

def scrips(sector):
    url = "https://api.bseindia.com/BseIndiaAPI/api/ListofScripData_new/w"
    p = {"Group":"","Scripcode":"","industry":sector,"segment":"Equity","status":"Active"}
    r = requests.get(url, params=p, headers=H, timeout=60)
    r.raise_for_status()
    j = r.json()
    return j.get("Table", j if isinstance(j, list) else [])

def build():
    if CACHE["data"] and CACHE["data"]["count"] and time.time() - CACHE["t"] < 21600:
        return CACHE["data"]
    dt, prices = bhavcopy()
    stocks, seen, errors = [], set(), []
    for sector in SECTORS:
        try:
            for s in scrips(sector):
                code = str(s.get("SCRIP_CD") or "").strip()
                if not code or code in seen: continue
                seen.add(code)
                p = prices.get(code, {})
                stocks.append({"code": code,
                    "name": (s.get("Issuer_Name") or s.get("Scrip_Name") or "").strip(),
                    "symbol": (s.get("scrip_id") or "").strip(), "sector": sector,
                    "industry": (s.get("INDUSTRY") or s.get("Industry") or sector),
                    "group": (s.get("GROUP") or ""), "mktcap": s.get("Mktcap"),
                    "cmp": float(p["ClsPric"]) if p.get("ClsPric") else None,
                    "vol": float(p["TtlTradgVol"]) if p.get("TtlTradgVol") else None})
        except Exception as e:
            errors.append(sector + ": " + str(e)[:200])
    stocks.sort(key=lambda x: -(x["mktcap"] or 0))
    data = {"date": dt, "count": len(stocks), "errors": errors[:3], "stocks": stocks}
    CACHE.update(t=time.time(), data=data)
    return data

@app.route("/")
def home(): return "BSE FPI Server chalu aahe. /api/stocks vapra"

@app.route("/api/stocks")
def stocks():
    try: return jsonify(build())
    except Exception as e: return jsonify({"error": str(e), "stocks": []}), 500

@app.route("/api/debug")
def debug():
    out = {}
    s = requests.Session(); s.headers.update(H)
    try:
        r = s.get("https://www.bseindia.com/", timeout=30)
        out["home"] = [r.status_code, len(r.content)]
    except Exception as e: out["home"] = str(e)[:200]
    try:
        r = s.get("https://api.bseindia.com/BseIndiaAPI/api/ListofScripData_new/w",
            params={"Group":"","Scripcode":"","industry":"Power","segment":"Equity","status":"Active"}, timeout=60)
        out["api"] = [r.status_code, r.text[:300]]
    except Exception as e: out["api"] = str(e)[:200]
    return jsonify(out)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
