# Agent 接手指南

保留完整 Git checkout。先讀根目錄 [AGENTS.md](../AGENTS.md)、[rules.md](../rules.md) 與 [shared-rules.md](../shared-rules.md)，再選本次任務入口；不需要載入所有平台。

在倉庫根目錄執行 `git status --short` 及 `python scripts/sop.py status`，保留既有修改。下表是導覽，確認狀態以實際檢查為準。

| 任務 | 直接入口 | 狀態 |
|---|---|---|
| 微信公眾號文章、封面、HTML 與來源包 | [Skill](../wechat-official-account/skills/w0x7ce-wechat-official-account/SKILL.md) | 已確認、含輕量一致性校驗與本地交付驗證 |
| VPS 初始化 | [Skill](../vps/skills/vps-initialize/SKILL.md) | 已確認、主機操作按當次授權 |
| X 貼文與長文 | [Skill](../x/skills/w0x7ce-post-to-x/SKILL.md) | 已確認（離線校驗；線上發布需當次授權實測） |
| LinkedIn 貼文 | [Skill](../linkedin/skills/w0x7ce-post-to-linkedin/SKILL.md) | 已確認（離線校驗；線上發布需當次授權實測） |
| 小紅書圖文 | **主推**：[本地 Chrome Skill](../xiaohongshu/skills/w0x7ce-post-to-rednote/SKILL.md)；**備選**：[Browserless Skill](../xiaohongshu/skills/w0x7ce-xhs-browserless/SKILL.md)（主 `publish.ts`／備 `xhs_publish.py`） | 已確認（離線校驗；線上發布需當次授權實測） |
| 騰訊文字文件 | [Skill](../tencent-docs/skills/w0x7ce-post-to-tencent-docs/SKILL.md) | 已確認（離線校驗；注意不傳 `--submit` 仍會建立雲端文件） |
| 整理規範、完善 Skill、提交與同步 | [維護 Skill](../skills/personal-sop-maintainer/SKILL.md) | 根維護入口 |

按 Skill 指引閱讀所屬領域 rules，執行 `python scripts/sop.py check-skill DOMAIN NAME` 後使用。若外部使用者僅複製單一 Skill 目錄獨立使用，也可直接參照各 `SKILL.md` 的「獨立使用」與最小命令。共用輔助腳本（`cdp.ts`、`copy-to-clipboard.ts`）以 `shared/scripts/` 為唯一真源，修改後執行 `python scripts/sync_shared_scripts.py --apply` 同步到各獨立 Skill。

## 直接使用、獨立複製或全域安裝

- **獨立複製單一 Skill**：各發布類 Skill 已自包含（含自身依賴的 `cdp.ts` / `copy-to-clipboard.ts` 副本），可直接複製單個 `skills/<name>/` 目錄到 Codex／Claude Code／Cursor 等工具中使用。
- **完整 checkout 直接使用**：閱讀來源 Skill 並通過 `sop.py check-skill` 檢查即可，不必改全域設定。
- **全域安裝與同步**：按 [README](../README.md) 執行 install 預覽、install --apply、sync --apply。install 安裝根入口及登記目標，sync 會同步全部已確認且指紋有效的子入口；子入口仍指向來源，請長期保留 checkout。

Codex／Claude Code 的發現依各自宿主設定；其他 Agent 可以由使用者明確指示閱讀本入口，不能保證只給 Git 就自動載入。既有會話可能需要重新讀取或重開。

## 依賴、維護與驗收

管理與微信打包需 Python 3.10+、Git，只用標準庫。Windows 若 python 是 Store 佔位程式，改用有效的 py -3 或 Python 執行檔。舊發布流程依 Skill 需要 Bun、Chrome 或 Playwright／Browserless，不在接手時自動登入。

管理命令從倉庫根目錄執行；Skill 資源相對於來源 Skill 目錄。文章、圖片、憑證及瀏覽器狀態保存在獨立作品／工作區，不放進 SOP。

修改人的要求先 rules 草案與確認；已確認要求下改善實作，驗證後 record-skill，再 finish 限定檔案 commit 及同步。具體命令見 README 與維護 Skill，不重複維護另一套流程。不自動 push。

本地驗證：`python scripts/check.py`、`python -m unittest discover -s tests -v`；另有需 Bun 的 `python scripts/check_typescript.py`。CI 涵蓋 Ubuntu／Windows。離線通過不等於平台保存、發布或真實主機部署已成功。

交給新 Agent 時可以附上：

> 先讀這個倉庫的 AGENTS.md 和 docs/agent-handoff.md，查看 Git 與 SOP 狀態，只使用本次任務相關且有效的 Skill。保留已有修改。我的任務是：……
