# 更新記錄

## 2.1.0 — 2026-12-20

- 重寫 Git 歷史移除舊版私人 Browserless 端點／Token、示例 Cookie 與本機路徑，並移除 `vps/validation.json` 內部會話 UUID。
- 完成全部 6 個領域（`x`、`linkedin`、`xiaohongshu`、`tencent-docs`、`wechat-official-account`、`vps`）的規範確認與最新 SHA-256 指紋記錄，`sync.py` 可開箱同步所有子 Skill。
- 重寫 5 個發布類 `SKILL.md`，補齊獨立使用方式、精確 CLI 命令與安全邊界說明。
- 明確小紅書主備入口：`w0x7ce-post-to-rednote`（主推本機 Chrome）與 `w0x7ce-xhs-browserless`（備選遠端，`publish.ts` 主／`xhs_publish.py` 備）。
- 新增 `shared/scripts/` 單一真源與 `scripts/sync_shared_scripts.py`，由 `scripts/check.py` 自動校驗副本一致性；將小紅書 3 個探索腳本歸檔至 `scripts/archive/`。
- 修正 `xhs_login.py` 舊路徑、`rednote` 版 `cdp.ts` 微信命名遺留與缺失瀏覽器候選路徑，以及 `publish.ts` 中 13 處漏寫 `$` 的模板字串 bug。
- 微信公眾號 `package_article.py` 新增零依賴 Markdown／HTML 輕量一致性校驗（圖片、外鏈 URL、長度比例）與 `--skip-consistency-check` 及單元測試。
- 微信公眾號新增零依賴 `render_markdown.py`（`editorial`／`tech`／`minimal` 三套內嵌樣式主題與 `visible`／`anchor` 連結模式）、打包 `--render-md` 一鍵渲染，以及預設 `--dry-run` 的可選草稿箱 API 腳本 `push_wechat_draft.py`（僅呼叫 `draft/add`）；明確簡體中文／其他語言可依當次任務覆寫並刷新 `validation.json`（32/32 測試）。
- 全面更新 `README.md` 與 `README.en.md`，與最新程式碼結構和命令完整對齊。

## 2.0.0 — 2026-10-17

- 按平台整理既有流程，rules 先由人確認。
- 加入 SOP 維護、驗證、限定提交及自有全域同步。
- 保留五個發布實作，修正配置與文件不一致。

## 既有歷史

# 更新日志

w0x7ce-skills 的所有重要更改都将记录在此文件中。

## [1.0.0] - 2025-01-21

### 新增
- w0x7ce-post-to-x 技能首次发布
- 支持发布推文到 X (Twitter)
- 支持发布图片（最多 4 张）
- 支持发布视频
- 支持 X 长文章（Markdown 格式）
- 多语言支持：英语、简体中文、繁体中文、日语、韩语
- 使用 Chrome CDP 自动化绕过反机器人检测

### 已测试
- 成功测试推文发布功能
- 成功测试 X 长文章发布功能
