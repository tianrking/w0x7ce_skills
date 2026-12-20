---
name: w0x7ce-xhs-browserless
description: "小紅書遠端 Browserless 圖文備選入口（無本機瀏覽器時使用）；支援獨立複製使用或搭配完整 SOP 倉庫執行規範檢查。"
---

# 小紅書圖文發布（備選：遠端 Browserless）

> **入口定位**：本 Skill 為**備選／無頭環境入口**。本機環境優先使用 `w0x7ce-post-to-rednote`。本目錄內以 **`scripts/publish.ts`（Bun/TypeScript）為主腳本**，支援多圖與目錄載入；`scripts/xhs_publish.py` 為單圖 Python 備用腳本。

## 使用模式

- **完整 SOP 倉庫內**：以此檔案目錄為 `SKILL_DIR`，專案根目錄為 `SKILL_DIR/../../..`。先閱讀根目錄 `rules.md`、`shared-rules.md` 及 `SKILL_DIR/../../rules.md`，執行 `python scripts/sop.py check-skill xiaohongshu w0x7ce-xhs-browserless` 確認狀態與指紋。
- **獨立使用（只複製本 Skill 目錄）**：本目錄腳本完全自包含，配置 `.env` 與本機 Cookie 後即可執行。

## 前置依賴與環境配置

- 必須自行設定環境變數 `XHS_WS_URL`（參考 `.env.example`，不內建任何預設伺服器或憑證）
- **登入工具**：Python 3 + `playwright`
- **主發布腳本（`scripts/publish.ts`）**：Bun + `playwright-core`
- **備用發布腳本（`scripts/xhs_publish.py`）**：Python 3 + `playwright`
- 選用變數：`XHS_STATE_FILE`、`XHS_COOKIE_FILE`、`XHS_SCREENSHOTS=1`

## 常用命令（相對 `SKILL_DIR`）

**1. 準備 Cookie 並登入保存會話狀態（僅在本機留存）：**

```bash
cp .env.example .env       # 填入自己的 XHS_WS_URL
cp cookies.txt.example cookies.txt  # 填入自己的 Cookie
python3 xhs_login.py --file
```

**2. 發布圖文（主腳本 `scripts/publish.ts`，預設僅預覽）：**

```bash
npx -y bun scripts/publish.ts --title "標題" --content "內容" --image ./photo.png
npx -y bun scripts/publish.ts --title "標題" --content "內容" --images ./photos/ --submit
```

**3. 備用單圖發布（Python `scripts/xhs_publish.py`）：**

```bash
python3 scripts/xhs_publish.py --title "標題" --content "內容" --image ./photo.png
python3 scripts/xhs_publish.py --title "標題" --content "內容" --image ./photo.png --submit
```

## 安全與驗收邊界

- `.env`、`cookies.txt`、`xhs_browser_state.json` 與除錯截圖必須只留在本機，嚴禁提交至 Git。
- 錯誤與日誌輸出避免列印完整端點憑證或 Cookie。
- 沒有明確發布授權不加 `--submit`；未在真實帳號驗證時如實說明。

## 延伸與參考

- 進階說明見 `README.md` 與歷史指南 `references/legacy-guide.md`。
- 擴充設定查找順序：工作專案 `.w0x7ce-skills/w0x7ce-xhs-browserless/EXTEND.md` → `~/.w0x7ce-skills/w0x7ce-xhs-browserless/EXTEND.md`。
