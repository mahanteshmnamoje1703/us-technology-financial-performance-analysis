"""Download SEC Company Facts JSON for selected issuers."""
import json
import os
import time
import requests
from dotenv import load_dotenv
from python.config import COMPANIES, RAW_DIR

def download_all():
    load_dotenv()
    user_agent = os.getenv("SEC_USER_AGENT")
    if not user_agent or "example.com" in user_agent:
        raise SystemExit("Set SEC_USER_AGENT in .env to your name and a valid contact email.")
    session = requests.Session()
    session.headers.update({"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"})
    for ticker, company in COMPANIES.items():
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{company['cik']}.json"
        response = session.get(url, timeout=60)
        response.raise_for_status()
        output = RAW_DIR / f"{ticker.lower()}_companyfacts.json"
        output.write_text(json.dumps(response.json()), encoding="utf-8")
        print(f"Saved {ticker}: {output}")
        time.sleep(0.2)

if __name__ == "__main__":
    download_all()
