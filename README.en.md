# w0x7ce Skills — Personal SOP

[繁體中文](README.md)

Start with the [agent handoff guide](docs/agent-handoff.md). It links directly to each domain skill and explains status, prerequisites and source versus installed usage. Detailed instructions are in Traditional Chinese.

Human-readable rules describe intent. Draft rules first, obtain explicit confirmation of the specific version, then implement and validate skills. Meaningful changes are committed locally and synced to registered installations. Remote pushes remain separately authorized.

All six domains (`x/`, `linkedin/`, `xiaohongshu/`, `tencent-docs/`, `wechat-official-account/`, and `vps/`) are now approved for offline validation and global sync via `sync.py`. Live account publishing still requires explicit per-task authorization and real-world verification. Each publishing skill folder is self-contained and can also be copied standalone into Codex, Claude Code, or Cursor. For Xiaohongshu, `w0x7ce-post-to-rednote` (local Chrome CDP) is the primary entrypoint; `w0x7ce-xhs-browserless` (remote Browserless, `scripts/publish.ts` primary / `scripts/xhs_publish.py` fallback) is the headless alternative. Shared helper scripts (`cdp.ts`, `copy-to-clipboard.ts`) live in `shared/scripts/` as the single source of truth; sync changes with `python scripts/sync_shared_scripts.py --apply`. The maintenance entry is `skills/personal-sop-maintainer/`.

## Install

Requires Python 3.10+ and Git; management scripts use only the standard library.

```sh
git clone https://github.com/tianrking/w0x7ce_skills.git
cd w0x7ce_skills
python scripts/install.py --agent codex --scope user --with-guidance
python scripts/install.py --agent codex --scope user --with-guidance --apply
python scripts/sync.py --apply
```

The first install previews changes. The second installs the entry to ~/.agents/skills/ and adds an owned guidance block to ~/.codex/AGENTS.md. Use $personal-sop-maintainer. Existing conversations may need to reread instructions or restart.

Then sync installs all approved, fingerprint-valid child skills to registered targets. If you customize a domain's `rules.md`, re-approve and re-record its skill fingerprint before syncing. Giving a repository to an agent does not itself install skills or guarantee automatic discovery; the agent can explicitly read the source entry instead.

Use --agent claude for Claude Code. The marketplace offers sop-maintenance, publishing-skills compatibility entries requiring confirmed rules, and infrastructure-skills for the existing VPS workflow. Plugin installation is not registered with the Python sync tool automatically.

## Maintain

```sh
python scripts/sop.py status
python scripts/sop.py init new-platform
python scripts/sop.py draft existing-platform
# Only after actual human confirmation:
python scripts/sop.py approve existing-platform --evidence "Explicit confirmation"
# Validate the skill, then record its full resource fingerprint:
python scripts/sop.py record-skill existing-platform skill-name
python scripts/finish.py --message "Describe the improvement" --files path/to/changed-file.md
```

Finish validates, commits explicit paths and syncs from HEAD. Unrelated staging is preserved. Drafts do not become active rules. Stale skills are moved outside discovery; failed sync keeps successful commits. Retry with python scripts/sync.py --apply.

Use --migrate-from /path/to/old-sop to transfer an owned installation and retire its matching receipt. Old source files are preserved.

## Verify

```sh
python scripts/check.py
python -m unittest discover -s tests -v
```

Tests are offline, not proof of account-side publishing. Publishing dependencies remain workflow-specific: Bun and Chrome for local CDP; Playwright for remote Python. Credentials and browser state stay local. See [migration notes](docs/migration.md). MIT and upstream attribution are preserved.
