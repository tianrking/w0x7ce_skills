---
name: w0x7ce-post-to-tencent-docs
description: "透過本機 Chrome CDP 建立並寫入騰訊文件文字文件；支援獨立複製使用或搭配完整 SOP 倉庫執行規範檢查。"
---

# 騰訊文件文字文件

## 使用模式

- **完整 SOP 倉庫內**：以此檔案目錄為 `SKILL_DIR`，專案根目錄為 `SKILL_DIR/../../..`。先閱讀根目錄 `rules.md`、`shared-rules.md` 及 `SKILL_DIR/../../rules.md`，執行 `python scripts/sop.py check-skill tencent-docs w0x7ce-post-to-tencent-docs` 確認狀態與指紋。
- **獨立使用（只複製本 Skill 目錄）**：本目錄腳本完全自包含，可直接按下方前置條件與命令執行。

## 前置依賴

- [Bun](https://bun.sh)（可透過 `npx -y bun` 呼叫）
- 本機 Chrome / Chromium / Edge（可透過 `TENCENT_DOCS_CHROME_PATH` 指定執行檔路徑）
- 預設登入 Profile：`~/.local/share/tencent-docs-browser-profile`（或以 `--profile <dir>` 指定）

## 常用命令（相對 `SKILL_DIR`）

```bash
# 建立並填入內容，完成後關閉瀏覽器
npx -y bun scripts/tencent-docs-browser.ts --title "文件標題" --content "正文內容"

# 完成後保留瀏覽器視窗以便人工檢查或手動調整權限
npx -y bun scripts/tencent-docs-browser.ts --title "文件標題" --content "正文內容" --submit
```

執行 `npx -y bun scripts/tencent-docs-browser.ts --help` 查看完整選項。

## 重要副作用與驗收邊界

- **本腳本即使不傳 `--submit`，仍可能建立並寫入自動保存的雲端文件**；不可描述為無副作用的純本機預覽。
- `--submit` 僅代表保留瀏覽器視窗，**不代表**已完成分享設定、開放權限或協作邀請。
- 本地準備、雲端寫入、重新開啟確認保存與分享權限必須分別回報；未驗證項目如實說明。

## 延伸與參考

- 歷史背景見 `references/legacy-guide.md`。
- 擴充設定查找順序：工作專案 `.w0x7ce-skills/w0x7ce-post-to-tencent-docs/EXTEND.md` → `~/.w0x7ce-skills/w0x7ce-post-to-tencent-docs/EXTEND.md`。
- `scripts/cdp.ts` 與倉庫真源 `shared/scripts/cdp.ts.tmpl` 保持同步，修改共用工具後請執行 `python scripts/sync_shared_scripts.py --apply`。
