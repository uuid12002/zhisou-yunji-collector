"""Copyright (c) 2026 合肥域明科技. MIT."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('viewer', ROOT / 'examples/result_viewer.py')
viewer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(viewer)


class ResultViewerTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / 'examples/sample-result.json').read_text(encoding='utf-8'))

    def test_sample(self):
        self.assertIn(self.data['question'], viewer.render(self.data))

    def test_text_is_escaped(self):
        self.data['answer'] = '<script>alert("x")</script>'
        page = viewer.render(self.data)
        self.assertNotIn('<script>', page)
        self.assertIn('&lt;script&gt;', page)

    def test_unsafe_urls_are_not_links(self):
        for url in ['javascript:alert(1)', 'data:text/html,x', 'https://u:p@example.com',
                    'file:///etc/passwd', '//example.com', 'https://', 'https://[x',
                    'https://example.com:abc', 'https://example.com\n/x', 'https://example.com\\x']:
            with self.subTest(url=url):
                self.assertFalse(viewer.allowed_url(url))
                self.data['sources'] = [{'title': 'demo', 'url': url}]
                self.assertNotIn('<a href=', viewer.render(self.data))

    def test_valid_url_and_attribute_escaping(self):
        url = 'https://example.com/?q="hello"&lang=zh'
        self.data['sources'] = [{'title': '<b>title</b>', 'url': url}]
        page = viewer.render(self.data)
        self.assertTrue(viewer.allowed_url(url))
        self.assertIn('&quot;hello&quot;&amp;lang=zh', page)
        self.assertIn('&lt;b&gt;title&lt;/b&gt;', page)

    def test_invalid_shapes(self):
        bad = [None, [], {}, dict(self.data, extra=True), dict(self.data, answer=1),
               dict(self.data, sources={}), dict(self.data, sources=[{}]),
               dict(self.data, sources=[{'title': 'x', 'url': None}])]
        for value in bad:
            with self.subTest(value=value), self.assertRaises(ValueError):
                viewer.render(value)

    def test_empty_sources_and_no_mutation(self):
        self.data['sources'] = []
        before = copy.deepcopy(self.data)
        self.assertIn('无引用条目', viewer.render(self.data))
        self.assertEqual(before, self.data)

    def test_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'nested/result.html'
            viewer.main(['--input', str(ROOT / 'examples/sample-result.json'), '--output', str(output)])
            self.assertIn('合肥域明科技', output.read_text(encoding='utf-8'))

    def test_invalid_json_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'bad.json'
            output = Path(directory) / 'out.html'
            source.write_text('{', encoding='utf-8')
            with self.assertRaises(SystemExit) as result:
                viewer.main(['--input', str(source), '--output', str(output)])
            self.assertEqual(result.exception.code, 1)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
