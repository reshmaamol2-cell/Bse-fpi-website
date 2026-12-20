from flask import Flask, jsonify
from flask_cors import CORS
import requests, csv, io
from datetime import date, timedelta

app = Flask(__name__)
CORS(app)

STOCK_SECTOR = {
    "500550": {"sector": "Financial Services", "industry": "Bank"},
    "500520": {"sector": "Power", "industry": "Power Generation"},
    "500477": {"sector": "Automobile and Auto Components", "industry": "Commercial Vehicle"},
    "500470": {"sector": "Metals & Mining", "industry": "Steel"},
    "500325": {"sector": "Metals & Mining", "industry": "Mining"},
}

def get_bse_stocks():
    for i in range(5):
        d = date.today() - timedelta(days=i)
        yyyymmdd = d.strftime("%Y%m%d")
        url = f"https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_{yyyymmdd}_F_0000.CSV"
        try:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
            if r.status_code == 200 and len(r.text) > 1000:
                reader = csv.DictReader(io.StringIO(r.text))
                stocks = []
                for row in reader:
                    code = row.get("FinInstrmId", "").strip()
                    stocks.append({
                        "code": code,
                        "name": row.get("TckrSymb") or row.get("FinInstrmNm"),
                        "cmp": float(row.get("ClsPric") or 0),
                        "vol": float(row.get("TtlTradgVol") or 0),
                        "sector": STOCK_SECTOR.get(code, {}).get("sector", "Others"),
                        "industry": STOCK_SECTOR.get(code, {}).get("industry", "Others"),
                    })
                return stocks, str(d)
        except Exception as e:
            print(e)
    return [], str(date.today())

@app.route("/api/stocks")
def api_stocks():
    stocks, dt = get_bse_stocks()
    fpi_by_sector = {
        "Financial Services": 2100,
        "Power": 450,
        "Automobile and Auto Components": 1100,
        "Metals & Mining": 800,
        "Information Technology": 400
    }
    return jsonify({"date": dt, "stocks": stocks, "fpiBySector": fpi_by_sector})

@app.route("/")
def home():
    return "BSE FPI Server Chalu Aahe"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
