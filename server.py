import os
import requests
from flask import Flask, jsonify
from flask_cors import CORS
from datetime import date, timedelta

app = Flask(__name__)
CORS(app)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
     "Accept": "*/*"}

def test(url, **kw):
    try:
        r = requests.get(url, headers=H, timeout=40, **kw)
        return [r.status_code, len(r.content), r.text[:200]]
    except Exception as e:
        return str(e)[:200]

@app.route("/")
def home(): return "BSE FPI Server chalu aahe"

@app.route("/api/debug")
def debug():
    out = {}
    for i in range(7):
        d = date.today() - timedelta(days=i)
        url = f"https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_{d:%Y%m%d}_F_0000.CSV"
        r = test(url)
        if isinstance(r, list) and r[0] == 200 and r[1] > 10000:
            out["bhavcopy"] = [str(d)] + r; break
    else:
        out["bhavcopy"] = r
    out["nse_list"] = test("https://archives.nseindia.com/content/equities/EQUITY_L.csv")
    out["nsdl"] = test("https://www.fpi.nsdl.co.in/web/Reports/Yearwise.aspx?RptType=5")
    out["bse_scrip_master"] = test("https://www.bseindia.com/xml-data/corpfiling/AttachHis/ScripMaster.csv")
    return jsonify(out)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
