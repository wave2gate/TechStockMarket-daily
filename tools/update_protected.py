"""有意改動受保護檔案之後，由人類執行：python tools/update_protected.py
會重新計算 PROTECTED.sha256。請同時在 CHANGELOG 寫下為什麼要改。"""
import hashlib
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FILES = ["scripts/guard.py", "scripts/numcheck.py", "scripts/main.py", "scripts/market.py", "scripts/publish.py"]
lines = ["# 受保護檔案雜湊（sha256，已去除換行符差異）。由 tools/update_protected.py 產生。"]
for rel in FILES:
    data = open(os.path.join(ROOT, rel), "rb").read().replace(b"\r\n", b"\n")
    lines.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
open(os.path.join(ROOT, "PROTECTED.sha256"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("已更新 PROTECTED.sha256")
