# Changelog

## 2.1.0 — 2026-12-20

- Rewrote Git history to remove legacy private Browserless endpoint/token, sample cookie lines, and local paths; removed internal reference thread UUID from `vps/validation.json`.
- Approved and recorded fresh SHA-256 fingerprints across all 6 domains (`x`, `linkedin`, `xiaohongshu`, `tencent-docs`, `wechat-official-account`, `vps`) so `sync.py` installs every child skill out of the box.
- Rewrote all 5 publishing `SKILL.md` entries to be self-contained with standalone usage instructions, exact CLI commands, and safety notes.
- Clarified Xiaohongshu entrypoints: `w0x7ce-post-to-rednote` (primary, local Chrome) and `w0x7ce-xhs-browserless` (fallback, `scripts/publish.ts` primary / `scripts/xhs_publish.py` fallback).
- Consolidated `shared/scripts/` (`cdp.ts.tmpl`, `copy-to-clipboard.ts`) with `scripts/sync_shared_scripts.py` and automatic parity checking in `scripts/check.py`; archived `explore.ts`, `auto-explore.ts`, and `deep-explore.ts` under `scripts/archive/`.
- Fixed stale path in `xhs_login.py`, leftover WeChat naming/missing browser candidates in `rednote`'s `cdp.ts`, and 13 missing `$` template interpolations in `publish.ts`.
- Added zero-dependency Markdown/HTML consistency checks (images, outbound URLs, length ratio) and `--skip-consistency-check` to WeChat `package_article.py` with unit tests.
- Added zero-dependency `render_markdown.py` (3 inline themes: `editorial`, `tech`, `minimal`; `--link-style visible|anchor`), integrated `--render-md` into `package_article.py`, added optional dry-run-first `push_wechat_draft.py` (`draft/add` only), clarified Simplified/other language override in `wechat-official-account/rules.md`, and refreshed `validation.json` (32/32 tests).
- Updated `README.md` and `README.en.md` to full parity with the current codebase.

## 2.0.0 — 2026-10-17

- Organize existing workflows by platform with human-reviewed rules.
- Add SOP maintenance, validation, scoped commits and owned installation sync.
- Preserve five publishing implementations and correct configuration/documentation inconsistencies.

## 既有歷史

# Changelog

All notable changes to w0x7ce-skills will be documented in this file.

## [1.0.0] - 2025-01-21

### Added
- Initial release of w0x7ce-post-to-x skill
- Support for posting tweets to X (Twitter)
- Support for posting images (up to 4)
- Support for posting videos
- Support for X Articles (long-form Markdown)
- Multi-language support: English, Simplified Chinese, Traditional Chinese, Japanese, Korean
- Chrome automation using CDP to bypass anti-bot detection

### Tested
- Successfully tested tweet posting functionality
- Successfully tested X Article publishing functionality
