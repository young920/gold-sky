#!/usr/bin/env python3
"""Fetch gold/silver prices + FX + 365d history into data.json (runs in GitHub Actions, offshore network)."""
import json, time, urllib.request, sys

def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Origin": "https://young920.github.io"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            print(f"warn: {url} attempt {i+1} failed: {e}", file=sys.stderr)
            time.sleep(3)
    return None

xau = get("https://api.gold-api.com/price/XAU")
xag = get("https://api.gold-api.com/price/XAG")
fx  = get("https://api.frankfurter.dev/v1/latest?base=USD&symbols=CNY")
hist_g = get("https://api.coingecko.com/api/v3/coins/pax-gold/market_chart?vs_currency=usd&days=365&interval=daily")
time.sleep(2)
hist_s = get("https://api.coingecko.com/api/v3/coins/kinesis-silver/market_chart?vs_currency=usd&days=365&interval=daily")

if not xau or not xag:
    sys.exit("core price fetch failed, keep old data.json")

data = {
    "updated": int(time.time() * 1000),
    "gold": {"usd": xau["price"], "updatedAt": xau.get("updatedAt")},
    "silver": {"usd": xag["price"], "updatedAt": xag.get("updatedAt")},
    "fx": fx["rates"]["CNY"] if fx and "rates" in fx else None,
    "history": {
        "gold": [[p[0], round(p[1], 2)] for p in hist_g["prices"]] if hist_g and "prices" in hist_g else None,
        "silver": [[p[0], round(p[1], 2)] for p in hist_s["prices"]] if hist_s and "prices" in hist_s else None,
    },
}
# 历史端点失败时保留旧历史
if not hist_g or "prices" not in (hist_g or {}):
    try:
        old = json.load(open("data.json"))
        data["history"]["gold"] = old["history"].get("gold")
    except Exception: pass
if not hist_s or "prices" not in (hist_s or {}):
    try:
        old = json.load(open("data.json"))
        data["history"]["silver"] = old["history"].get("silver")
    except Exception: pass

json.dump(data, open("data.json", "w"), ensure_ascii=False)
print("data.json written:", data["gold"]["usd"], data["silver"]["usd"], data["fx"])
