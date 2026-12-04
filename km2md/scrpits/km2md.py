#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""km2md：把 kityminder / DesktopNaotu 的 .km 脑图转换为大纲式 Markdown。

用法：
    python km2md.py 计划.km
    python km2md.py 脑图目录 -o 输出目录 --extract-images

输入支持 kityminder / DesktopNaotu 的 .km，以及 FreeMind 的 .mm；
输出文件名：<源文件名>-yyyymmdd.km.md（.mm 源为 .mm.md）；yyyymmdd 取**源文件日期**
（创建时间与最后修改时间中较早者，规避拷贝/迁移重置创建时间），同日重跑覆盖。
"""
import argparse
import base64
import binascii
import datetime
import json
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

MAX_HEADING_DEPTH = 5  # 深度 0..5 → H1..H6，更深的节点退化为嵌套加粗列表项
NO_TEXT = '（无文本）'

# 叶子文本开头的序号标记：整组叶子都命中时输出有序列表，并去掉原序号
ORDER_MARK = re.compile(
    r'^(?:'
    r'\d{1,3}[.、．)](?!\d)\s*'
    r'|[（(][0-9一二三四五六七八九十]{1,3}[）)]\s*'
    r'|[①-⑳][.、．]?\s*'
    r'|[一二三四五六七八九十]{1,3}[、.．]\s*'
    r')'
)

# 备注行首若是 Markdown 块级标记，插反斜杠转义，避免破坏文档结构
_ESCAPE_START = re.compile(r'^(\s*)(?:#{1,6}(?:\s|$)|>|`{3,}|[-=*_]{2,}\s*$|[-*+](?:\s|$))')
# 有序列表行（1. / 1)）：反斜杠必须插在分隔符前，"\\1" 不是合法转义
_ESCAPE_ORDERED = re.compile(r'^(\s*)(\d{1,3})([.)])(?:\s|$)')


def load_km(text):
    """解析 .km 文本，返回统一带 root 的字典；兼容 v1.4+ 与 v1.1.3（顶层 data/children）。"""
    km = json.loads(text)
    if not isinstance(km, dict):
        raise ValueError('.km 顶层不是 JSON 对象')
    if isinstance(km.get('root'), dict):
        return km
    if 'data' in km or 'children' in km:
        return {'root': km}
    raise ValueError('无法识别的 .km 结构（缺少 root 或 data 字段）')


def _mm_node(node):
    """FreeMind <node> → km 节点：TEXT/LINK 属性 + richcontent(NOTE→note, NODE→text)。"""
    text = (node.get('TEXT') or '').strip()
    data = {}
    if text:
        data['text'] = text
    for child in node:
        if child.tag != 'richcontent':
            continue
        plain = ''.join(child.itertext()).strip()
        if not plain:
            continue
        if (child.get('TYPE') or '').upper() == 'NOTE':
            data['note'] = plain
        elif not text:
            data['text'] = plain
    link = node.get('LINK')
    if link:
        data['hyperlink'] = link
    children = [_mm_node(child) for child in node if child.tag == 'node']
    result = {'data': data}
    if children:
        result['children'] = children
    return result


def load_mm(text):
    """解析 FreeMind .mm 文本，返回统一带 root 的字典（复用 km 的渲染管线）。"""
    root = ET.fromstring(text)
    node = root if root.tag == 'node' else root.find('node')
    if node is None or node.tag != 'node':
        raise ValueError('.mm 缺少根 <node> 元素')
    return {'root': _mm_node(node)}


def _root_of(km):
    root = km.get('root')
    if isinstance(root, dict):
        return root
    if 'data' in km or 'children' in km:
        return km
    raise ValueError('无法识别的 .km 结构（缺少 root 或 data 字段）')


def _data(node):
    data = node.get('data')
    return data if isinstance(data, dict) else {}


def _children(node):
    children = node.get('children')
    return children if isinstance(children, list) else []


def _node_text(node):
    text = _data(node).get('text')
    return text.strip() if isinstance(text, str) else ''


def _flat(text):
    return re.sub(r'\s+', ' ', text).strip()


def _escape_block_line(line):
    match = _ESCAPE_START.match(line)
    if match:
        return line[:match.end(1)] + '\\' + line[match.end(1):]
    match = _ESCAPE_ORDERED.match(line)
    if match:
        return line[:match.start(3)] + '\\' + line[match.start(3):]
    return line


def _md_link(label, url):
    label = _flat(label).replace('[', '\\[').replace(']', '\\]')
    target = f'<{url}>' if re.search(r'[\s()<>]', url) else url
    return f'[{label}]({target})'


def _body_lines(node, indent, ctx):
    """节点自身的备注 / 链接 / 图片，按备注 → 链接 → 图片的顺序输出为正文行。"""
    data = _data(node)
    lines = []

    note = data.get('note')
    if isinstance(note, str) and note.strip():
        for raw in note.strip().split('\n'):
            if raw.strip():
                lines.append(indent + _escape_block_line(raw.rstrip()))
            else:
                lines.append('')

    url = data.get('hyperlink')
    if isinstance(url, str) and url.strip():
        title = data.get('hyperlinkTitle')
        label = title if isinstance(title, str) and title.strip() else (_flat(_node_text(node)) or url.strip())
        lines.append(indent + _md_link(label, url.strip()))

    image = data.get('image')
    if isinstance(image, str) and image:
        title = data.get('imageTitle')
        label = title if isinstance(title, str) and title.strip() else (_flat(_node_text(node)) or '图片')
        if image.startswith('data:'):
            if ctx.image_writer is not None:
                ref = ctx.image_writer(image)
                if ref:
                    lines.append(indent + '!' + _md_link(label, ref))
            else:
                ctx.stats['skipped_images'] += 1
        else:
            lines.append(indent + '!' + _md_link(label, image))

    return lines


def _leaf_block(nodes, indent, ctx):
    """一组同级叶子 → 一个列表块（整组带序号则有序，否则无序）。"""
    texts = [_node_text(node) or NO_TEXT for node in nodes]
    ordered = bool(texts) and all(ORDER_MARK.match(text) for text in texts)
    pad = '  ' * indent
    lines = []
    for index, (node, text) in enumerate(zip(nodes, texts), 1):
        if ordered:
            text = ORDER_MARK.sub('', text, count=1).strip() or NO_TEXT
            marker = f'{index}. '
        else:
            marker = '- '
        content_pad = pad + ' ' * len(marker)
        parts = text.split('\n')
        lines.append(pad + marker + parts[0])
        for part in parts[1:]:
            lines.append(content_pad + part.rstrip() if part.strip() else '')
        lines.extend(_body_lines(node, content_pad, ctx))
        ctx.stats['nodes'] += 1
        ctx.stats['leaves'] += 1
    return lines


def _deep_item_block(node, indent, ctx):
    """超过 H6 的节点 → 嵌套加粗列表项，子树继续用嵌套列表。"""
    pad = '  ' * indent
    lines = [f'{pad}- **{_flat(_node_text(node)) or NO_TEXT}**']
    lines.extend(_body_lines(node, pad + '  ', ctx))
    ctx.stats['nodes'] += 1
    children = _children(node)
    leaves = [child for child in children if not _children(child)]
    internals = [child for child in children if _children(child)]
    if leaves:
        lines.extend(_leaf_block(leaves, indent + 1, ctx))
    for child in internals:
        lines.extend(_deep_item_block(child, indent + 1, ctx))
    return lines


def _heading_blocks(node, depth, ctx):
    """节点 → 标题块 + 正文块 + 叶子列表块 + 子章节块。"""
    children = _children(node)
    leaves = [child for child in children if not _children(child)]
    internals = [child for child in children if _children(child)]
    ctx.stats['nodes'] += 1

    blocks = [[('#' * (depth + 1)) + ' ' + (_flat(_node_text(node)) or NO_TEXT)]]
    body = _body_lines(node, '', ctx)
    if body:
        blocks.append(body)
    if leaves:
        blocks.append(_leaf_block(leaves, 0, ctx))
    for child in internals:
        if depth + 1 <= MAX_HEADING_DEPTH:
            blocks.extend(_heading_blocks(child, depth + 1, ctx))
        else:
            blocks.append(_deep_item_block(child, 0, ctx))
    return blocks


class _Ctx:
    __slots__ = ('stats', 'image_writer')

    def __init__(self, stats, image_writer):
        self.stats = stats
        self.image_writer = image_writer


def km_to_markdown(km, stats=None, image_writer=None):
    """把已解析的 .km JSON 转成 Markdown 文本。stats 回填节点/叶子/跳过图片计数。"""
    stats = stats if stats is not None else {}
    stats.setdefault('nodes', 0)
    stats.setdefault('leaves', 0)
    stats.setdefault('skipped_images', 0)
    ctx = _Ctx(stats, image_writer)

    blocks = _heading_blocks(_root_of(km), 0, ctx)
    lines = []
    for block in blocks:
        if lines:
            lines.append('')
        lines.extend(block)
    return '\n'.join(lines) + '\n'


@dataclass
class ConvertResult:
    source: Path
    output: Path
    nodes: int
    leaves: int
    skipped_images: int


def source_date(path):
    """源文件的日期戳 yyyymmdd：取「创建时间」与「最后修改时间」中较早者。

    Windows 下 st_ctime 即创建时间，但拷贝/迁移会把它重置成拷贝时刻，因此与 mtime 取较早者
    以还原文件真实的年头。取不到 stat 时抛 OSError，由调用方处理。
    """
    st = Path(path).stat()
    created = getattr(st, 'st_birthtime', None) or st.st_ctime
    earliest = min(created, st.st_mtime)
    return datetime.date.fromtimestamp(earliest).strftime('%Y%m%d')


def convert_file(source, out_dir=None, extract_images=False, stamp=None):
    """转换单个 .km / .mm 文件，返回 ConvertResult。"""
    source = Path(source)
    raw = source.read_text(encoding='utf-8-sig')
    if source.suffix.lower() == '.mm':
        km = load_mm(raw)
    else:
        km = load_km(raw)
    out_dir = Path(out_dir) if out_dir is not None else source.parent
    stamp = stamp or source_date(source)
    out_ext = 'mm.md' if source.suffix.lower() == '.mm' else 'km.md'
    stem = source.stem
    if stem.lower().endswith(source.suffix.lower()):
        stem = stem[: -len(source.suffix)]  # 高级学科.km.km → 高级学科，别生成 .km-yyyymmdd.km.md
    output = out_dir / f'{stem}-{stamp}.{out_ext}'
    stats = {}

    write_image = None
    if extract_images:
        assets = out_dir / f'{stem}.km.assets'
        counter = [0]

        def write_image(data_uri):
            counter[0] += 1
            match = re.match(r'data:image/([a-zA-Z0-9.+-]+);base64,(.+)$', data_uri, re.S)
            if not match:
                stats['skipped_images'] += 1
                return None
            ext = {'jpeg': 'jpg', 'svg+xml': 'svg'}.get(match.group(1).lower(), match.group(1).lower())
            try:
                blob = base64.b64decode(match.group(2))
            except (binascii.Error, ValueError):
                stats['skipped_images'] += 1
                return None
            assets.mkdir(parents=True, exist_ok=True)
            path = assets / f'img-{counter[0]:03d}.{ext}'
            path.write_bytes(blob)
            return path.relative_to(out_dir).as_posix()

    markdown = km_to_markdown(km, stats=stats, image_writer=write_image)
    out_dir.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding='utf-8', newline='\n')
    return ConvertResult(source, output, stats['nodes'], stats['leaves'], stats['skipped_images'])


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog='km2md',
        description='把 kityminder / DesktopNaotu 的 .km 脑图转换为大纲式 Markdown，'
                    '输出 <源文件名>-yyyymmdd.km.md。',
        epilog='示例：\n  python km2md.py 计划.km\n'
               '  python km2md.py 脑图目录 -o 输出目录 --extract-images',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('inputs', nargs='+', metavar='路径',
                        help='.km / .mm 文件或目录（目录递归转换其中全部 .km 与 .mm）')
    parser.add_argument('-o', '--out-dir', metavar='目录',
                        help='输出目录（默认写到源文件同目录；目录输入时保留相对结构）')
    parser.add_argument('--extract-images', action='store_true',
                        help='把节点内嵌的 base64 图片导出到 <源文件名>.km.assets/ 并引用（默认跳过并统计）')
    args = parser.parse_args(argv)

    jobs = []
    seen = set()
    failures = 0
    for raw in args.inputs:
        path = Path(raw)
        if path.is_dir():
            for pattern in ('*.km', '*.mm'):
                for found in sorted(path.rglob(pattern)):
                    key = found.resolve()
                    if key not in seen:
                        seen.add(key)
                        jobs.append((found, found.relative_to(path).parent))
        elif path.is_file():
            key = path.resolve()
            if key not in seen:
                seen.add(key)
                jobs.append((path, Path('.')))
        else:
            print(f'[错误] 路径不存在: {raw}')
            failures += 1

    succeeded = 0
    for source, relative_parent in jobs:
        target_dir = (Path(args.out_dir) / relative_parent) if args.out_dir else None
        try:
            result = convert_file(source, out_dir=target_dir, extract_images=args.extract_images)
        except Exception as exc:  # 批量转换时单个文件失败不应中断其余文件
            print(f'[错误] {source.name}: {exc}')
            failures += 1
            continue
        succeeded += 1
        print(f'[OK] {source.name} -> {result.output.name}'
              f'（{result.nodes} 节点 / {result.leaves} 叶子）')
        if result.skipped_images:
            print(f'[警告] {source.name}: 跳过 {result.skipped_images} 张内嵌图片'
                  f'（可加 --extract-images 导出）')

    if succeeded + failures > 1:
        print(f'完成：{succeeded} 成功，{failures} 失败')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
