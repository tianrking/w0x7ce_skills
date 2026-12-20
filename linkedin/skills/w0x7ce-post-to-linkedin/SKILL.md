---
name: w0x7ce-post-to-linkedin
description: "透過本機 Chrome CDP 發布 LinkedIn 文字與圖片貼文；支援獨立複製使用或搭配完整 SOP 倉庫執行規範檢查。"
---

# LinkedIn 文字與圖片貼文

## 使用模式

- **完整 SOP 倉庫內**：以此檔案目錄為 `SKILL_DIR`，專案根目錄為 `SKILL_DIR/../../..`。先閱讀根目錄 `rules.md`、`shared-rules.md` 及 `SKILL_DIR/../../rules.md`，執行 `python scripts/sop.py check-skill linkedin w0x7ce-post-to-linkedin` 確認狀態與指紋。
- **獨立使用（只複製本 Skill 目錄）**：本目錄腳本完全自包含，可直接按下方前置條件與命令執行；仍須遵守「預覽與發布分開、明確授權才加 `--submit`」原則。

## 前置依賴

- [Bun](https://bun.sh)（可透過 `npx -y bun` 呼叫）
- 本機 Chrome / Chromium / Edge（可透過 `LINKEDIN_BROWSER_CHROME_PATH` 指定執行檔路徑）
- 預設登入 Profile：`~/.local/share/linkedin-browser-profile`（或以 `--profile <dir>` 指定）

## 常用命令（相對 `SKILL_DIR`）

```bash
# 僅預覽（填入內容但不發布）
npx -y bun scripts/linkedin-browser.ts "貼文內容"
npx -y bun scripts/linkedin-browser.ts "貼文內容" --image ./photo.jpg

# 明確獲准發布後再加 --submit
npx -y bun scripts/linkedin-browser.ts "貼文內容" --image ./photo.jpg --submit
```

執行 `npx -y bun scripts/linkedin-browser.ts --help` 查看完整選項。

## 安全與驗收邊界

- 先核對登入身分（個人帳號或組織頁面）、內容、媒體順序與當次發布授權。
- 執行結果須區分「本機填入」「平台保存」「公開發布」；未在真實帳號驗證時如實說明。
- 頁面 UI、按鈕文字與媒體限制可能變動，使用時需現場核對。

## 延伸與參考

- 歷史背景見 `references/legacy-guide.md`。
- 擴充設定查找順序：工作專案 `.w0x7ce-skills/w0x7ce-post-to-linkedin/EXTEND.md` → `~/.w0x7ce-skills/w0x7ce-post-to-linkedin/EXTEND.md`。
- `scripts/cdp.ts` 與倉庫真源 `shared/scripts/cdp.ts.tmpl` 保持同步，修改共用工具後請執行 `python scripts/sync_shared_scripts.py --apply`。
