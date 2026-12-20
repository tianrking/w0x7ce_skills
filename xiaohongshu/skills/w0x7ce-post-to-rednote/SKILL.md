---
name: w0x7ce-post-to-rednote
description: "小紅書圖文筆記主推入口（本機 Chrome CDP）；支援獨立複製使用或搭配完整 SOP 倉庫執行規範檢查。"
---

# 小紅書圖文發布（主推：本機 Chrome CDP）

> **入口定位**：本 Skill 為小紅書圖文的**主推入口**（登入態留在你本機，不依賴遠端瀏覽器服務）。僅在無本機瀏覽器／CI 環境時才改用備選 Skill `w0x7ce-xhs-browserless`。

## 使用模式

- **完整 SOP 倉庫內**：以此檔案目錄為 `SKILL_DIR`，專案根目錄為 `SKILL_DIR/../../..`。先閱讀根目錄 `rules.md`、`shared-rules.md` 及 `SKILL_DIR/../../rules.md`，執行 `python scripts/sop.py check-skill xiaohongshu w0x7ce-post-to-rednote` 確認狀態與指紋。
- **獨立使用（只複製本 Skill 目錄）**：本目錄腳本完全自包含，可直接按下方前置條件與命令執行；仍須遵守「預覽與發布分開、明確授權才加 `--submit`」原則。

## 前置依賴

- [Bun](https://bun.sh)（可透過 `npx -y bun` 呼叫）
- 本機 Chrome / Chromium / Edge（可透過 `REDNOTE_BROWSER_CHROME_PATH` 指定執行檔路徑）
- 預設登入 Profile：`~/.local/share/rednote-browser-profile`（或以 `--profile <dir>` 指定）

## 常用命令（相對 `SKILL_DIR`）

```bash
# 單圖或多圖預覽（預設不發布）
npx -y bun scripts/rednote-browser.ts --title "標題" --content "內容" --image ./photo.png
npx -y bun scripts/rednote-browser.ts --title "標題" --content "內容" --image ./1.png --image ./2.png

# 從 Markdown 與圖片資料夾讀取，並明確授權發布
npx -y bun scripts/rednote-browser.ts --markdown article.md --images ./photos/ --submit
```

可選參數：`--topic <text>`（話題）、`--profile <dir>`、`--help`。

## 安全與驗收邊界

- 發布前核對帳號、標題、正文、圖片順序（1-9 張）與當次授權；沒有明確發布授權不加 `--submit`。
- 執行結果須區分「本機填入」「草稿保存」「公開發布」；未做真實帳號驗證時如實說明。
- `scripts/archive/` 中的 `explore.ts`、`auto-explore.ts`、`deep-explore.ts` 僅為歷史 UI 探索除錯腳本，不參與日常發布。

## 延伸與參考

- 歷史背景見 `references/legacy-guide.md`。
- 擴充設定查找順序：工作專案 `.w0x7ce-skills/w0x7ce-post-to-rednote/EXTEND.md` → `~/.w0x7ce-skills/w0x7ce-post-to-rednote/EXTEND.md`。
- `scripts/cdp.ts` 與 `scripts/copy-to-clipboard.ts` 與倉庫真源 `shared/scripts/` 保持同步，修改共用工具後請執行 `python scripts/sync_shared_scripts.py --apply`。
