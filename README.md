# w0x7ce Skills｜個人 SOP 與多平台工作流程

繁體中文 · [English](README.en.md) · [接手指南](docs/agent-handoff.md) · [遷移記錄](docs/migration.md) · [驗證記錄](docs/verification.md)

這是一套以 **rules 驅動、可驗證、可獨立複用** 的個人 SOP 與多平台 Agent Skill 倉庫。人先用自然語言描述目標與品質標準，確認具體版本後再沉澱為 Skill、模板與腳本；每個發布類 Skill 皆已自包含，既可單獨複製給其他 Agent 使用，也可透過本倉庫的 Python 工具統一安裝、校驗與同步。

```text
實際任務 → rules 草案 → 人確認（SHA-256 指紋） → Skill 實作與驗證
                                                          ↓
                              本機 commit → 同步已授權全域目標（Codex / Claude Code）
```

---

## 目錄結構

```text
w0x7ce_skills/
├── AGENTS.md / CLAUDE.md              Agent 閱讀入口
├── rules.md                           SOP 建立與維護總規範
├── shared-rules.md                    跨平台共同品質要求
├── skills/
│   └── personal-sop-maintainer/       根維護入口 Skill（$personal-sop-maintainer）
├── shared/
│   └── scripts/                       共用輔助腳本唯一真源
│       ├── cdp.ts.tmpl                Chrome CDP / 瀏覽器探測範本
│       └── copy-to-clipboard.ts       跨平台剪貼簿工具
├── scripts/
│   ├── sop.py                         規範 init / draft / approve / record-skill / status / check-skill
│   ├── install.py                     安裝根維護入口與登記全域同步目標
│   ├── sync.py                        從已提交 Git 快照同步已確認子 Skill
│   ├── finish.py                      驗證 → 限定檔案 commit → 同步
│   ├── sync_shared_scripts.py         同步並校驗 shared/scripts/ 到各獨立 Skill
│   ├── check.py                       結構、frontmatter、清單、Python 語法與共用腳本一致性檢查
│   ├── check_typescript.py            透過 Bun 轉譯全部 .ts（不執行瀏覽器操作）
│   └── locks.py                       並發操作檔案鎖
├── x/                                 X（文字、圖片、影片、長文）
│   ├── rules.md / state.json / skills-state.json
│   └── skills/w0x7ce-post-to-x/
├── linkedin/                          LinkedIn（文字、圖片貼文）
│   ├── rules.md / state.json / skills-state.json
│   └── skills/w0x7ce-post-to-linkedin/
├── xiaohongshu/                       小紅書（本機 Chrome 主推／Browserless 備選）
│   ├── rules.md / state.json / skills-state.json
│   └── skills/
│       ├── w0x7ce-post-to-rednote/    主推入口（探索腳本歸檔於 scripts/archive/）
│       └── w0x7ce-xhs-browserless/    備選入口（無本機瀏覽器／遠端 CDP）
├── tencent-docs/                      騰訊文件（文字文件建立與寫入）
│   ├── rules.md / state.json / skills-state.json
│   └── skills/w0x7ce-post-to-tencent-docs/
├── wechat-official-account/           微信公眾號（寫作、排版、封面與來源包）
│   ├── rules.md / state.json / skills-state.json / validation.json
│   └── skills/w0x7ce-wechat-official-account/
├── vps/                               新 VPS 初始化與網路工具預裝
│   ├── rules.md / state.json / skills-state.json / validation.json
│   └── skills/vps-initialize/
├── docs/                              接手指南、Skill 目錄、遷移與驗證記錄
├── tests/                             離線單元測試（32 項）與素材
├── .github/workflows/verify.yml       Ubuntu / Windows CI 檢查
└── .claude-plugin/marketplace.json    Claude Code Marketplace 定義
```

---

## Skill 總覽與目前狀態

目前全部 **6 個領域、7 個子 Skill + 1 個根維護入口** 皆為 `approved` / `current`（結構檢查與離線測試通過；真實帳號線上發布與新伺服器實機部署仍須依當次授權另外驗證）。

| 領域 | Skill | 定位 | 主要腳本 | 前置依賴 / 環境變數 | 狀態 |
|---|---|---|---|---|---|
| 維護入口 | [`personal-sop-maintainer`](skills/personal-sop-maintainer/SKILL.md) | 根入口 | `scripts/locate_sop.py` | Python 3.10+、Git（僅標準庫） | 維護入口 |
| X | [`w0x7ce-post-to-x`](x/skills/w0x7ce-post-to-x/SKILL.md) | 主入口 | `scripts/x-browser.ts`、`x-video.ts`、`x-article.ts` | Bun、本機 Chrome | `approved` / `current` |
| LinkedIn | [`w0x7ce-post-to-linkedin`](linkedin/skills/w0x7ce-post-to-linkedin/SKILL.md) | 主入口 | `scripts/linkedin-browser.ts` | Bun、Chrome/Edge；可設 `LINKEDIN_BROWSER_CHROME_PATH` | `approved` / `current` |
| 小紅書 | [`w0x7ce-post-to-rednote`](xiaohongshu/skills/w0x7ce-post-to-rednote/SKILL.md) | **主推**（本機 Chrome） | `scripts/rednote-browser.ts`（除錯腳本在 `scripts/archive/`） | Bun、Chrome/Edge；可設 `REDNOTE_BROWSER_CHROME_PATH` | `approved` / `current` |
| 小紅書 | [`w0x7ce-xhs-browserless`](xiaohongshu/skills/w0x7ce-xhs-browserless/SKILL.md) | **備選**（遠端無頭） | 主：`scripts/publish.ts`；備：`scripts/xhs_publish.py`；登入：`xhs_login.py` | 必填 `XHS_WS_URL`；Python `playwright`；Bun + `playwright-core` | `approved` / `current` |
| 騰訊文件 | [`w0x7ce-post-to-tencent-docs`](tencent-docs/skills/w0x7ce-post-to-tencent-docs/SKILL.md) | 主入口 | `scripts/tencent-docs-browser.ts` | Bun、Chrome/Edge；可設 `TENCENT_DOCS_CHROME_PATH` | `approved` / `current` |
| 微信公眾號 | [`w0x7ce-wechat-official-account`](wechat-official-account/skills/w0x7ce-wechat-official-account/SKILL.md) | 主入口 | `render_markdown.py`、`package_article.py`、可選 `push_wechat_draft.py` | Python 3.10+（僅標準庫；草稿 API 需 `WECHAT_APP_ID`/`WECHAT_APP_SECRET`） | `approved` / `current` |
| VPS | [`vps-initialize`](vps/skills/vps-initialize/SKILL.md) | 主入口 | `scripts/bootstrap-vps.sh`、`preinstall-network-tools.sh` | Ubuntu/Debian + systemd（amd64/arm64） | `approved` / `current` |

> **安全提醒**：`tencent-docs` 即使不傳 `--submit`，仍可能建立並寫入自動保存的雲端文件；`--submit` 僅代表保留瀏覽器視窗，不等於已調整分享權限。所有社群發布工具預設為預覽/草稿模式，明確授權才加 `--submit`。

---

## 三種使用方式

### 方式一：獨立複製單一 Skill（最輕量，適合分享給他人）

所有發布類 Skill 的 `scripts/` 已內建自包含的共用輔助腳本（`cdp.ts`、`copy-to-clipboard.ts`），**不依賴上層倉庫目錄**。直接將對應的 `<domain>/skills/<skill-name>/` 整個資料夾複製到 Codex、Claude Code、Cursor 等工具的 skills 目錄即可按該目錄 `SKILL.md` 中的「獨立使用」章節執行。

### 方式二：在完整倉庫內直接使用

```sh
git clone https://github.com/tianrking/w0x7ce_skills.git
cd w0x7ce_skills
python3 scripts/sop.py status
python3 scripts/sop.py check-skill x w0x7ce-post-to-x
```

第一次交給 Agent 時，讓它先讀 [AGENTS.md](AGENTS.md) 與 [docs/agent-handoff.md](docs/agent-handoff.md)，只載入當次任務需要的領域規範與 Skill。

### 方式三：全域安裝與自動同步（推薦長期維護）

需要 Python 3.10+ 與 Git（管理腳本只使用 Python 標準庫）。請將倉庫 clone 到長期保存的路徑：

**Codex：**

```sh
git clone https://github.com/tianrking/w0x7ce_skills.git
cd w0x7ce_skills
python3 scripts/install.py --agent codex --scope user --with-guidance
python3 scripts/install.py --agent codex --scope user --with-guidance --apply
python3 scripts/sync.py --apply
```

- 第一條 `install.py` 僅預覽；加 `--apply` 後會把根入口安裝到 `~/.agents/skills/personal-sop-maintainer/`，並在 `~/.codex/AGENTS.md`（跟隨 `CODEX_HOME`）加入自有閱讀區塊，保留既有內容。省略 `--with-guidance` 可只安裝 Skill。
- `sync.py --apply` 會從已提交 Git 快照同步**全部已確認且指紋有效**的子 Skill。安裝副本指向本倉庫作為唯一維護來源，請長期保留 checkout。
- 呼叫維護入口使用 `$personal-sop-maintainer`；既有對話可能需要重新讀取指令或重開。

從舊版 SOP 倉庫遷移時：

```sh
python3 scripts/install.py --agent codex --scope user --with-guidance --migrate-from /path/to/old-sop --apply
```

**Claude Code（Python 同步或 Marketplace）：**

```sh
python3 scripts/install.py --agent claude --scope user --with-guidance --apply
python3 scripts/sync.py --apply
```

亦可透過 Claude Code Marketplace 安裝（插件快取不會自動登記到 Python 同步器，且不要在同一宿主重複安裝同名入口）：

```text
/plugin marketplace add tianrking/w0x7ce_skills
/plugin install sop-maintenance@w0x7ce-skills
```

`.claude-plugin/marketplace.json` 提供三個群組：`sop-maintenance`、`publishing-skills`（含 X / LinkedIn / 小紅書雙入口 / 騰訊文件 / 微信公眾號）、`infrastructure-skills`（VPS 初始化）。

---

## 各平台常用命令速查

以下範例皆以各 Skill 目錄（`SKILL_DIR`）為基準；詳細參數以各腳本 `--help` 與對應 `SKILL.md` 為準。

**X（文字 / 圖文 / 影片 / 長文）：**

```bash
npx -y bun scripts/x-browser.ts "貼文內容" --image ./photo.png           # 僅預覽，加 --submit 發布
npx -y bun scripts/x-video.ts --video ./clip.mp4 "配文"                 # 影片貼文（mp4/mov/webm）
npx -y bun scripts/x-article.ts article.md --cover ./cover.jpg          # 長文（預設草稿）
```

**LinkedIn（文字 / 圖片）：**

```bash
npx -y bun scripts/linkedin-browser.ts "貼文內容" --image ./photo.jpg   # 僅預覽，加 --submit 發布
```

**小紅書（主推：本機 Chrome CDP）：**

```bash
npx -y bun scripts/rednote-browser.ts --title "標題" --content "內容" --image ./photo.png
npx -y bun scripts/rednote-browser.ts --markdown article.md --images ./photos/ --submit
```

**小紅書（備選：遠端 Browserless，需先設定 `.env` 的 `XHS_WS_URL` 與本機 `cookies.txt`）：**

```bash
python3 xhs_login.py --file
npx -y bun scripts/publish.ts --title "標題" --content "內容" --images ./photos/          # 主腳本
python3 scripts/xhs_publish.py --title "標題" --content "內容" --image ./photo.png       # 單圖備用
```

**騰訊文件：**

```bash
npx -y bun scripts/tencent-docs-browser.ts --title "文件標題" --content "正文內容"
npx -y bun scripts/tencent-docs-browser.ts --title "文件標題" --content "正文內容" --submit  # 保留視窗
```

**微信公眾號（一鍵渲染 3 套主題 + 獨立 HTML 複製頁 + 可搬移來源 ZIP）：**

```bash
# 直接從 article.md 渲染並打包（主題：editorial / tech / minimal）
python3 scripts/package_article.py \
  --source /path/to/article-dir \
  --cover images/cover.png \
  --output /path/to/delivery-dir \
  --render-md --theme editorial

# 可選：離線預演推送草稿箱（加 --apply 且設 WECHAT_APP_ID / WECHAT_APP_SECRET 才實際呼叫 draft/add）
python3 scripts/push_wechat_draft.py \
  --source /path/to/article-dir \
  --cover images/cover.png \
  --render-md --theme editorial
```

預設會執行零依賴**輕量一致性校驗**（比對 `article.md` 與 `body.html` 的圖片集合、外鏈 URL 集合與正文長度比例 ≥ 0.70），並把校驗摘要寫入 `manifest.json`。如屬刻意差異，可加 `--skip-consistency-check`；另詳見 [delivery.md](wechat-official-account/skills/w0x7ce-wechat-official-account/references/delivery.md) 與 [draft-api.md](wechat-official-account/skills/w0x7ce-wechat-official-account/references/draft-api.md)。

**VPS 初始化（僅在明確授權部署某台新伺服器時執行）：**

```bash
bash bootstrap-vps.sh --host SERVER_HOST
# 若當次明確省略 Cloudflare Tunnel / WARP / Tailscale 的僅預裝：
bash bootstrap-vps.sh --host SERVER_HOST --skip-network-preinstall
```

`bootstrap-vps.sh` 需與 `preinstall-network-tools.sh` 放在同一目錄；Hysteria2 與 mieru 認證密碼皆在部署時以 `secrets.token_hex(24)` 隨機產生，不包含任何硬編碼密碼。

---

## 維護規範與同步共用腳本

### 1. 修改規範與更新指紋

```sh
python3 scripts/sop.py status
python3 scripts/sop.py init new-platform           # 建立新領域草案
python3 scripts/sop.py draft existing-platform     # 建立 rules.draft.md，保留現行規範

# 僅在使用者明確確認該版本規範後執行：
python3 scripts/sop.py approve <domain> --evidence "明確確認依據"
# 驗證 Skill 並記錄完整資源 SHA-256 指紋：
python3 scripts/sop.py record-skill <domain> <skill-name>
```

> 指紋機制用於偵測漂移，不是人類身分驗證。Agent 不得捏造確認依據，也不能把沉默或一次性要求當成新規範批准。

### 2. 修改共用輔助腳本（`shared/scripts/`）

`cdp.ts.tmpl` 與 `copy-to-clipboard.ts` 以 `shared/scripts/` 為唯一真源，各獨立 Skill 保留同步副本：

```sh
python3 scripts/sync_shared_scripts.py          # 僅檢查是否一致
python3 scripts/sync_shared_scripts.py --apply  # 同步到所有對應 Skill
```

### 3. 驗證、限定提交與同步

```sh
python3 scripts/finish.py --message "Describe the change" --files path/to/file1 path/to/file2
```

- 必須明確列出本次變更檔案（不可用目錄代替）。
- `finish.py` 會依序執行結構檢查與離線測試 → 限定路徑 `git commit`（保留其他暫存內容，**不自動 push**）→ 同步 `.local/installations.json` 中已登記的目標。
- 若同步失敗但 commit 成功，修正後重新執行 `python3 scripts/sync.py --apply` 即可。並發操作受 `scripts/locks.py` 鎖保護。

---

## 驗證與 CI

本地離線驗證命令：

```sh
python3 scripts/check.py                          # 結構、frontmatter、清單、Python 語法與 shared/scripts 一致性
python3 -m unittest discover -s tests -v          # 32 項離線單元測試（工作流、同步、遷移、微信渲染與一致性校驗、草稿 API 預演）
python3 scripts/check_typescript.py               # 需要 Bun；轉譯全部 .ts 但不執行
bash -n vps/skills/vps-initialize/scripts/bootstrap-vps.sh
bash -n vps/skills/vps-initialize/scripts/preinstall-network-tools.sh
bash vps/skills/vps-initialize/scripts/test-network-preinstall.sh
```

GitHub Actions（[.github/workflows/verify.yml](.github/workflows/verify.yml)）在 `ubuntu-latest` 與 `windows-latest` 自動執行上述全部檢查。離線通過不代表真實社交帳號線上發布或 VPS 實機部署已完成。

---

## 安全、隱私與授權

- **敏感檔案隔離**：[.gitignore](.gitignore) 已排除 `.env`、`cookies.txt`、`cookies.json`、`*browser_state.json`、`screenshots/`、`screenshots_xhs/`、`.local/` 與 `.sop-root.json`。憑證、Cookie、私鑰與個人安裝登記嚴禁提交至 Git。
- **歷史清理說明**：早期提交中曾出現的私人 Browserless 端點、舊版示例 Cookie 與本機路徑，已透過 Git 歷史重寫徹底移除並強制同步（詳見 [docs/verification.md](docs/verification.md)）。
- **環境變數自配**：所有遠端端點與帳號資訊皆由使用者執行環境提供，倉庫不內建私人伺服器或憑證。
- **授權與致謝**：採 MIT License（見 [LICENSE](LICENSE)），保留原有 [baoyu-skills](https://github.com/jimliu/baoyu-skills) 致謝。
