import os, csv, io
import requests
from flask import Flask, jsonify
from flask_cors import CORS
from datetime import date, timedelta

app = Flask(__name__)
CORS(app)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
     "Referer": "https://www.bseindia.com/", "Accept": "*/*"}

def rows(url):
    try:
        r = requests.get(url, headers=H, timeout=60)
        if r.status_code == 200 and "," in r.text[:500]:
            return list(csv.DictReader(io.StringIO(r.text)))
    except Exception:
        pass
    return []

def bse_bhav():
    for i in range(1, 12):
        d = date.today() - timedelta(days=i)
        url = f"https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_{d:%Y%m%d}_F_0000.CSV"
        try:
            r = requests.get(url, headers=H, timeout=60)
            if "FinInstrmId" in r.text:
                return str(d), list(csv.DictReader(io.StringIO(r.text)))
        except Exception:
            pass
    return None, []

def nse_bhav():
    for i in range(1, 12):
        d = date.today() - timedelta(days=i)
        url = f"https://archives.nseindia.com/products/content/sec_bhavdata_full_{d:%d%m%Y}.csv"
        try:
            r = requests.get(url, headers=H, timeout=60)
            if "SYMBOL" in r.text and len(r.content) > 10000:
                return str(d), list(csv.DictReader(io.StringIO(r.text)))
        except Exception:
            pass
    return None, []

def build():
    sector = {}
    for name in ["ind_nifty1000list", "ind_nifty1000_list", "ind_niftytotalmarket_list"]:
        for base in ["https://archives.nseindia.com/content/indices/",
                     "https://www.niftyindices.com/IndexConstituent/"]:
            for x in rows(base + name + ".csv"):
                try:
                    sector[x["ISIN Code"].strip()] = x["Industry"].strip()
                except Exception:
                    pass
    stocks = {}
    for x in rows("https://archives.nseindia.com/content/equities/EQUITY_L.csv"):
        isin = (x.get(" ISIN NUMBER") or x.get("ISIN NUMBER") or "").strip()
        if not isin: continue
        stocks[isin] = {"name": (x.get("NAME OF COMPANY") or "").strip(),
            "symbol": (x.get("SYMBOL") or "").strip(), "isin": isin,
            "sector": sector.get(isin), "nse": True, "bse": False,
            "bse_code": None, "code": None, "cmp": None, "vol": None}
    bd, brows = bse_bhav()
    for x in brows:
        isin = (x.get("ISIN") or "").strip()
        if not isin.startswith("INE"): continue
        s = stocks.setdefault(isin, {"name": (x.get("FinInstrmNm") or x.get("TckrSymb") or "").strip(),
            "symbol": (x.get("TckrSymb") or "").strip(), "isin": isin,
            "sector": sector.get(isin), "nse": False, "bse": False,
            "bse_code": None, "code": None, "cmp": None, "vol": None})
        s["bse"] = True
        s["bse_code"] = (x.get("FinInstrmId") or "").strip()
        s["code"] = s["bse_code"]
        try: s["cmp"] = float(x["ClsPric"])
        except Exception: pass
        try: s["vol"] = float(x["TtlTradgVol"])
        except Exception: pass
    nd, nrows = nse_bhav()
    by_sym = {s["symbol"]: s for s in stocks.values() if s["nse"]}
    for x in nrows:
        s = by_sym.get((x.get("SYMBOL") or "").strip())
        if not s: continue
        try: s["cmp"] = float((x.get("CLOSE_PRICE") or "").strip())
        except Exception: pass
        try: s["vol"] = float((x.get("TTL_TRD_QNTY") or "").strip())
        except Exception: pass
    out = sorted(stocks.values(), key=lambda s: s["name"])
    return {"date": bd, "bse_date": bd, "nse_date": nd, "count": len(out),
            "nse_count": sum(s["nse"] for s in out),
            "bse_count": sum(s["bse"] for s in out),
            "sector_count": sum(bool(s["sector"]) for s in out),
            "fpiBySector": {}, "stocks": out}

@app.route("/")
def home(): return "FPI Server chalu aahe. /api/stocks vapra"

@app.route("/api/stocks")
def stocks():
    try: return jsonify(build())
    except Exception as e: return jsonify({"error": str(e)}), 500

@app.route("/api/debug")
def debug():
    d = build(); d.pop("stocks")
    return jsonify(d)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
