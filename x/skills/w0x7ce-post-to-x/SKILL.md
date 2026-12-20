---
name: w0x7ce-post-to-x
description: "透過本機 Chrome CDP 發布 X 文字、圖片、影片與長文；支援獨立複製使用或搭配完整 SOP 倉庫執行規範檢查。"
---

# X 文字、圖片、影片與長文

## 使用模式

- **完整 SOP 倉庫內**：以此檔案目錄為 `SKILL_DIR`，專案根目錄為 `SKILL_DIR/../../..`。先閱讀根目錄 `rules.md`、`shared-rules.md` 及 `SKILL_DIR/../../rules.md`，執行 `python scripts/sop.py check-skill x w0x7ce-post-to-x` 確認狀態與指紋。
- **獨立使用（只複製本 Skill 目錄）**：本目錄腳本完全自包含，可直接按下方前置條件與命令執行；仍須遵守「預覽與發布分開、明確授權才加 `--submit`」原則。

## 前置依賴

- [Bun](https://bun.sh)（可透過 `npx -y bun` 呼叫）
- 本機 Chrome / Chromium（登入態儲存在獨立 Profile 目錄，不寫入 Git）

## 常用命令（相對 `SKILL_DIR`）

**1. 一般貼文 / 圖文（最多 4 張圖，預設僅預覽）：**

```bash
npx -y bun scripts/x-browser.ts "貼文內容" --image ./photo.png
# 明確獲准發布後再加 --submit
npx -y bun scripts/x-browser.ts "貼文內容" --image ./a.png --image ./b.png --submit
```

**2. 影片貼文（mp4/mov/webm，預設僅預覽）：**

```bash
npx -y bun scripts/x-video.ts --video ./clip.mp4 "配文"
npx -y bun scripts/x-video.ts --video ./clip.mp4 "配文" --submit
```

**3. 長文（Markdown，預設僅草稿）：**

```bash
npx -y bun scripts/x-article.ts article.md
npx -y bun scripts/x-article.ts article.md --title "自訂標題" --cover ./cover.jpg --submit
```

通用選項：`--profile <dir>` 指定 Chrome Profile 目錄；`--help` 查看完整說明。

## 安全與驗收邊界

- 先核對目標帳號、內容、媒體順序與當次授權；沒有明確發布授權不加 `--submit`。
- 執行結果須區分「本機填入」「平台草稿保存」「公開發布」；未在真實帳號驗證時如實說明。
- 平台額度、長文資格與頁面 UI 可能變動，使用時需現場核對。

## 延伸與參考

- 進階說明見 `references/regular-posts.md`、`references/articles.md` 與歷史指南 `references/legacy-guide.md`。
- 擴充設定查找順序：工作專案 `.w0x7ce-skills/w0x7ce-post-to-x/EXTEND.md` → `~/.w0x7ce-skills/w0x7ce-post-to-x/EXTEND.md`。
- `scripts/copy-to-clipboard.ts` 與倉庫真源 `shared/scripts/copy-to-clipboard.ts` 保持同步，修改共用工具後請執行 `python scripts/sync_shared_scripts.py --apply`。
