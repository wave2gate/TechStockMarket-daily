"""跨平台一鍵跑全部測試（Windows／Mac／Linux 通用，不依賴 bash）。
用法（在專案根目錄）：python tools/run_tests.py
做的事：在 scripts/ 目錄下依序執行 tests/test_*.py（與 GitHub Actions 的 Tests 相同），任何一個失敗就回傳非 0。
全部通過時最後一行是「全部通過」。失敗時只印每個失敗測試的最後 15 行，方便回報。
不會在專案裡留下 __pycache__（PYTHONDONTWRITEBYTECODE=1），所以跑完 git status 仍然乾淨。"""
import glob
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")


def main() -> int:
    # Windows 主控台常用非 UTF-8 編碼，印中文與符號會當掉；統一改成 UTF-8
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    tests = sorted(glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
    if not tests:
        print("找不到 tests/test_*.py")
        return 2
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    failed = []
    for t in tests:
        name = os.path.basename(t)
        r = subprocess.run([sys.executable, t], cwd=SCRIPTS, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=env)
        if r.returncode == 0:
            print(f"✅ {name}")
        else:
            failed.append(name)
            print(f"❌ {name}")
            tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-15:])
            print(tail)
    print("全部通過" if not failed else f"失敗 {len(failed)} 個：{', '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
