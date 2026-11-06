"""Offline result display example. Copyright (c) 2026 合肥域明科技. MIT."""
import argparse
import html
import json
from pathlib import Path
from urllib.parse import urlsplit


def validate(data):
    if not isinstance(data, dict) or set(data) != {'question', 'answer', 'sources'}:
        raise ValueError('Expected question, answer and sources fields')
    if not all(isinstance(data[k], str) for k in ('question', 'answer')):
        raise ValueError('question and answer must be strings')
    if not isinstance(data['sources'], list):
        raise ValueError('sources must be a list')
    for source in data['sources']:
        if not isinstance(source, dict) or set(source) != {'title', 'url'}:
            raise ValueError('Each source needs title and url')
        if not all(isinstance(v, str) for v in source.values()):
            raise ValueError('Source values must be strings')
    return data


def allowed_url(value):
    if any(ord(c) <= 32 for c in value) or '\\' in value:
        return False
    try:
        u = urlsplit(value)
        return (u.scheme in ('http', 'https') and bool(u.hostname)
                and u.username is None and u.password is None
                and (u.port is None or 1 <= u.port <= 65535))
    except ValueError:
        return False


def render(data):
    validate(data)
    esc = html.escape
    items = []
    for source in data['sources']:
        title, url = esc(source['title']), esc(source['url'])
        if allowed_url(source['url']):
            item = f'<a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a>'
        else:
            item = f'<span>{title}</span> <small>（文字地址）</small>'
        items.append(f'<li>{item}<div class="url">{url}</div></li>')
    source_html = ''.join(items) or '<li>无引用条目</li>'
    raw = esc(json.dumps(data, ensure_ascii=False, indent=2))
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>智叟云集 · 离线结果展示</title>
<style>
body{{margin:0;background:#f3f6fa;color:#182b40;font:16px/1.7 system-ui,sans-serif}}
main{{max-width:960px;margin:32px auto;padding:0 20px}}
header,section{{background:white;padding:24px;margin:18px 0;border-radius:12px}}
h1{{font-size:27px;margin:0}}h2{{font-size:20px;margin:0 0 12px}}
.brand,small{{color:#53677d}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}
.url{{overflow-wrap:anywhere;color:#53677d;font-size:14px}}a{{color:#175fc3}}
</style></head><body><main><header><h1>智叟云集 · 离线结果展示</h1>
<p class="brand">这是合肥域明科技的智叟云集系统的一个采集功能。</p>
<p>当前页面使用人工编写的演示数据。</p></header>
<section><h2>📋 问题</h2><p>{esc(data['question'])}</p></section>
<section><h2>📝 正文</h2><pre>{esc(data['answer'])}</pre></section>
<section><h2>🔗 引用</h2><ul>{source_html}</ul></section>
<section><h2>🧩 JSON</h2><pre>{raw}</pre></section>
</main></body></html>'''


def main(argv=None):
    parser = argparse.ArgumentParser(description='Render an offline result JSON as HTML')
    parser.add_argument('--input', type=Path, default=Path(__file__).with_name('sample-result.json'))
    parser.add_argument('--output', type=Path, default=Path('demo-output/result.html'))
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding='utf-8-sig'))
        page = render(data)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(page, encoding='utf-8')
    except (OSError, ValueError) as error:
        parser.exit(1, f'Error: {error}\n')
    print(f'Created: {args.output}')


if __name__ == '__main__':
    main()
