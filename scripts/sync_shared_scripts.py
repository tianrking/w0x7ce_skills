"""Keep self-contained skill helper scripts synced from shared/scripts/."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COPY_TARGETS = [
    'x/skills/w0x7ce-post-to-x/scripts/copy-to-clipboard.ts',
    'xiaohongshu/skills/w0x7ce-post-to-rednote/scripts/copy-to-clipboard.ts',
]

CDP_TARGETS = [
    ('linkedin/skills/w0x7ce-post-to-linkedin/scripts/cdp.ts',
     'LINKEDIN_BROWSER_CHROME_PATH', 'linkedin-browser-profile'),
    ('tencent-docs/skills/w0x7ce-post-to-tencent-docs/scripts/cdp.ts',
     'TENCENT_DOCS_CHROME_PATH', 'tencent-docs-browser-profile'),
    ('xiaohongshu/skills/w0x7ce-post-to-rednote/scripts/cdp.ts',
     'REDNOTE_BROWSER_CHROME_PATH', 'rednote-browser-profile'),
]


def expected_files(root):
    shared = root / 'shared/scripts'
    copy_text = (shared / 'copy-to-clipboard.ts').read_text(encoding='utf-8')
    cdp_tmpl = (shared / 'cdp.ts.tmpl').read_text(encoding='utf-8')
    items = []
    for rel in COPY_TARGETS:
        items.append((root / rel, copy_text))
    for rel, env_var, profile_dir in CDP_TARGETS:
        rendered = (cdp_tmpl
                    .replace('__CHROME_ENV_VAR__', env_var)
                    .replace('__PROFILE_DIR_NAME__', profile_dir))
        items.append((root / rel, rendered))
    return items


def check(root=ROOT):
    if not (root / 'shared/scripts').is_dir():
        return
    drifted = []
    for path, expected in expected_files(root):
        if not path.is_file() or path.read_text(encoding='utf-8').replace('\r\n', '\n') != expected.replace('\r\n', '\n'):
            drifted.append(str(path.relative_to(root)))
    if drifted:
        raise ValueError(
            'Shared script copies are out of sync with shared/scripts/: '
            + ', '.join(drifted)
            + '. Run: python scripts/sync_shared_scripts.py --apply'
        )


def sync(root=ROOT):
    changed = []
    for path, expected in expected_files(root):
        current = path.read_text(encoding='utf-8').replace('\r\n', '\n') if path.is_file() else None
        normalized = expected.replace('\r\n', '\n')
        if current != normalized:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(normalized, encoding='utf-8')
            changed.append(str(path.relative_to(root)))
    return changed


def main():
    parser = argparse.ArgumentParser(description='Sync or verify self-contained shared script copies.')
    parser.add_argument('--apply', action='store_true', help='Write synced copies from shared/scripts/.')
    args = parser.parse_args()
    if args.apply:
        changed = sync(ROOT)
        print('Synced:', changed if changed else 'already up to date.')
    else:
        check(ROOT)
        print('All shared script copies match shared/scripts/.')


if __name__ == '__main__':
    main()
