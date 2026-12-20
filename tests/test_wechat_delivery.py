import importlib.util
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'wechat-official-account/skills/w0x7ce-wechat-official-account'
spec = importlib.util.spec_from_file_location('wechat_packager', SKILL/'scripts/package_article.py')
packager = importlib.util.module_from_spec(spec)
spec.loader.exec_module(packager)

r_spec = importlib.util.spec_from_file_location('wechat_renderer', SKILL/'scripts/render_markdown.py')
renderer = importlib.util.module_from_spec(r_spec)
r_spec.loader.exec_module(renderer)

d_spec = importlib.util.spec_from_file_location('wechat_draft', SKILL/'scripts/push_wechat_draft.py')
draft_api = importlib.util.module_from_spec(d_spec)
d_spec.loader.exec_module(draft_api)


class WechatDeliveryTests(unittest.TestCase):
    def prepare(self, root):
        source = root/'input'
        (source/'images').mkdir(parents=True)
        shutil.copy2(ROOT/'tests/fixtures/test-image.png', source/'images/cover.png')
        (source/'article.md').write_text('# 測試題目 & 條件\n\n完整正文。\n\n![圖說](images/cover.png)\n', encoding='utf-8')
        (source/'body.html').write_text('<p style="line-height:1.8">完整正文。</p><figure><img src="images/cover.png"><figcaption>圖說</figcaption></figure>', encoding='utf-8')
        return source

    def test_portable_package_survives_relocation_and_keeps_original_assets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.prepare(root)
            output = root/'delivery'
            packager.package(source, 'images/cover.png', output)
            page = (output/'article.html').read_text(encoding='utf-8')
            self.assertIn('data:image/png;base64,', page)
            self.assertNotIn('src="images/', page)
            self.assertIn('測試題目 &amp; 條件', page)
            with zipfile.ZipFile(output/'source.zip') as archive:
                archive.extractall(root/'relocated')
            moved = root/'relocated/source'
            self.assertEqual((source/'article.md').read_bytes(), (moved/'article.md').read_bytes())
            self.assertEqual((source/'images/cover.png').read_bytes(), (moved/'images/cover.png').read_bytes())
            self.assertEqual((output/'cover.png').read_bytes(), (moved/'images/cover.png').read_bytes())
            manifest = json.loads((output/'manifest.json').read_text(encoding='utf-8'))
            for name, digest in manifest['sha256'].items():
                self.assertEqual(packager.hashlib.sha256((output/name).read_bytes()).hexdigest(), digest)

    def test_invalid_assets_and_executable_fragments_fail_without_output(self):
        for fragment in ['<img src="https://example.com/a.png">', '<img src="../secret.png">',
                         '<img src="images/missing.png">', '<script>alert(1)</script>',
                         '<p onclick="alert(1)">bad</p>', '<p style="background:url(https://example.com)">bad</p>']:
            with self.subTest(fragment=fragment), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                source = self.prepare(root)
                (source/'body.html').write_text(fragment, encoding='utf-8')
                with self.assertRaises(ValueError):
                    packager.package(source, 'images/cover.png', root/'delivery')
                self.assertFalse((root/'delivery').exists())

    def test_existing_delivery_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.prepare(root)
            output = root/'delivery'
            output.mkdir()
            (output/'keep.txt').write_text('keep', encoding='utf-8')
            with self.assertRaises(ValueError):
                packager.package(source, 'images/cover.png', output)
            self.assertEqual((output/'keep.txt').read_text(), 'keep')

    def test_consistency_checks_catch_missing_image_url_and_length_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.prepare(root)
            # Missing image in body.html
            (source/'body.html').write_text('<p>完整正文。</p>', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Image mismatch'):
                packager.package(source, 'images/cover.png', root/'out-img')
            # Skip flag allows intentional override
            manifest = packager.package(source, 'images/cover.png', root/'out-skip', skip_consistency_check=True)
            self.assertFalse(manifest['consistency_check']['checked'])

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.prepare(root)
            (source/'article.md').write_text(
                '# 測試題目\n\n參考來源 https://example.com/ref 說明。\n\n![圖說](images/cover.png)\n',
                encoding='utf-8',
            )
            (source/'body.html').write_text(
                '<p>參考來源說明。</p><figure><img src="images/cover.png"><figcaption>圖說</figcaption></figure>',
                encoding='utf-8',
            )
            with self.assertRaisesRegex(ValueError, 'missing from body.html'):
                packager.package(source, 'images/cover.png', root/'out-url')

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.prepare(root)
            long_md = '# 測試題目\n\n' + ('這是一段完整的測試文章內容用來確認長度一致性檢查是否正常工作。' * 2) + '\n\n![圖說](images/cover.png)\n'
            (source/'article.md').write_text(long_md, encoding='utf-8')
            (source/'body.html').write_text(
                '<p>太短了。</p><figure><img src="images/cover.png"><figcaption>圖說</figcaption></figure>',
                encoding='utf-8',
            )
            with self.assertRaisesRegex(ValueError, 'Body length mismatch'):
                packager.package(source, 'images/cover.png', root/'out-len')

    def test_markdown_renderer_themes_and_xss_escaping(self):
        md = (
            '# 完整標題\n\n'
            '## 小節一\n\n'
            '一段包含 **粗體**、*斜體*、~~刪除~~、`code` 與 [官方文件](https://example.com/doc) 的文字。\n\n'
            '> 引用內容 <script>alert(1)</script>\n\n'
            '- 項目 A\n- 項目 B\n\n'
            '1. 步驟一\n2. 步驟二\n\n'
            '| 欄一 | 欄二 |\n| --- | --- |\n| 值1 | 值2 |\n\n'
            '```python\nprint("<tag>")\n```\n\n'
            '---\n\n'
            '![封面圖說](images/cover.png)\n'
        )
        for theme in ('editorial', 'tech', 'minimal'):
            with self.subTest(theme=theme):
                title, body = renderer.render_markdown(md, theme=theme, link_style='visible')
                self.assertEqual(title, '完整標題')
                self.assertNotIn('<h1', body)
                self.assertNotIn('<script>', body)
                self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', body)
                self.assertIn('https://example.com/doc', body)
                self.assertIn('<table ', body)
                self.assertIn('<figcaption', body)
                self.assertIn('images/cover.png', body)
                self.assertIn('&lt;tag&gt;', body)
                self.assertNotIn('font-family:-apple-system,BlinkMacSystemFont,"', body)
                self.assertIn("font-family:-apple-system,BlinkMacSystemFont,'PingFang TC'", body)

        with self.assertRaisesRegex(ValueError, 'Unsupported link scheme'):
            renderer.render_markdown('# T\n\n[bad](javascript:alert(1))')

    def test_package_with_render_md_end_to_end(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root/'input'
            (source/'images').mkdir(parents=True)
            shutil.copy2(ROOT/'tests/fixtures/test-image.png', source/'images/cover.png')
            (source/'article.md').write_text(
                '# 端到端渲染測試\n\n## 背景\n\n參考 [連結](https://example.com/a) 說明完整內容。\n\n![圖片說明](images/cover.png)\n',
                encoding='utf-8',
            )
            manifest = packager.package(source, 'images/cover.png', root/'delivery', render_md=True, theme='tech')
            self.assertTrue(manifest['rendered_from_markdown'])
            self.assertEqual(manifest['theme'], 'tech')
            self.assertTrue(manifest['consistency_check']['checked'])
            self.assertFalse((source/'body.html').exists())
            page = (root/'delivery/article.html').read_text(encoding='utf-8')
            self.assertIn('data:image/png;base64,', page)
            self.assertIn('#1d4ed8', page)

    def test_draft_api_dry_run_and_missing_credentials(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root/'input'
            (source/'images').mkdir(parents=True)
            shutil.copy2(ROOT/'tests/fixtures/test-image.png', source/'images/cover.png')
            (source/'article.md').write_text('# 草稿測試\n\n完整正文內容。\n\n![圖說](images/cover.png)\n', encoding='utf-8')
            with patch.dict(os.environ, {'WECHAT_APP_ID': '', 'WECHAT_APP_SECRET': ''}, clear=False):
                summary = draft_api.push_draft(source, 'images/cover.png', apply=False, render_md=True, theme='minimal')
                self.assertEqual(summary['mode'], 'dry-run')
                self.assertEqual(summary['body_image_count'], 1)
                self.assertFalse(summary['credentials_present'])
                with self.assertRaisesRegex(ValueError, 'WECHAT_APP_ID'):
                    draft_api.push_draft(source, 'images/cover.png', apply=True, render_md=True)


if __name__ == '__main__':
    unittest.main()
