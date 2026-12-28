#!/usr/bin/env python3
"""Lightweight validation for a project's GitHub showcase Markdown/assets."""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

IMAGE_RE = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')
LINK_RE = re.compile(r'(?<!!)\[[^\]]+\]\(([^)]+)\)')
INLINE_CODE_RE = re.compile(r'`[^`]*`')
HTML_IMG_RE = re.compile(r'<img\b[^>]*>', re.I)
SRC_RE = re.compile(r'\bsrc=["\']([^"\']+)', re.I)
ALT_RE = re.compile(r'\balt=["\']([^"\']*)', re.I)


def strip_code(text: str) -> str:
    text = re.sub(r'```.*?```', '', text, flags=re.S)
    text = INLINE_CODE_RE.sub('', text)
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, help='Path to repository root')
    ap.add_argument('--max-image-mb', type=float, default=2.0)
    args = ap.parse_args()
    root = Path(args.repo).resolve()
    if not root.is_dir():
        print(f'ERROR: repository directory not found: {root}')
        return 2
    md_files = list(root.rglob('*.md')) + list(root.rglob('*.mdx'))
    md_files = [p for p in md_files if not any(x in {'.git', 'node_modules', '.venv', 'venv', 'dist', 'build'} for x in p.parts)]
    errors, warnings = [], []
    if not md_files:
        warnings.append('No Markdown files found.')
    for md in md_files:
        raw = md.read_text(encoding='utf-8', errors='replace')
        text = strip_code(raw)
        refs = []
        for alt, url in IMAGE_RE.findall(text):
            refs.append((url.strip().strip('<>'), alt, 'markdown'))
            if not alt.strip():
                warnings.append(f'{md.relative_to(root)}: image missing alt text: {url}')
        for tag in HTML_IMG_RE.findall(text):
            src = SRC_RE.search(tag)
            alt = ALT_RE.search(tag)
            if src:
                refs.append((src.group(1), alt.group(1) if alt else '', 'html'))
                if not alt or not alt.group(1).strip():
                    warnings.append(f'{md.relative_to(root)}: HTML image missing alt text: {src.group(1)}')
        for url, _alt, _kind in refs:
            if url.startswith(('http://', 'https://', 'data:', 'mailto:')) or url.startswith('#'):
                continue
            path_part = url.split('#', 1)[0].split('?', 1)[0]
            if not path_part:
                continue
            target = (md.parent / path_part).resolve()
            try:
                target.relative_to(root)
            except ValueError:
                errors.append(f'{md.relative_to(root)}: asset path escapes repository: {url}')
                continue
            if not target.exists():
                errors.append(f'{md.relative_to(root)}: missing image: {url}')
            elif target.is_file():
                size_mb = target.stat().st_size / (1024 * 1024)
                if size_mb > args.max_image_mb:
                    warnings.append(f'{md.relative_to(root)}: large image {url} ({size_mb:.2f} MB)')
        for url in LINK_RE.findall(text):
            url = url.strip().strip('<>')
            if url.startswith(('http://', 'https://', 'mailto:', '#')):
                continue
            path_part = url.split('#', 1)[0].split('?', 1)[0]
            if not path_part:
                continue
            target = (md.parent / path_part).resolve()
            try:
                target.relative_to(root)
            except ValueError:
                errors.append(f'{md.relative_to(root)}: link path escapes repository: {url}')
                continue
            if not target.exists():
                errors.append(f'{md.relative_to(root)}: broken local link: {url}')
    print(f'Checked {len(md_files)} Markdown files in {root}')
    for item in errors:
        print('FAIL:', item)
    for item in warnings:
        print('WARN:', item)
    print(f'Summary: {len(errors)} failure(s), {len(warnings)} warning(s)')
    return 1 if errors else 0

if __name__ == '__main__':
    sys.exit(main())
