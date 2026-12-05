import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import episode as E, guard as G, pipeline as P, prices as PR

def mk(i, g, fact, score=3):
    return {"id": i, "group": g, "fact": fact, "background": "無", "impact": "影響A", "score": score, "bucket": "X"}

notes = [mk(1, "AI", "Nvidia CEO Jensen Huang exits board of Acme chipmaker", 5),
         mk(2, "金屬", "Copper acute shortage warns Chile mining ministry", 3),
         mk(3, "AI", "Nvidia Jensen Huang sells shares Acme chipmaker board", 3),
         mk(4, "AI", "TSMC raises capex forecast", 4), mk(5, "AI", "Micron memory prices rise", 4),
         mk(6, "金屬", "Gold hits record high Kitco", 3)]
body = ("黃仁勳退出董事會【N1、N2】。\n\n"
        "Nvidia 執行長退出董事會【N1】。他也出售持股【N3】。TSMC 上調資本支出【N4】。美光記憶體價格上漲【N5】。黃金創高【N6】。")
out, rem = E._drop_mixed_and_misplaced(body, notes)
print(out); print(rem)
assert any("串了" in r["why"] for r in rem)
assert any("放錯" in r["why"] for r in rem)
assert "TSMC" in out and "黃金創高" not in out
# 同一事件合併保留
out2, rem2 = E._drop_mixed_and_misplaced("退出並出售【N1、N3】。", notes)
assert not rem2

# 影響只留高分
t = P._notes_text([("AI", notes)])
assert "可能影響：影響A　（重要度 5）" in t and "可能影響：無　（重要度 3）" in t

# 分段審稿
calls = []
def fake(prompt, n):
    calls.append(len(prompt)); assert len(prompt) <= 9000
    return "NONE"
G.A._REGISTRY["groq"] = (None, fake, "GROQ_API_KEY")
os.environ["GROQ_API_KEY"] = "x"
sents = [f"第{i}句內容很長" * 20 + f"【N{i % 6 + 1}】。" for i in range(60)]
nt = "\n".join(f"N{i}. " + "筆記" * 300 for i in range(1, 7))
fl, aud, st = G.audit_ai(sents, nt, "gemini")
print(len(calls), calls[:3], st, aud)
assert aud and aud["provider"] == "groq" and len(calls) == 4

# 英文
b, left = E._fix_english("格林ville 與 oil prices 上漲。")
assert "格林維爾" in b and "油價" in b, b

# 價格段落
rows = [{"sym": s, "chg21": 1.0, "kind": "etf", "state": "high" if s == "XLU" else "", "name": s, "sec": "x"} for s in
        ["SPY", "QQQ", "SMH", "UFO", "CIBR", "IYZ", "XLU", "XLE", "GLD", "COPX"]]
sp = PR.spoken({"rows": rows, "alerts": [], "stale": False})
print(sp)
assert "SMH" in sp and "XLE" not in sp and "XLU" not in sp and "UFO" not in sp
import types; sys.modules.setdefault("edge_tts", types.ModuleType("edge_tts")); import tts
assert tts.estimate_seconds("測試" * 100) == int(200 * 0.223)
print("ALL OK")
