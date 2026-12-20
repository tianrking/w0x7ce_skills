"""Optional, zero-dependency helper to create a WeChat Official Account DRAFT.

Defaults to --dry-run (no network calls). Pass --apply ONLY when explicitly
authorized and WECHAT_APP_ID / WECHAT_APP_SECRET are provided via environment.
Never calls publish/mass-send APIs; only writes to draft/add.
"""
import argparse
from html.parser import HTMLParser
import importlib.util
import json
import mimetypes
import os
from pathlib import Path
import re
import urllib.error
import urllib.parse
import urllib.request
import uuid

API_BASE = 'https://api.weixin.qq.com/cgi-bin'
ALLOWED_EXT = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}


def _load_packager():
    path = Path(__file__).resolve().parent / 'package_article.py'
    spec = importlib.util.spec_from_file_location('wechat_packager_helper', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_renderer():
    path = Path(__file__).resolve().parent / 'render_markdown.py'
    spec = importlib.util.spec_from_file_location('wechat_renderer_helper', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _ImageCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.sources = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            for k, v in attrs:
                if k == 'src' and v:
                    self.sources.append(v)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def _encode_multipart(field_name, filename, content_bytes, content_type):
    boundary = '----WeChatBoundary' + uuid.uuid4().hex
    parts = [
        f'--{boundary}\r\n'.encode('ascii'),
        f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode('utf-8'),
        f'Content-Type: {content_type}\r\n\r\n'.encode('ascii'),
        content_bytes,
        f'\r\n--{boundary}--\r\n'.encode('ascii'),
    ]
    return b''.join(parts), f'multipart/form-data; boundary={boundary}'


def _json_request(url, data=None, headers=None, timeout=30):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode('utf-8', errors='replace')
        raise RuntimeError(f'WeChat HTTP {exc.code}: {body[:200]}') from exc
    errcode = payload.get('errcode', 0)
    if errcode:
        raise RuntimeError(f'WeChat API error {errcode}: {payload.get("errmsg", "unknown")}')
    return payload


def fetch_access_token(app_id, app_secret):
    query = urllib.parse.urlencode({
        'grant_type': 'client_credential',
        'appid': app_id,
        'secret': app_secret,
    })
    payload = _json_request(f'{API_BASE}/token?{query}')
    token = payload.get('access_token')
    if not token:
        raise RuntimeError('WeChat API response missing access_token.')
    return token


def upload_thumb_material(access_token, cover_path):
    content_type = mimetypes.guess_type(cover_path.name)[0] or 'image/png'
    body, header_ct = _encode_multipart('media', cover_path.name, cover_path.read_bytes(), content_type)
    url = f'{API_BASE}/material/add_material?{urllib.parse.urlencode({"access_token": access_token, "type": "image"})}'
    payload = _json_request(url, data=body, headers={'Content-Type': header_ct})
    media_id = payload.get('media_id')
    if not media_id:
        raise RuntimeError('WeChat material upload missing media_id.')
    return media_id


def upload_body_image(access_token, image_path):
    content_type = mimetypes.guess_type(image_path.name)[0] or 'image/png'
    body, header_ct = _encode_multipart('media', image_path.name, image_path.read_bytes(), content_type)
    url = f'{API_BASE}/media/uploadimg?{urllib.parse.urlencode({"access_token": access_token})}'
    payload = _json_request(url, data=body, headers={'Content-Type': header_ct})
    img_url = payload.get('url')
    if not img_url:
        raise RuntimeError('WeChat body image upload missing url.')
    return img_url


def prepare_payload(source, cover, author='', digest='', content_source_url='',
                    render_md=False, theme='editorial', link_style='visible'):
    source = Path(source).resolve()
    packager = _load_packager()
    markdown = (source / 'article.md').read_text(encoding='utf-8')
    lines = markdown.splitlines()
    first = lines[0] if lines else ''
    if not first.startswith('# ') or not first[2:].strip():
        raise ValueError('article.md must begin with an H1 title.')
    title = first[2:].strip()
    if render_md:
        _, fragment = _load_renderer().render_markdown(markdown, theme=theme, link_style=link_style)
    else:
        fragment = (source / 'body.html').read_text(encoding='utf-8')
    if not fragment.strip():
        raise ValueError('HTML body is empty.')

    cover_path = packager.local_image(source, cover)
    if cover_path.suffix.lower() not in ALLOWED_EXT:
        raise ValueError('Unsupported cover image type: ' + cover_path.suffix)

    collector = _ImageCollector()
    collector.feed(fragment)
    collector.close()
    body_images = []
    for src in collector.sources:
        img_path = packager.local_image(source, src)
        body_images.append((src, img_path))

    plain_digest = digest.strip()
    if not plain_digest:
        stripped = re.sub(r'<[^>]+>', ' ', fragment)
        stripped = re.sub(r'\s+', ' ', stripped).strip()
        plain_digest = stripped[:110]

    return {
        'title': title,
        'author': author.strip(),
        'digest': plain_digest,
        'content_source_url': content_source_url.strip(),
        'cover_path': cover_path,
        'body_images': body_images,
        'content_html': fragment,
    }


def push_draft(source, cover, apply=False, author='', digest='', content_source_url='',
               render_md=False, theme='editorial', link_style='visible'):
    prepared = prepare_payload(
        source, cover, author=author, digest=digest,
        content_source_url=content_source_url,
        render_md=render_md, theme=theme, link_style=link_style,
    )
    app_id = os.environ.get('WECHAT_APP_ID', '').strip()
    app_secret = os.environ.get('WECHAT_APP_SECRET', '').strip()

    summary = {
        'mode': 'apply' if apply else 'dry-run',
        'title': prepared['title'],
        'author': prepared['author'],
        'digest_chars': len(prepared['digest']),
        'cover': prepared['cover_path'].name,
        'body_image_count': len(prepared['body_images']),
        'credentials_present': bool(app_id and app_secret),
    }
    if not apply:
        return summary

    if not app_id or not app_secret:
        raise ValueError('WECHAT_APP_ID and WECHAT_APP_SECRET environment variables are required for --apply.')

    token = fetch_access_token(app_id, app_secret)
    thumb_media_id = upload_thumb_material(token, prepared['cover_path'])

    content = prepared['content_html']
    uploaded = {}
    for src, img_path in prepared['body_images']:
        if src not in uploaded:
            uploaded[src] = upload_body_image(token, img_path)
        content = content.replace(f'src="{src}"', f'src="{uploaded[src]}"')
        content = content.replace(f"src='{src}'", f'src="{uploaded[src]}"')

    article = {
        'title': prepared['title'],
        'author': prepared['author'],
        'digest': prepared['digest'],
        'content': content,
        'content_source_url': prepared['content_source_url'],
        'thumb_media_id': thumb_media_id,
        'need_open_comment': 0,
        'only_fans_can_comment': 0,
    }
    body = json.dumps({'articles': [article]}, ensure_ascii=False).encode('utf-8')
    url = f'{API_BASE}/draft/add?{urllib.parse.urlencode({"access_token": token})}'
    resp = _json_request(url, data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
    summary['media_id'] = resp.get('media_id')
    summary['uploaded_body_images'] = len(uploaded)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--cover', required=True)
    parser.add_argument('--author', default='')
    parser.add_argument('--digest', default='')
    parser.add_argument('--source-url', default='')
    parser.add_argument('--render-md', action='store_true')
    parser.add_argument('--theme', choices=['editorial', 'tech', 'minimal'], default='editorial')
    parser.add_argument('--link-style', choices=['visible', 'anchor'], default='visible')
    parser.add_argument('--apply', action='store_true',
                        help='Actually call WeChat draft/add API (default: dry-run, no network calls).')
    args = parser.parse_args()
    try:
        result = push_draft(
            args.source, args.cover, apply=args.apply,
            author=args.author, digest=args.digest,
            content_source_url=args.source_url,
            render_md=args.render_md, theme=args.theme, link_style=args.link_style,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, str(exc) + '\n')


if __name__ == '__main__':
    main()
