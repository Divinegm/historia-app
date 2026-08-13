#!/usr/bin/env python3
"""
Build an offline ZIP package for Historia.
- Attempts to inline CDN CSS (Tailwind, FontAwesome, Google Fonts) when reachable.
- Produces `historia-offline.html` (self-contained when possible) and `historia-offline.zip`.
Run: python scripts/build_offline_package.py
"""
import os
import re
import sys
import base64
import shutil
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from html import escape
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = os.path.dirname(os.path.dirname(__file__))
INDEX_PATH = os.path.join(ROOT, 'index.html')
DOCS_DIR = os.path.join(ROOT, 'docs')
OUT_ZIP = os.path.join(ROOT, 'historia-offline.zip')
OUT_HTML = os.path.join(ROOT, 'historia-offline.html')

CDN_URLS = {
    'tailwind': 'https://cdn.jsdelivr.net/npm/tailwindcss@3.4.0/dist/tailwind.min.css',
    'fontawesome': 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css',
    'google_fonts': 'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,400&display=swap'
}

headers = {'User-Agent': 'Historia-offline-builder/1.0'}


def fetch_url(url):
    try:
        req = Request(url, headers=headers)
        with urlopen(req, timeout=15) as resp:
            return resp.read(), resp.getheader('Content-Type')
    except Exception as e:
        print(f"Warning: failed to fetch {url}: {e}")
        return None, None


def css_inline_fonts(css_text, base_url=None):
    # Find url(...) patterns and attempt to fetch and inline
    def repl(match):
        url = match.group(1).strip('"\'')
        if url.startswith('data:'):
            return f"url('{url}')"
        full_url = url
        if base_url and not re.match(r'^https?://', url):
            full_url = base_url.rstrip('/') + '/' + url.lstrip('/')
        data, ctype = fetch_url(full_url)
        if not data:
            print(f"Could not fetch resource: {full_url}")
            return f"url('{url}')"
        b64 = base64.b64encode(data).decode('ascii')
        mime = ctype.split(';')[0] if ctype else 'application/octet-stream'
        return f"url('data:{mime};base64,{b64}')"

    return re.sub(r"url\(([^)]+)\)", repl, css_text)


def inline_cdn_assets(html):
    # Inline Tailwind
    html_out = html
    for key, url in CDN_URLS.items():
        data, ctype = fetch_url(url)
        if not data:
            print(f"Skipping inlining for {key} ({url})")
            continue
        text = data.decode('utf-8', errors='ignore')
        if key == 'tailwind' or key == 'fontawesome':
            # attempt to inline font urls too
            text = css_inline_fonts(text, base_url=os.path.dirname(url))
            style_tag = f'<style>/* inlined {key} from {escape(url)} */\n{text}\n</style>'
            if key == 'tailwind':
                # replace <script src="https://cdn.tailwindcss.com"></script> if present
                html_out = re.sub(r'<script[^>]+cdn.tailwindcss.com[^>]*></script>', style_tag, html_out, flags=re.I)
            else:
                # replace fontawesome link rel
                html_out = re.sub(r'<link[^>]+font-awesome[^>]+>', style_tag, html_out, flags=re.I)
        elif key == 'google_fonts':
            # Google fonts css references font files; inline them
            text = css_inline_fonts(text, base_url=os.path.dirname(url))
            style_tag = f'<style>/* inlined google fonts from {escape(url)} */\n{text}\n</style>'
            html_out = re.sub(r"<link[^>]+fonts.googleapis.com[^>]+>", style_tag, html_out, flags=re.I)
    return html_out


def build_offline():
    if not os.path.exists(INDEX_PATH):
        print('index.html not found in workspace root')
        return 1

    with open(INDEX_PATH, 'r', encoding='utf-8') as f:
        html = f.read()

    print('Attempting to inline CDN assets. This may fail if offline...')
    offline_html = inline_cdn_assets(html)

    # Save the offline HTML
    with open(OUT_HTML, 'w', encoding='utf-8') as f:
        f.write(offline_html)
    print(f'Wrote {OUT_HTML}')

    # Create ZIP package
    with ZipFile(OUT_ZIP, 'w', ZIP_DEFLATED) as z:
        z.write(INDEX_PATH, arcname='index.html')
        z.write(OUT_HTML, arcname='historia-offline.html')
        # add docs folder
        if os.path.isdir(DOCS_DIR):
            for root, dirs, files in os.walk(DOCS_DIR):
                for fname in files:
                    full = os.path.join(root, fname)
                    rel = os.path.relpath(full, ROOT)
                    z.write(full, arcname=rel)
        # include README if present
        readme = os.path.join(ROOT, 'README.md')
        if os.path.exists(readme):
            z.write(readme, arcname='README.md')

    print(f'Created {OUT_ZIP}')
    return 0


if __name__ == '__main__':
    sys.exit(build_offline())
