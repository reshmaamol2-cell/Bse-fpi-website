import os, re
import requests
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
     "Accept": "*/*"}

def test(url):
    try:
        r = requests.get(url, headers=H, timeout=40)
        return r
    except Exception as e:
        return str(e)[:200]

@app.route("/")
def home(): return "BSE FPI Server chalu aahe"

@app.route("/api/debug")
def debug():
    out = {}
    r = test("https://archives.nseindia.com/content/indices/ind_nifty500list.csv")
    out["nifty500"] = [r.status_code, len(r.content), r.text[:300]] if not isinstance(r, str) else r
    r = test("https://archives.nseindia.com/content/indices/ind_niftytotalmarket_list.csv")
    out["totalmarket"] = [r.status_code, len(r.content), r.text[:300]] if not isinstance(r, str) else r
    r = test("https://www.fpi.nsdl.co.in/web/Reports/Yearwise.aspx?RptType=5")
    if isinstance(r, str):
        out["nsdl"] = r
    else:
        links = re.findall(r'href="([^"]+)"[^>]*>([^<]{0,80})', r.text, re.I)
        out["nsdl_links"] = [x for x in links if "sector" in (x[0]+x[1]).lower() or "fpi" in x[1].lower()][:30]
    return jsonify(out)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
