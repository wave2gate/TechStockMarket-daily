"""產生「審稿包」給外部 AI 參謀（Grok、ChatGPT、Gemini…）或給 Claude 審：
把任務卡、改動清單、高風險檔案標記、測試結果、diff 放進一份 Markdown，貼給審稿者即可。
用法：python tools/make_review_packet.py [--base origin/main] [--card tasks/W3.md] [--out packet.md] [--max-chars 30000]
不會修改任何檔案；不含金鑰（若 diff 內出現疑似金鑰會直接中止）。"""
import argparse, glob, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HIGH = ["scripts/guard.py", "scripts/numcheck.py", "scripts/main.py", "scripts/market.py", "scripts/publish.py", ".github/workflows/", "PROTECTED.sha256", "tests/test_protected.py"]
NOISE = ("feed.xml", "episodes_queue.json", "CHANGELOG.md")  # 機器人與紀錄檔：不放進 diff，只在清單提一下
SECRET = re.compile(r"AIza[0-9A-Za-z_-]{20,}|gsk_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY")

PROMPT = """## 給審稿者的指示（請照格式回覆，不要寫別的）
你是獨立審稿人，只讀、不改。依下面格式回覆：
VERDICT: PASS | CHANGES | BLOCK
RISKS（最多 3 條，每條要有：檔案/函式 → 會在什麼輸入下出什麼錯；能寫成一個可重現的測試案例最好）
CHECKS（你確認過的事，最多 5 條）
UNKNOWN（你無法判斷、需要更多資料的事）
規則：BLOCK 必須附「可重現的失敗案例」，否則只能給 CHANGES；不要因為風格偏好給 CHANGES；
高風險檔案（見下表）被改動時，要特別檢查：數字核對是否被放寬、AI 稽核或保底稿是否被繞過、發布時間與休市日曆是否變動、是否碰到金鑰。"""


def sh(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--card")
    ap.add_argument("--out")
    ap.add_argument("--max-chars", type=int, default=40000)
    a = ap.parse_args()

    names = sh(["git", "diff", "--name-only", a.base]).stdout.split()
    new = sh(["git", "ls-files", "-o", "--exclude-standard"]).stdout.split()
    new = [n for n in new if "__pycache__" not in n]
    allf = sorted(set(names) | set(new))
    skipped = [f for f in allf if f in NOISE]
    files = [f for f in allf if f not in NOISE]
    if not files:
        print("沒有任何改動可審。"); return 1
    is_high = lambda f: any(f == h or (h.endswith("/") and f.startswith(h)) for h in HIGH)
    high = [f for f in files if is_high(f)]

    out = ["# 審稿包", ""]
    if a.card and os.path.exists(os.path.join(ROOT, a.card)):
        out += ["## 任務卡", open(os.path.join(ROOT, a.card), encoding="utf-8").read().strip(), ""]
    out += ["## 改動清單", sh(["git", "diff", "--stat", a.base]).stdout.strip() or "(只有新增檔案)"]
    if skipped:
        out += ["", "（以下為機器人/紀錄檔，未列入 diff：" + ", ".join(skipped) + "）"]
    if new:
        out += ["", "新增（未追蹤）檔案：" + ", ".join(new)]
    out += ["", "## 高風險檔案是否被改動", ("⚠️ 是：" + ", ".join(high)) if high else "否（未動 guard / numcheck / main / market / publish / workflows / 保護檔）", ""]

    out += ["## 測試結果"]
    tests = sorted(glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
    cwd = os.path.join(ROOT, "scripts") if os.path.isdir(os.path.join(ROOT, "scripts")) else ROOT
    for t in tests:
        r = subprocess.run([sys.executable, t], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-8:])
        out += [f"- {'✅' if r.returncode == 0 else '❌'} {os.path.basename(t)}", "```", tail, "```"]
    out += [""]

    out += ["## Diff（高風險檔案在前；每檔最多 6000 字）"]
    rest = [f for f in files if f not in high]
    rest.sort(key=lambda f: (0 if f.startswith("scripts/") else 1 if f.startswith("tests/") else 2, f))
    order = high + rest
    for f in order:
        d = sh(["git", "diff", a.base, "--", f]).stdout
        if not d and f in new:
            p = os.path.join(ROOT, f)
            try:
                d = "(新檔案)\n" + open(p, encoding="utf-8").read()
            except Exception:
                d = "(新檔案，無法以文字讀取)"
        if len(d) > 6000:
            d = d[:6000] + "\n…（已截斷）"
        out += [f"### {f}" + ("  ⚠️高風險" if f in high else ""), "```diff", d.rstrip(), "```"]
    out += ["", PROMPT]
    text = "\n".join(out)
    if SECRET.search(text):
        print("❌ 審稿包裡出現疑似金鑰，已中止。請先處理。"); return 2
    if len(text) > a.max_chars:
        text = text[: a.max_chars] + "\n…（審稿包超過上限已截斷；請改審較小的改動，或分檔審）\n\n" + PROMPT
    if a.out:
        open(os.path.join(ROOT, a.out) if not os.path.isabs(a.out) else a.out, "w", encoding="utf-8").write(text)
        print(f"已寫入 {a.out}（{len(text)} 字）；高風險檔案：{len(high)} 個")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
