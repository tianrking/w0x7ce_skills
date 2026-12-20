"""Package reviewed Markdown and an HTML fragment; no conversion or cloud writes."""
import argparse
import base64
import hashlib
import html
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import unquote, urlsplit
import zipfile

MIME = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
        '.gif': 'image/gif', '.webp': 'image/webp'}
TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/copy-page.html'


def local_image(source, value):
    url = urlsplit(value)
    name = unquote(url.path)
    relative = Path(name)
    if (url.scheme or url.netloc or url.query or url.fragment or '\\' in name
            or relative.is_absolute() or not relative.parts or relative.parts[0] != 'images'
            or '..' in relative.parts):
        raise ValueError('Images must use relative images/ paths: ' + value)
    target = source / relative
    if not target.resolve().is_relative_to(source.resolve()) or target.is_symlink():
        raise ValueError('Image escapes source: ' + value)
    if not target.is_file() or target.suffix.lower() not in MIME:
        raise ValueError('Missing or unsupported image: ' + value)
    return target


class Fragment(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source, self.output, self.images, self.links, self.text_parts = source, [], [], [], []

    def handle_starttag(self, tag, attrs):
        if tag in {'html', 'head', 'body', 'script', 'style', 'link', 'iframe', 'object',
                   'embed', 'form', 'input', 'button', 'h1', 'svg', 'video', 'audio', 'base', 'meta'}:
            raise ValueError('Unsupported element in body fragment: ' + tag)
        mapped = []
        for key, value in attrs:
            if key.lower().startswith('on') or key in {'srcset', 'background'}:
                raise ValueError('Interactive or external asset attribute: ' + key)
            if key == 'style' and re.search(r'url\s*\(|@import|expression\s*\(', value or '', re.I):
                raise ValueError('External or executable style')
            if key == 'href' and value:
                scheme = urlsplit(value.strip()).scheme.lower()
                if scheme not in {'', 'http', 'https', 'mailto'}:
                    raise ValueError('Unsupported link scheme')
                if tag == 'a' and scheme in {'http', 'https'}:
                    self.links.append(value.strip())
            if tag == 'img' and key == 'src':
                file = local_image(self.source, value or '')
                self.images.append(file.relative_to(self.source).as_posix())
                value = 'data:' + MIME[file.suffix.lower()] + ';base64,' + base64.b64encode(file.read_bytes()).decode('ascii')
            mapped.append(key if value is None else key + '="' + html.escape(value, quote=True) + '"')
        if tag == 'img' and not any(key == 'src' for key, _ in attrs):
            raise ValueError('Image has no source')
        self.output.append('<' + tag + (' ' + ' '.join(mapped) if mapped else '') + '>')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        self.output.append('</' + tag + '>')

    def handle_data(self, data):
        self.output.append(data)
        self.text_parts.append(data)

    def handle_entityref(self, name):
        self.output.append('&' + name + ';')
        self.text_parts.append(html.unescape('&' + name + ';'))

    def handle_charref(self, name):
        self.output.append('&#' + name + ';')
        self.text_parts.append(html.unescape('&#' + name + ';'))


def _clean_url(url):
    return url.strip().rstrip('.,;:!?)]}>，。；：！？）》')


def _extract_markdown_urls(md_body):
    urls = set()
    # Explicit links [label](url), excluding images ![alt](path)
    for m in re.finditer(r'(?<!\!)\[[^\]]*\]\(<?(https?://[^\s)>]+)>?(?:\s+"[^"]*")?\)', md_body):
        urls.add(_clean_url(m.group(1)))
    # Bare http(s) URLs
    for m in re.finditer(r'https?://[^\s<>()"\'`]+', md_body):
        urls.add(_clean_url(m.group(0)))
    return urls


def _plain_markdown_length(md_body):
    text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'\1', md_body)
    text = re.sub(r'\[([^\]]*)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'https?://[^\s<>()"\'`]+', '', text)
    text = re.sub(r'[#>*_`~|\-\[\](){}]', '', text)
    return len(re.sub(r'\s+', '', text))


def _plain_html_length(parser):
    text = ''.join(parser.text_parts)
    text = re.sub(r'https?://[^\s<>()"\'`]+', '', text)
    return len(re.sub(r'\s+', '', text))


def verify_consistency(md_body, md_images, parser):
    md_img_set = set(md_images)
    html_img_set = set(parser.images)
    if md_img_set != html_img_set:
        missing = sorted(md_img_set - html_img_set)
        extra = sorted(html_img_set - md_img_set)
        raise ValueError(f'Image mismatch between article.md and body.html (missing={missing}, extra={extra}).')

    md_urls = _extract_markdown_urls(md_body)
    html_text = ''.join(parser.text_parts)
    html_urls = {_clean_url(u) for u in parser.links}
    for m in re.finditer(r'https?://[^\s<>()"\'`]+', html_text):
        html_urls.add(_clean_url(m.group(0)))
    missing_urls = sorted(u for u in md_urls if u not in html_urls)
    if missing_urls:
        raise ValueError(f'URLs present in article.md are missing from body.html: {missing_urls}')

    md_len = _plain_markdown_length(md_body)
    html_len = _plain_html_length(parser)
    longer = max(md_len, html_len)
    if longer >= 20:
        ratio = min(md_len, html_len) / longer
        if ratio < 0.70:
            raise ValueError(
                f'Body length mismatch between article.md ({md_len} chars) and body.html ({html_len} chars, ratio={ratio:.2f}). '
                'Regenerate body.html from article.md or pass --skip-consistency-check if intentional.'
            )
    return {
        'checked': True,
        'markdown_images': len(md_img_set),
        'html_images': len(html_img_set),
        'markdown_urls': len(md_urls),
        'html_urls': len(html_urls),
        'markdown_chars': md_len,
        'html_chars': html_len,
    }


def _load_renderer():
    renderer_path = Path(__file__).resolve().parent / 'render_markdown.py'
    spec = importlib.util.spec_from_file_location('wechat_render_markdown', renderer_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def package(source, cover, output, skip_consistency_check=False,
            render_md=False, theme='editorial', link_style='visible'):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output.exists() or output.is_relative_to(source) or source.is_relative_to(output):
        raise ValueError('Use a new output directory outside the source tree.')
    if any(file.is_symlink() for file in source.rglob('*')):
        raise ValueError('Source cannot contain symlinks.')
    markdown = (source/'article.md').read_text(encoding='utf-8')
    lines = markdown.splitlines()
    first = lines[0] if lines else ''
    if not first.startswith('# ') or not first[2:].strip():
        raise ValueError('article.md must begin with an H1 title.')
    title = first[2:].strip()
    md_body = '\n'.join(lines[1:])
    if not md_body.strip():
        raise ValueError('Markdown body is empty.')
    md_images = []
    for name in re.findall(r'!\[[^\]]*\]\(<?([^\s)>]+)>?(?:\s+"[^"]*")?\)', md_body):
        file = local_image(source, name)
        md_images.append(file.relative_to(source).as_posix())
    if render_md:
        renderer = _load_renderer()
        _, fragment = renderer.render_markdown(markdown, theme=theme, link_style=link_style)
    else:
        fragment = (source/'body.html').read_text(encoding='utf-8')
    if not fragment.strip():
        raise ValueError('HTML body is empty.')
    parser = Fragment(source)
    parser.feed(fragment)
    parser.close()
    if skip_consistency_check:
        consistency = {'checked': False}
    else:
        consistency = verify_consistency(md_body, md_images, parser)
    cover_file = local_image(source, cover)
    # Validate everything before creating the final output.
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='wechat-package-', dir=output.parent) as temp:
        stage = Path(temp)/'delivery'
        portable = stage/'source'
        portable.mkdir(parents=True)
        for name in ['article.md', 'body.html', 'sources.json', 'README.md']:
            file = source/name
            if file.is_file() and not (render_md and name == 'body.html'):
                shutil.copy2(file, portable/name)
        if render_md:
            (portable/'body.html').write_text(fragment, encoding='utf-8')
        shutil.copytree(source/'images', portable/'images')
        if not (portable/'README.md').exists():
            (portable/'README.md').write_text('# 文章來源\n\narticle.md 為正文來源；body.html 為同版正文排版片段。\nimages/ 保留原圖與封面，搬移請保留目錄結構。\n獨立 HTML 可複製正文與題目；平台不接受內嵌圖片時使用原圖補入。\n', encoding='utf-8')
        rendered = TEMPLATE.read_text(encoding='utf-8')
        rendered = rendered.replace('@@TITLE@@', html.escape(title)).replace('@@BODY@@', ''.join(parser.output))
        (stage/'article.html').write_text(rendered, encoding='utf-8')
        shutil.copy2(cover_file, stage/('cover'+cover_file.suffix.lower()))
        with zipfile.ZipFile(stage/'source.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
            for file in sorted(portable.rglob('*')):
                if file.is_file():
                    archive.write(file, 'source/'+file.relative_to(portable).as_posix())
        manifest = {'title': title, 'body_images': parser.images,
                    'rendered_from_markdown': render_md,
                    'theme': theme if render_md else None,
                    'consistency_check': consistency,
                    'scope': 'Local packaging only; full semantic parity and platform persistence require separate checks.',
                    'sha256': {p.relative_to(stage).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted(stage.rglob('*')) if p.is_file()}}
        (stage/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        stage.rename(output)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--cover', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--render-md', action='store_true',
                        help='Render article.md to inline-styled body.html using scripts/render_markdown.py before packaging.')
    parser.add_argument('--theme', choices=['editorial', 'tech', 'minimal'], default='editorial',
                        help='Theme used with --render-md (default: editorial).')
    parser.add_argument('--link-style', choices=['visible', 'anchor'], default='visible',
                        help='Link rendering mode used with --render-md (default: visible).')
    parser.add_argument('--skip-consistency-check', action='store_true',
                        help='Skip lightweight Markdown/HTML image, URL, and length parity checks.')
    args = parser.parse_args()
    try:
        result = package(args.source, args.cover, args.output,
                         skip_consistency_check=args.skip_consistency_check,
                         render_md=args.render_md, theme=args.theme, link_style=args.link_style)
        print(json.dumps({'output': str(args.output.resolve()), 'title': result['title'],
                          'rendered_from_markdown': result['rendered_from_markdown'],
                          'theme': result['theme'],
                          'consistency_check': result['consistency_check']}, ensure_ascii=False))
    except (ValueError, OSError) as exc:
        parser.exit(1, str(exc)+'\n')


if __name__ == '__main__':
    main()
