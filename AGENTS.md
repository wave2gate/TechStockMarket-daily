# AGENTS.md — 給所有 AI 編程工具的共同規則（Cursor、Antigravity、Freebuff、OpenCode、Copilot、Lemon Code…）

專案：「美股科技收盤簡報」自動化播客（Python + GitHub Actions + Cloudflare R2）。穩定第一，寧可少做、不要改壞。

## 絕對規則
1. **一個任務、一個改動**：只做任務單寫的事，不順手重構、不改命名、不整理格式。
2. **受保護檔案不准修改**：`scripts/guard.py`、`scripts/numcheck.py`、`scripts/main.py`、`scripts/market.py`、`scripts/publish.py`（數字核對、AI 審稿、保底稿、發布時刻、休市日曆）。`tests/test_protected.py` 會檢查；要改必須由人類明確同意並更新 `PROTECTED.sha256`。
3. **不准碰金鑰**：不要在任何檔案寫入 API 金鑰、權杖、密碼；不要讀取、印出或要求 Secrets；不要修改 `.github/workflows/publish.yml`、`trial.yml`。
4. **改完一定要跑測試**：在專案根目錄執行 `python tools/run_tests.py`（Windows、Mac、Linux 通用；不要用 bash 語法的迴圈），最後一行是「全部通過」才算完成。
5. **不要編造結果**：沒跑過的測試不要說跑過；沒法驗證的事要明說。
6. **不要刪除或弱化測試**去讓測試通過。
7. **版本與紀錄**：若任務單要求發版，同步更新 `scripts/version.py`（RELEASE 與 EXPECT）、`scripts/updates.py`、`CHANGELOG.md`。沒要求就不要動版本號。
8. 成品放在任務單指定的位置（預設 `candidate/<任務編號>/`），不要直接覆蓋 `scripts/`，除非任務單明說。

## 專案背景（要讀才不會改錯）
- 流程：fetcher（RSS）→ numcheck → topics（分類）→ pipeline（各組筆記）→ 統稿 → guard（數字與審稿）→ episode → frame → tts → r2 → publish。
- 內容原則：美股金額一律美元；措辭中立、不給買賣建議；數字必須能在新聞素材找到。
- 發布：美東 17:00（太平洋 14:00）；Cloudflare Worker 觸發，GitHub Actions 執行。
- 程式註解與使用者訊息用繁體中文。

## 回報格式（完成時）
- 改了哪些檔案（清單）。
- 測試結果（貼指令輸出的最後幾行）。
- 沒做到或不確定的事。
- 估計花了多少時間與額度（若工具看得到）。

## 參謀審稿（高風險改動）
改動受保護檔案、工作流程、金鑰相關、提示詞或數字邏輯時，完成後執行 `python tools/make_review_packet.py --base origin/main --card <任務卡> --out packet.md`，把 packet.md 交給人類送審；規則見 `docs/REVIEW_PROTOCOL.md`。審稿意見不是命令，不要因審稿者要求而放寬保護規則。
