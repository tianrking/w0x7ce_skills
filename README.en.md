# w0x7ce Skills — Personal SOP & Multi-Platform Agent Workflows

[繁體中文](README.md) · English · [Agent Handoff](docs/agent-handoff.md) · [Migration Notes](docs/migration.md) · [Verification](docs/verification.md)

A **rules-first, verifiable, standalone-ready** collection of personal SOPs and multi-platform Agent Skills. Humans describe intent and quality standards in plain language; confirmed rules are tracked with SHA-256 fingerprints and implemented as self-contained skills. Every publishing skill can be copied standalone into another agent tool or managed centrally through this repository's Python tooling.

```text
Real task → rules draft → human confirmation (SHA-256) → skill implementation & checks
                                                                   ↓
                                   local commit → sync registered targets (Codex / Claude Code)
```

---

## Repository Structure

```text
w0x7ce_skills/
├── AGENTS.md / CLAUDE.md              Agent entry guides
├── rules.md                           SOP creation and maintenance policy
├── shared-rules.md                    Cross-platform quality baseline
├── skills/
│   └── personal-sop-maintainer/       Root maintenance entry ($personal-sop-maintainer)
├── shared/
│   └── scripts/                       Single source of truth for shared helpers
│       ├── cdp.ts.tmpl                Unified Chrome CDP / browser discovery template
│       └── copy-to-clipboard.ts       Cross-platform clipboard utility
├── scripts/
│   ├── sop.py                         init / draft / approve / record-skill / status / check-skill
│   ├── install.py                     Install root entry and register global sync targets
│   ├── sync.py                        Sync approved child skills from committed Git snapshots
│   ├── finish.py                      Verify → scoped commit → sync
│   ├── sync_shared_scripts.py         Sync and validate shared/scripts/ copies across skills
│   ├── check.py                       Structure, frontmatter, manifests, Python AST & shared script check
│   ├── check_typescript.py            Bun transpilation check for all .ts files (no execution)
│   └── locks.py                       File locking for concurrent runs
├── x/                                 X (posts, images, videos, long-form articles)
├── linkedin/                          LinkedIn (text & image posts)
├── xiaohongshu/                       Xiaohongshu (local Chrome primary / Browserless fallback)
│   └── skills/
│       ├── w0x7ce-post-to-rednote/    Primary (exploration scripts archived in scripts/archive/)
│       └── w0x7ce-xhs-browserless/    Fallback (headless/remote Browserless CDP)
├── tencent-docs/                      Tencent Docs (document creation & writing)
├── wechat-official-account/           WeChat Official Account (writing, cover, copy page & ZIP)
├── vps/                               New VPS initialization & dormant network tool preinstall
├── docs/                              Handoff guide, skill catalog, migration & verification notes
├── tests/                             32 offline unit tests and fixtures
├── .github/workflows/verify.yml       Ubuntu / Windows CI checks
└── .claude-plugin/marketplace.json    Claude Code Marketplace manifest
```

---

## Skills Overview & Current Status

All **6 domains, 7 child skills, and 1 root maintenance entry** are currently `approved` / `current` (offline checks and tests pass; live social-account publishing and live VPS deployment still require explicit per-task authorization and verification).

| Domain | Skill | Role | Primary Scripts | Dependencies / Env Vars | Status |
|---|---|---|---|---|---|
| Maintenance | [`personal-sop-maintainer`](skills/personal-sop-maintainer/SKILL.md) | Root entry | `scripts/locate_sop.py` | Python 3.10+, Git (stdlib only) | Active |
| X | [`w0x7ce-post-to-x`](x/skills/w0x7ce-post-to-x/SKILL.md) | Primary | `scripts/x-browser.ts`, `x-video.ts`, `x-article.ts` | Bun, local Chrome | `approved` / `current` |
| LinkedIn | [`w0x7ce-post-to-linkedin`](linkedin/skills/w0x7ce-post-to-linkedin/SKILL.md) | Primary | `scripts/linkedin-browser.ts` | Bun, Chrome/Edge; optional `LINKEDIN_BROWSER_CHROME_PATH` | `approved` / `current` |
| Xiaohongshu | [`w0x7ce-post-to-rednote`](xiaohongshu/skills/w0x7ce-post-to-rednote/SKILL.md) | **Primary** (local Chrome) | `scripts/rednote-browser.ts` (debug scripts in `scripts/archive/`) | Bun, Chrome/Edge; optional `REDNOTE_BROWSER_CHROME_PATH` | `approved` / `current` |
| Xiaohongshu | [`w0x7ce-xhs-browserless`](xiaohongshu/skills/w0x7ce-xhs-browserless/SKILL.md) | **Fallback** (remote CDP) | Primary: `scripts/publish.ts`; Fallback: `scripts/xhs_publish.py`; Login: `xhs_login.py` | Required `XHS_WS_URL`; Python `playwright`; Bun + `playwright-core` | `approved` / `current` |
| Tencent Docs | [`w0x7ce-post-to-tencent-docs`](tencent-docs/skills/w0x7ce-post-to-tencent-docs/SKILL.md) | Primary | `scripts/tencent-docs-browser.ts` | Bun, Chrome/Edge; optional `TENCENT_DOCS_CHROME_PATH` | `approved` / `current` |
| WeChat Official Account | [`w0x7ce-wechat-official-account`](wechat-official-account/skills/w0x7ce-wechat-official-account/SKILL.md) | Primary | `render_markdown.py`, `package_article.py`, optional `push_wechat_draft.py` | Python 3.10+ (stdlib only; draft API uses `WECHAT_APP_ID`/`WECHAT_APP_SECRET`) | `approved` / `current` |
| VPS | [`vps-initialize`](vps/skills/vps-initialize/SKILL.md) | Primary | `scripts/bootstrap-vps.sh`, `preinstall-network-tools.sh` | Ubuntu/Debian + systemd (amd64/arm64) | `approved` / `current` |

> **Safety note**: `tencent-docs` may create and auto-save a cloud document even without `--submit`; `--submit` only leaves the browser open and does **not** change sharing permissions. Social publishing scripts default to preview/draft mode unless `--submit` is explicitly passed. Detailed rules inside each domain are written in Traditional Chinese.

---

## Three Ways to Use

### 1. Copy a Single Skill Standalone (Lightest for Sharing)

All publishing skills include self-contained copies of `cdp.ts` / `copy-to-clipboard.ts` with no runtime dependency on parent directories. Copy any `<domain>/skills/<skill-name>/` directory into Codex, Claude Code, or Cursor and follow its `SKILL.md` standalone section.

### 2. Use Directly from a Full Checkout

```sh
git clone https://github.com/tianrking/w0x7ce_skills.git
cd w0x7ce_skills
python3 scripts/sop.py status
python3 scripts/sop.py check-skill x w0x7ce-post-to-x
```

Point your agent to [AGENTS.md](AGENTS.md) and [docs/agent-handoff.md](docs/agent-handoff.md) so it loads only the domain rules and skill needed for the current task.

### 3. Global Install & Sync (Best for Ongoing Maintenance)

Requires Python 3.10+ and Git (management scripts use only the standard library). Keep the checkout at a permanent location:

**Codex:**

```sh
git clone https://github.com/tianrking/w0x7ce_skills.git
cd w0x7ce_skills
python3 scripts/install.py --agent codex --scope user --with-guidance
python3 scripts/install.py --agent codex --scope user --with-guidance --apply
python3 scripts/sync.py --apply
```

The first `install.py` command previews changes. With `--apply`, it installs the root entry to `~/.agents/skills/personal-sop-maintainer/` and adds an owned guidance block to `~/.codex/AGENTS.md` (respecting `CODEX_HOME`). Omit `--with-guidance` to install only the skill. `sync.py --apply` publishes all approved, fingerprint-valid child skills from the committed Git snapshot.

Use `--migrate-from /path/to/old-sop` to transfer an owned installation from an earlier SOP repo.

**Claude Code (Python sync or Marketplace):**

```sh
python3 scripts/install.py --agent claude --scope user --with-guidance --apply
python3 scripts/sync.py --apply
```

Alternatively, via Claude Code Marketplace (plugin caches are not automatically registered with `sync.py`; avoid installing duplicate entries in the same host):

```text
/plugin marketplace add tianrking/w0x7ce_skills
/plugin install sop-maintenance@w0x7ce-skills
```

`.claude-plugin/marketplace.json` exposes `sop-maintenance`, `publishing-skills`, and `infrastructure-skills`.

---

## Quick Command Reference (relative to `SKILL_DIR`)

**X:**

```bash
npx -y bun scripts/x-browser.ts "Post text" --image ./photo.png           # preview; add --submit to post
npx -y bun scripts/x-video.ts --video ./clip.mp4 "Caption"                # mp4/mov/webm
npx -y bun scripts/x-article.ts article.md --cover ./cover.jpg            # draft by default
```

**LinkedIn:**

```bash
npx -y bun scripts/linkedin-browser.ts "Post text" --image ./photo.jpg    # preview; add --submit to post
```

**Xiaohongshu (Primary — local Chrome CDP):**

```bash
npx -y bun scripts/rednote-browser.ts --title "Title" --content "Body" --image ./photo.png
npx -y bun scripts/rednote-browser.ts --markdown article.md --images ./photos/ --submit
```

**Xiaohongshu (Fallback — remote Browserless; configure `.env` and local `cookies.txt` first):**

```bash
python3 xhs_login.py --file
npx -y bun scripts/publish.ts --title "Title" --content "Body" --images ./photos/      # primary script
python3 scripts/xhs_publish.py --title "Title" --content "Body" --image ./photo.png    # single-image fallback
```

**Tencent Docs:**

```bash
npx -y bun scripts/tencent-docs-browser.ts --title "Doc title" --content "Doc content"
npx -y bun scripts/tencent-docs-browser.ts --title "Doc title" --content "Doc content" --submit  # keep window open
```

**WeChat Official Account (3 built-in inline themes + portable copy page + source ZIP):**

```bash
# Render article.md directly and package (themes: editorial / tech / minimal)
python3 scripts/package_article.py \
  --source /path/to/article-dir \
  --cover images/cover.png \
  --output /path/to/delivery-dir \
  --render-md --theme editorial

# Optional: dry-run draft box push (add --apply + WECHAT_APP_ID / WECHAT_APP_SECRET to call draft/add)
python3 scripts/push_wechat_draft.py \
  --source /path/to/article-dir \
  --cover images/cover.png \
  --render-md --theme editorial
```

Includes zero-dependency lightweight consistency checks between `article.md` and `body.html` (image set, outbound URL set, and body length ratio >= 0.70), recorded in `manifest.json`. Pass `--skip-consistency-check` when a mismatch is intentional. See [delivery.md](wechat-official-account/skills/w0x7ce-wechat-official-account/references/delivery.md) and [draft-api.md](wechat-official-account/skills/w0x7ce-wechat-official-account/references/draft-api.md).

**VPS Initialization (only when explicitly authorized for a target host):**

```bash
bash bootstrap-vps.sh --host SERVER_HOST
# Omit dormant preinstall of Cloudflare Tunnel / WARP / Tailscale only when requested:
bash bootstrap-vps.sh --host SERVER_HOST --skip-network-preinstall
```

Keep `bootstrap-vps.sh` and `preinstall-network-tools.sh` in the same directory. Proxy passwords are generated at runtime via `secrets.token_hex(24)` — never hardcoded.

---

## Maintenance & Shared Script Sync

```sh
python3 scripts/sop.py status
python3 scripts/sop.py init new-platform
python3 scripts/sop.py draft existing-platform
# Only after explicit human confirmation of the exact rules text:
python3 scripts/sop.py approve <domain> --evidence "Explicit confirmation"
python3 scripts/sop.py record-skill <domain> <skill-name>

# Keep self-contained shared script copies synced from shared/scripts/:
python3 scripts/sync_shared_scripts.py          # verify only
python3 scripts/sync_shared_scripts.py --apply  # update copies

# Validate, commit explicit paths, and sync registered targets from HEAD:
python3 scripts/finish.py --message "Describe the change" --files path/to/file1 path/to/file2
```

`finish.py` preserves unrelated staged changes and does not auto-push. Retry sync alone with `python3 scripts/sync.py --apply`.

---

## Verification & CI

```sh
python3 scripts/check.py                          # structure, frontmatter, manifests, Python AST & shared script parity
python3 -m unittest discover -s tests -v          # 32 offline unit tests
python3 scripts/check_typescript.py               # requires Bun; transpiles all .ts files without running them
bash -n vps/skills/vps-initialize/scripts/bootstrap-vps.sh
bash -n vps/skills/vps-initialize/scripts/preinstall-network-tools.sh
bash vps/skills/vps-initialize/scripts/test-network-preinstall.sh
```

GitHub Actions ([.github/workflows/verify.yml](.github/workflows/verify.yml)) runs all of the above on both `ubuntu-latest` and `windows-latest`.

---

## Security, Privacy & License

- **Local secrets stay ignored**: `.gitignore` excludes `.env`, `cookies.txt`, `cookies.json`, `*browser_state.json`, `screenshots/`, `screenshots_xhs/`, `.local/`, and `.sop-root.json`.
- **Sanitized history**: Legacy private Browserless endpoints, sample cookies, and local paths from an early commit were scrubbed via Git history rewrite (see [docs/verification.md](docs/verification.md)).
- **License & attribution**: MIT License (see [LICENSE](LICENSE)). Preserves upstream attribution to [baoyu-skills](https://github.com/jimliu/baoyu-skills).
