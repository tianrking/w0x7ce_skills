"""Zero-dependency Markdown to WeChat Official Account inline-styled HTML renderer.

Supports headings (h2-h4; leading h1 is treated as the article title and omitted),
paragraphs, bold, italic, strikethrough, inline code, links, images with captions,
blockquotes, ordered/unordered lists, fenced code blocks, pipe tables, and rules.
"""
import argparse
import html
from pathlib import Path
import re
from urllib.parse import urlsplit

THEMES = {
    'editorial': {
        'section': "font-family:-apple-system,BlinkMacSystemFont,'PingFang TC','PingFang SC','Noto Sans CJK TC','Microsoft JhengHei',sans-serif;font-size:15.5px;line-height:1.85;color:#2c2f33;letter-spacing:0.02em;word-break:break-word;",
        'h2': 'margin:28px 0 14px;padding:2px 0 2px 12px;border-left:4px solid #2b4c59;font-size:19px;font-weight:700;line-height:1.45;color:#1d2b30;',
        'h3': 'margin:22px 0 10px;font-size:16.5px;font-weight:700;line-height:1.5;color:#2b4c59;',
        'h4': 'margin:18px 0 8px;font-size:15.5px;font-weight:700;line-height:1.5;color:#33393d;',
        'p': 'margin:0 0 16px;font-size:15.5px;line-height:1.85;color:#2c2f33;',
        'blockquote': 'margin:16px 0 18px;padding:12px 16px;border-left:3px solid #8fa3aa;background:#f5f7f8;color:#4a555a;font-size:14.5px;line-height:1.75;',
        'ul': 'margin:0 0 16px;padding-left:22px;color:#2c2f33;',
        'ol': 'margin:0 0 16px;padding-left:22px;color:#2c2f33;',
        'li': 'margin:0 0 6px;font-size:15.5px;line-height:1.8;',
        'strong': 'font-weight:700;color:#1a2226;',
        'em': 'font-style:italic;color:#3d464a;',
        'del': 'text-decoration:line-through;color:#7a858a;',
        'code': 'padding:2px 5px;border-radius:3px;background:#f0f3f5;color:#234452;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13.5px;',
        'pre': 'margin:16px 0 18px;padding:14px 16px;border-radius:6px;background:#f4f6f7;border:1px solid #e2e8ea;overflow-x:auto;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;line-height:1.6;color:#222b2e;white-space:pre-wrap;word-break:break-word;',
        'a': 'color:#2b6376;text-decoration:underline;word-break:break-all;',
        'url_hint': 'font-size:13px;color:#5c6c73;word-break:break-all;',
        'figure': 'margin:20px 0;text-align:center;',
        'img': 'display:block;max-width:100%;height:auto;margin:0 auto;border-radius:4px;',
        'figcaption': 'margin-top:8px;font-size:12.5px;line-height:1.55;color:#68747a;',
        'table_wrap': 'margin:16px 0 20px;overflow-x:auto;',
        'table': 'width:100%;border-collapse:collapse;font-size:14px;line-height:1.6;color:#2c2f33;',
        'th': 'padding:8px 10px;border:1px solid #d7dfe2;background:#eef2f4;font-weight:700;text-align:left;color:#1d2b30;',
        'td': 'padding:8px 10px;border:1px solid #e1e7ea;vertical-align:top;',
        'td_alt': 'padding:8px 10px;border:1px solid #e1e7ea;vertical-align:top;background:#fafbfb;',
        'hr': 'margin:26px 0;border:none;border-top:1px solid #dce2e5;',
    },
    'tech': {
        'section': "font-family:-apple-system,BlinkMacSystemFont,'PingFang TC','PingFang SC','Noto Sans CJK TC','Microsoft JhengHei',sans-serif;font-size:15px;line-height:1.8;color:#1f2933;letter-spacing:0.015em;word-break:break-word;",
        'h2': 'margin:28px 0 12px;padding:6px 12px;border-left:4px solid #1d4ed8;background:#eff6ff;font-size:18px;font-weight:700;line-height:1.45;color:#1e3a8a;',
        'h3': 'margin:20px 0 10px;font-size:16px;font-weight:700;line-height:1.5;color:#1d4ed8;',
        'h4': 'margin:16px 0 8px;font-size:15px;font-weight:700;line-height:1.5;color:#1f2933;',
        'p': 'margin:0 0 14px;font-size:15px;line-height:1.8;color:#1f2933;',
        'blockquote': 'margin:14px 0 16px;padding:10px 14px;border-left:3px solid #3b82f6;background:#f8fafc;color:#475569;font-size:14px;line-height:1.75;',
        'ul': 'margin:0 0 14px;padding-left:22px;color:#1f2933;',
        'ol': 'margin:0 0 14px;padding-left:22px;color:#1f2933;',
        'li': 'margin:0 0 5px;font-size:15px;line-height:1.75;',
        'strong': 'font-weight:700;color:#0f172a;',
        'em': 'font-style:italic;color:#334155;',
        'del': 'text-decoration:line-through;color:#64748b;',
        'code': 'padding:2px 5px;border-radius:3px;background:#e2e8f0;color:#0f172a;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;',
        'pre': 'margin:16px 0 18px;padding:14px 16px;border-radius:6px;background:#0f172a;overflow-x:auto;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12.5px;line-height:1.65;color:#e2e8f0;white-space:pre-wrap;word-break:break-word;',
        'a': 'color:#1d4ed8;text-decoration:underline;word-break:break-all;',
        'url_hint': 'font-size:12.5px;color:#64748b;word-break:break-all;',
        'figure': 'margin:18px 0;text-align:center;',
        'img': 'display:block;max-width:100%;height:auto;margin:0 auto;border:1px solid #e2e8f0;border-radius:4px;',
        'figcaption': 'margin-top:7px;font-size:12.5px;line-height:1.5;color:#64748b;',
        'table_wrap': 'margin:16px 0 18px;overflow-x:auto;',
        'table': 'width:100%;border-collapse:collapse;font-size:13.5px;line-height:1.55;color:#1f2933;',
        'th': 'padding:8px 10px;border:1px solid #cbd5e1;background:#e2e8f0;font-weight:700;text-align:left;color:#0f172a;',
        'td': 'padding:8px 10px;border:1px solid #e2e8f0;vertical-align:top;',
        'td_alt': 'padding:8px 10px;border:1px solid #e2e8f0;vertical-align:top;background:#f8fafc;',
        'hr': 'margin:24px 0;border:none;border-top:1px solid #cbd5e1;',
    },
    'minimal': {
        'section': "font-family:-apple-system,BlinkMacSystemFont,'PingFang TC','PingFang SC','Noto Sans CJK TC','Microsoft JhengHei',sans-serif;font-size:15.5px;line-height:1.9;color:#111111;letter-spacing:0.02em;word-break:break-word;",
        'h2': 'margin:30px 0 14px;padding-bottom:6px;border-bottom:1px solid #111111;font-size:18.5px;font-weight:700;line-height:1.45;color:#111111;',
        'h3': 'margin:22px 0 10px;font-size:16.5px;font-weight:700;line-height:1.5;color:#222222;',
        'h4': 'margin:18px 0 8px;font-size:15.5px;font-weight:700;line-height:1.5;color:#333333;',
        'p': 'margin:0 0 16px;font-size:15.5px;line-height:1.9;color:#1a1a1a;',
        'blockquote': 'margin:16px 0 18px;padding:10px 16px;border-left:2px solid #222222;color:#444444;font-size:14.5px;line-height:1.8;',
        'ul': 'margin:0 0 16px;padding-left:22px;color:#1a1a1a;',
        'ol': 'margin:0 0 16px;padding-left:22px;color:#1a1a1a;',
        'li': 'margin:0 0 6px;font-size:15.5px;line-height:1.85;',
        'strong': 'font-weight:700;color:#000000;',
        'em': 'font-style:italic;color:#333333;',
        'del': 'text-decoration:line-through;color:#777777;',
        'code': 'padding:1px 5px;border:1px solid #e5e5e5;border-radius:3px;background:#fafafa;color:#111111;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13.5px;',
        'pre': 'margin:16px 0 18px;padding:14px 16px;border:1px solid #e5e5e5;background:#fafafa;overflow-x:auto;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;line-height:1.6;color:#111111;white-space:pre-wrap;word-break:break-word;',
        'a': 'color:#111111;text-decoration:underline;word-break:break-all;',
        'url_hint': 'font-size:13px;color:#555555;word-break:break-all;',
        'figure': 'margin:22px 0;text-align:center;',
        'img': 'display:block;max-width:100%;height:auto;margin:0 auto;',
        'figcaption': 'margin-top:8px;font-size:12.5px;line-height:1.55;color:#666666;',
        'table_wrap': 'margin:16px 0 20px;overflow-x:auto;',
        'table': 'width:100%;border-collapse:collapse;font-size:14px;line-height:1.6;color:#111111;',
        'th': 'padding:8px 10px;border-bottom:2px solid #111111;font-weight:700;text-align:left;',
        'td': 'padding:8px 10px;border-bottom:1px solid #e5e5e5;vertical-align:top;',
        'td_alt': 'padding:8px 10px;border-bottom:1px solid #e5e5e5;vertical-align:top;',
        'hr': 'margin:28px 0;border:none;border-top:1px solid #d4d4d4;',
    },
}

IMG_LINE_RE = re.compile(r'^\s*!\[([^\]]*)\]\(<?([^\s)>]+)>?(?:\s+"([^"]*)")?\)\s*$')
INLINE_TOKEN_RE = re.compile(
    r'(`[^`]+`)'                                           # 1: inline code
    r'|(!\[([^\]]*)\]\(<?([^\s)>]+)>?(?:\s+"[^"]*")?\))'   # 2,3,4: inline image
    r'|(\[([^\]]+)\]\(<?([^\s)>]+)>?(?:\s+"[^"]*")?\))'    # 5,6,7: link
    r'|(\*\*([^*\n]+)\*\*)'                                # 8,9: bold
    r'|(\*([^*\n]+)\*)'                                    # 10,11: italic
    r'|(~~([^~\n]+)~~)'                                    # 12,13: strikethrough
    r'|(https?://[^\s<>()"\'`，。；：！？）》]+)'            # 14: bare URL
)


def _safe_href(url):
    scheme = urlsplit(url.strip()).scheme.lower()
    if scheme in {'', 'http', 'https', 'mailto'}:
        return url.strip()
    raise ValueError('Unsupported link scheme in Markdown: ' + url)


def _render_inline(text, style, link_style='visible'):
    out = []
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(text):
        if m.start() > pos:
            out.append(html.escape(text[pos:m.start()]))
        if m.group(1):  # inline code
            code = html.escape(m.group(1)[1:-1])
            out.append(f'<code style="{style["code"]}">{code}</code>')
        elif m.group(2):  # inline image inside paragraph
            alt = html.escape(m.group(3), quote=True)
            src = html.escape(m.group(4), quote=True)
            out.append(f'<img src="{src}" alt="{alt}" style="{style["img"]}">')
        elif m.group(5):  # link
            label_raw, url_raw = m.group(6), m.group(7)
            href = html.escape(_safe_href(url_raw), quote=True)
            label = html.escape(label_raw)
            out.append(f'<a href="{href}" style="{style["a"]}">{label}</a>')
            if link_style == 'visible' and url_raw.strip().startswith(('http://', 'https://')) and url_raw.strip() not in label_raw:
                out.append(f' <span style="{style["url_hint"]}">({html.escape(url_raw.strip())})</span>')
        elif m.group(8):  # bold
            inner = _render_inline(m.group(9), style, link_style)
            out.append(f'<strong style="{style["strong"]}">{inner}</strong>')
        elif m.group(10):  # italic
            inner = _render_inline(m.group(11), style, link_style)
            out.append(f'<em style="{style["em"]}">{inner}</em>')
        elif m.group(12):  # strikethrough
            inner = _render_inline(m.group(13), style, link_style)
            out.append(f'<del style="{style["del"]}">{inner}</del>')
        elif m.group(14):  # bare url
            url_raw = m.group(14)
            href = html.escape(_safe_href(url_raw), quote=True)
            out.append(f'<a href="{href}" style="{style["a"]}">{href}</a>')
        pos = m.end()
    if pos < len(text):
        out.append(html.escape(text[pos:]))
    return ''.join(out)


def _split_table_row(line):
    row = line.strip()
    if row.startswith('|'):
        row = row[1:]
    if row.endswith('|'):
        row = row[:-1]
    return [cell.strip() for cell in row.split('|')]


def _is_table_separator(line):
    cells = _split_table_row(line)
    return bool(cells) and all(re.fullmatch(r':?-{3,}:?', c) for c in cells)


def render_markdown(markdown_text, theme='editorial', link_style='visible'):
    """Render Markdown article text into a WeChat-compatible inline-styled HTML fragment.

    Returns (title, html_fragment). If the first non-empty line is `# Title`, it is
    extracted as `title` and excluded from `html_fragment`.
    """
    if theme not in THEMES:
        raise ValueError(f'Unknown theme {theme!r}. Choose from: {", ".join(THEMES)}.')
    if link_style not in {'visible', 'anchor'}:
        raise ValueError(f'Unknown link_style {link_style!r}. Choose visible or anchor.')
    style = THEMES[theme]
    lines = markdown_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')

    title = ''
    start = 0
    while start < len(lines) and not lines[start].strip():
        start += 1
    if start < len(lines) and re.match(r'^#\s+\S', lines[start]):
        title = re.sub(r'^#\s+', '', lines[start]).strip()
        start += 1

    blocks = []
    i = start
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        # Fenced code block
        fence = re.match(r'^```([A-Za-z0-9_+-]*)\s*$', stripped)
        if fence:
            code_lines = []
            i += 1
            while i < n and not re.match(r'^```\s*$', lines[i].strip()):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            escaped = html.escape('\n'.join(code_lines))
            blocks.append(f'<pre style="{style["pre"]}"><code>{escaped}</code></pre>')
            continue

        # Horizontal rule
        if re.fullmatch(r'(?:-{3,}|\*{3,}|_{3,})', stripped):
            blocks.append(f'<hr style="{style["hr"]}">')
            i += 1
            continue

        # Headings h2-h4 (downgrade extra h1 in body to h2 so fragment contains no h1)
        heading = re.match(r'^(#{1,4})\s+(.+?)\s*#*$', stripped)
        if heading:
            level = max(2, len(heading.group(1)))
            tag = f'h{level}'
            content = _render_inline(heading.group(2), style, link_style)
            blocks.append(f'<{tag} style="{style[tag]}">{content}</{tag}>')
            i += 1
            continue

        # Standalone image -> figure + figcaption
        img_m = IMG_LINE_RE.match(line)
        if img_m:
            alt_raw, src_raw, title_raw = img_m.group(1).strip(), img_m.group(2).strip(), (img_m.group(3) or '').strip()
            alt_esc = html.escape(alt_raw, quote=True)
            src_esc = html.escape(src_raw, quote=True)
            caption_raw = title_raw or alt_raw
            fig = f'<figure style="{style["figure"]}"><img src="{src_esc}" alt="{alt_esc}" style="{style["img"]}">'
            if caption_raw:
                fig += f'<figcaption style="{style["figcaption"]}">{html.escape(caption_raw)}</figcaption>'
            fig += '</figure>'
            blocks.append(fig)
            i += 1
            continue

        # Blockquote
        if stripped.startswith('>'):
            quote_lines = []
            while i < n and lines[i].strip().startswith('>'):
                quote_lines.append(re.sub(r'^\s*>\s?', '', lines[i]))
                i += 1
            inner_html = '<br>'.join(_render_inline(q, style, link_style) for q in quote_lines)
            blocks.append(f'<blockquote style="{style["blockquote"]}"><p style="margin:0;">{inner_html}</p></blockquote>')
            continue

        # GFM pipe table
        if '|' in line and i + 1 < n and '|' in lines[i + 1] and _is_table_separator(lines[i + 1]):
            headers = _split_table_row(line)
            i += 2
            rows = []
            while i < n and '|' in lines[i] and lines[i].strip():
                rows.append(_split_table_row(lines[i]))
                i += 1
            thead = ''.join(f'<th style="{style["th"]}">{_render_inline(h, style, link_style)}</th>' for h in headers)
            tbody_parts = []
            for r_idx, row in enumerate(rows):
                td_style = style['td_alt'] if r_idx % 2 == 1 else style['td']
                cells = row + [''] * max(0, len(headers) - len(row))
                tds = ''.join(f'<td style="{td_style}">{_render_inline(c, style, link_style)}</td>' for c in cells[:len(headers)])
                tbody_parts.append(f'<tr>{tds}</tr>')
            blocks.append(
                f'<section style="{style["table_wrap"]}"><table style="{style["table"]}">'
                f'<thead><tr>{thead}</tr></thead><tbody>{"".join(tbody_parts)}</tbody></table></section>'
            )
            continue

        # Unordered list
        if re.match(r'^[-*+]\s+', stripped):
            items = []
            while i < n and re.match(r'^\s*[-*+]\s+', lines[i]):
                item_text = re.sub(r'^\s*[-*+]\s+', '', lines[i])
                items.append(f'<li style="{style["li"]}">{_render_inline(item_text, style, link_style)}</li>')
                i += 1
            blocks.append(f'<ul style="{style["ul"]}">{"".join(items)}</ul>')
            continue

        # Ordered list
        if re.match(r'^\d+[.)]\s+', stripped):
            items = []
            while i < n and re.match(r'^\s*\d+[.)]\s+', lines[i]):
                item_text = re.sub(r'^\s*\d+[.)]\s+', '', lines[i])
                items.append(f'<li style="{style["li"]}">{_render_inline(item_text, style, link_style)}</li>')
                i += 1
            blocks.append(f'<ol style="{style["ol"]}">{"".join(items)}</ol>')
            continue

        # Paragraph (collect consecutive plain lines)
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith(('```', '#', '>', '---', '***', '___'))
                    or re.match(r'^[-*+]\s+', nxt) or re.match(r'^\d+[.)]\s+', nxt)
                    or IMG_LINE_RE.match(lines[i])
                    or ('|' in lines[i] and i + 1 < n and _is_table_separator(lines[i + 1]))):
                break
            para_lines.append(nxt)
            i += 1
        joined = '<br>'.join(_render_inline(pl, style, link_style) for pl in para_lines)
        blocks.append(f'<p style="{style["p"]}">{joined}</p>')

    body_html = f'<section style="{style["section"]}">\n' + '\n'.join(blocks) + '\n</section>\n'
    return title, body_html


def main():
    parser = argparse.ArgumentParser(description='Render Markdown into a WeChat-compatible inline-styled HTML fragment.')
    parser.add_argument('--input', type=Path, required=True, help='Path to article.md')
    parser.add_argument('--output', type=Path, required=True, help='Output path for body.html')
    parser.add_argument('--theme', choices=sorted(THEMES), default='editorial', help='Visual theme (default: editorial)')
    parser.add_argument('--link-style', choices=['visible', 'anchor'], default='visible',
                        help='visible keeps full URLs readable for WeChat; anchor emits <a> only.')
    args = parser.parse_args()
    markdown_text = args.input.read_text(encoding='utf-8')
    title, body_html = render_markdown(markdown_text, theme=args.theme, link_style=args.link_style)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(body_html, encoding='utf-8')
    print(f'Rendered {args.input} -> {args.output} (theme={args.theme}, title={title!r})')


if __name__ == '__main__':
    main()
