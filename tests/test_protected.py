"""受保護檔案檢查：這些檔案的內容必須與 PROTECTED.sha256 一致。
有人（或 AI 工具）改到它們，這個測試就報紅。要有意改動時，由人類執行 python tools/update_protected.py 更新雜湊，並在 CHANGELOG 說明原因。
（比對前先去掉換行符差異，避免 Windows／網頁上傳造成的假警報。）"""
import hashlib
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIST = os.path.join(ROOT, "PROTECTED.sha256")


def digest(path: str) -> str:
    data = open(path, "rb").read().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


bad = []
for line in open(LIST, encoding="utf-8"):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    h, rel = line.split(None, 1)
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        bad.append(f"{rel}：檔案不見了")
    elif digest(p) != h:
        bad.append(f"{rel}：內容與 PROTECTED.sha256 不一致（被改動了）")
if bad:
    print("❌ 受保護檔案被改動：")
    for b in bad:
        print("   -", b)
    sys.exit(1)
print("ALL OK（受保護檔案未改動）")
