import sys, os, types, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.modules.setdefault("edge_tts", types.ModuleType("edge_tts"))
import prices as PR, topics as T, episode as E, pipeline as P

# --- 1. Yahoo 收盤價空值：用 regularMarketPrice 補（美東 16:00 後、同一天）
from datetime import datetime
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York")
def ts(y, m, d, h=16): return int(datetime(y, m, d, h, 0, tzinfo=ET).timestamp())
base = [ts(2026, 10, 1) + i * 86400 for i in range(25)]
closes = [100.0 + i for i in range(25)]
t_last = ts(2026, 11, 17, 9)             # 當天那根時間戳（開盤時間）
payload = {"chart": {"result": [{"timestamp": base + [t_last],
    "indicators": {"quote": [{"close": closes + [None]}], "adjclose": [{"adjclose": closes + [None]}]},
    "meta": {"regularMarketPrice": 130.5, "regularMarketTime": ts(2026, 11, 17, 16)}}]}}
PR._get = lambda url, timeout=10: json.dumps(payload)
c, last = PR._yahoo("SPY")
assert last == "2026-11-17" and c[-1] == 130.5, (last, c[-1])
# 盤中價（15:00）不補
payload["chart"]["result"][0]["meta"]["regularMarketTime"] = ts(2026, 11, 17, 15)
c, last = PR._yahoo("SPY")
assert last != "2026-11-17"
# stooq 空資料不再 IndexError，而是明確錯誤
PR._get = lambda url, timeout=10: "Date,Open,High,Low,Close,Volume\n"
try:
    PR._stooq("SPY"); assert False
except ValueError:
    pass

# --- 2. 價格段句型
rows = [{"sym": s, "chg21": -2.0, "kind": "etf", "state": "low" if s in ("SPY", "GLD") else "", "name": s, "sec": "x"}
        for s in ["SPY", "QQQ", "SMH", "UFO", "CIBR", "IYZ", "XLU", "XLE", "GLD", "COPX"]]
alerts = [{"sym": n, "name": n, "state": "low", "kind": "stock"} for n in ["Nvidia", "Sandisk", "AST SpaceMobile", "Exxon", "Chevron", "Zscaler", "Cameco", "Freeport"]]
sp = PR.spoken({"rows": rows, "alerts": alerts, "stale": False})
print(sp)
assert sp.startswith("先來看今天的大趨勢")
assert "等共 8 檔的收盤價創下近 21 個交易日新低。完整名單見文字版。" in sp
assert "文字版 的" not in sp
sp2 = PR.spoken({"rows": rows, "alerts": alerts[:2], "stale": False})
assert "完整名單" not in sp2 and "Nvidia 與 Sandisk" in sp2.replace("、", " 與 ") or "Nvidia" in sp2

# --- 3. 分類
def cls(src, title, hint=None):
    return T.classify({"source": src, "title": title, "summary": "", "hint": hint or ""})
assert cls("Rigzone", "Canadian Natural to Acquire Advantage Energy for $1.8B") == "B5"
assert cls("Electrek", "Solarcycle, PedalPoint Recycling merge to feed a $7.4B US metals refinery") == "M2"
assert cls("CNBC", "Fed holds rates steady as inflation cools") == "C1"
assert cls("Seeking Alpha", "Acme earnings call transcript") == "C2"

# --- 4. 英文殘留
b, _ = E._fix_english("營收達到104 billion USD，另有 3 million USD 的費用。")
assert "104 billion 美元" in b and "3 million 美元" in b and "USD" not in b, b

# --- 5. 跨主題去重（只測簽名規則）
a = P._sig("Nvidia sells more than half of its Nokia stake in third quarter")
b2 = P._sig("Nvidia disclosed it sold over half of its stake in Nokia between July and September")
c2 = P._sig("Nvidia board forms committee overseeing national security")
assert len(a & b2) >= 3 and len(a & c2) < 3, (a & b2, a & c2)

# --- 6. 來源過濾（人物頁標題）：用假的 requests 跑 _parse
try:
    import feedparser  # noqa
except ImportError:
    print("略過第 6 項（本機沒有 feedparser；GitHub 上會執行）"); print("ALL OK"); sys.exit(0)
import fetcher as F
class R:
    status_code = 200; content = b"""<rss><channel>
    <item><title>Yan Sorkin - SDxCentral</title><pubDate>Wed, 18 Nov 2026 01:00:00 GMT</pubDate><link>x</link></item>
    <item><title>HPE doubles down as FAA urged by Senate to suspend Juniper deal - SDxCentral</title><pubDate>Wed, 18 Nov 2026 01:00:00 GMT</pubDate><link>y</link></item>
    </channel></rss>"""
    def raise_for_status(self): pass
F.requests.get = lambda *a, **k: R()
F.MAX_AGE_H["SDxCentral"] = 10**6
items = F._parse("u", "SDxCentral")
assert len(items) == 1 and "HPE" in items[0]["title"], items
assert F.TIMEOUT["Nasdaq"] == 8
print("ALL OK")
