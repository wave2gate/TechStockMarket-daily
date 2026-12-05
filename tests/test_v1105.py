"""v1.10.5 基建檢查：版本一致、基建檔齊全、保護清單、無疑似金鑰。（不測播客內容；內容測試在 test_v1103／v1104）"""
import os, re, py_compile, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def rd(rel): return open(os.path.join(ROOT, rel), encoding="utf-8").read()

# 1. 版本一致：RELEASE = __version__ = EXPECT["version"]；EXPECT 其餘項目與各檔實際 __version__ 相同
vt = rd("scripts/version.py")
rel = re.search(r'RELEASE\s*=\s*"([^"]+)"', vt).group(1)
ver = re.search(r'__version__\s*=\s*"([^"]+)"', vt).group(1)
exp = dict(re.findall(r'"(\w+)":\s*"([^"]+)"', vt.split("EXPECT", 1)[1]))
assert rel == ver == exp["version"], (rel, ver, exp["version"])
bad = []
for stem, v in exp.items():
    m = re.search(r'__version__\s*=\s*"([^"]+)"', rd(f"scripts/{stem}.py"))
    if not m or m.group(1) != v:
        bad.append(f"{stem}: EXPECT {v} / 實際 {m.group(1) if m else '無'}")
assert not bad, "版本不一致（有檔案漏傳或傳到舊版）：" + "; ".join(bad)

# 2. 基建檔案齊全
need = ["AGENTS.md", "CLAUDE.md", "STATE.md", "TOOLS_LOG.md", "PROTECTED.sha256", "tests/test_protected.py",
        "tools/update_protected.py", "tools/make_review_packet.py", "docs/REVIEW_PROTOCOL.md", "docs/ROADMAP_2026-12.md",
        "docs/V2_DESIGN.md", ".github/copilot-instructions.md", ".cursor/rules/project.mdc", ".github/ISSUE_TEMPLATE/task-card.yml"]
missing = [n for n in need if not os.path.exists(os.path.join(ROOT, n))]
assert not missing, f"缺少：{missing}"
for n in ("CLAUDE.md", ".github/copilot-instructions.md", ".cursor/rules/project.mdc"):
    assert "AGENTS.md" in rd(n), f"{n} 沒有指向 AGENTS.md"

# 3. 保護清單恰好五個，AGENTS.md 有寫
prot = [l.split(None, 1)[1].strip() for l in rd("PROTECTED.sha256").splitlines() if l.strip() and not l.startswith("#")]
want = ["scripts/guard.py", "scripts/numcheck.py", "scripts/main.py", "scripts/market.py", "scripts/publish.py"]
assert sorted(prot) == sorted(want), prot
ag = rd("AGENTS.md")
assert all(w in ag for w in want), "AGENTS.md 沒列出全部受保護檔案"

# 4. 審稿包腳本可編譯
py_compile.compile(os.path.join(ROOT, "tools", "make_review_packet.py"), doraise=True)

# 5. repo 內不得有疑似金鑰（文字檔；排除 feed 與佇列）
SECRET = re.compile(r"AIza[0-9A-Za-z_-]{20,}|gsk_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY")
hits = []
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
    for f in files:
        if f in ("feed.xml", "episodes_queue.json") or not f.endswith((".py", ".md", ".yml", ".yaml", ".mdc", ".sha256", ".txt", ".json")):
            continue
        p = os.path.join(base, f)
        try:
            if SECRET.search(open(p, encoding="utf-8", errors="ignore").read()):
                hits.append(os.path.relpath(p, ROOT))
        except Exception:
            pass
assert not hits, f"疑似金鑰：{hits}（請立即撤換並移除）"
print("ALL OK（v1.10.5 基建檢查）")
