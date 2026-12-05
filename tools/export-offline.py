#!/usr/bin/env python3
"""Export an independent, single-file HTML deck, including the two local brand logos."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import base64
import json
import mimetypes
import re

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('output', nargs='?', default=None)
parser.add_argument('--demo', action='store_true', help='Export the six-slide seminar example')
parser.add_argument('--site-url', help='Public site root for relative QR links in offline HTML (defaults to the original workshop)')
args = parser.parse_args()
if args.site_url:
    site = urlsplit(args.site_url)
    if site.scheme not in ('http', 'https') or not site.netloc or site.username or site.password or site.query or site.fragment:
        parser.error('--site-url must be an HTTP(S) site root without credentials, query or fragment')
output = Path(args.output or root / ('seminar-offline.html' if args.demo else 'prezentare-offline.html')).expanduser().resolve()
assets = root / 'docs' / 'assets'
source = 'seminar-exemplu.md' if args.demo else 'slide-uri.md'
page = 'seminar-exemplu.html' if args.demo else 'index.html'
html = (root / 'docs' / 'prezentare' / page).read_text(encoding='utf-8')
brand = {}
for image in (assets / 'brand').iterdir():
    if image.is_file():
        mime = mimetypes.guess_type(image.name)[0] or 'application/octet-stream'
        brand[image.name] = 'data:' + mime + ';base64,' + base64.b64encode(image.read_bytes()).decode('ascii')

def inline_brand(text):
    return re.sub(r'(?:\.\./assets/)?brand/([\w.-]+)', lambda match: brand.get(match[1], match[0]), text)

def js_json(value):
    return json.dumps(value, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e')

html = inline_brand(html)
# Preserve the third-party MIT notice in standalone HTML, too.
qr_license = (assets / 'vendor' / 'LICENSE-qrcode.txt').read_text(encoding='utf-8')
html = html.replace('</head>', '<!-- QR Code Generator license:\n' + qr_license.replace('--', '- -') + '\n-->\n</head>', 1)
for css in ('base.css', 'deck.css'):
    html = html.replace(f'<link rel="stylesheet" href="../assets/{css}">', '<style>\n' + inline_brand((assets/css).read_text(encoding='utf-8')) + '\n</style>')
markdown = (root / 'docs' / 'prezentare' / source).read_text(encoding='utf-8')
for js in ('vendor/qrcode.js', 'qr.js'):
    marker = f'<script src="../assets/{js}"></script>'
    if marker not in html:
        raise ValueError(f'Missing script marker: {js}')
    html = html.replace(marker, '<script>\n' + (assets/js).read_text(encoding='utf-8').replace('</script', '<\\/script') + '\n</script>')
html = html.replace('<script src="../assets/site.js"></script>', '<script>window.CDA_OFFLINE=true;window.CDA_BRAND='+js_json(brand)+';window.CDA_OFFLINE_SITE='+js_json(args.site_url)+';window.CDA_EMBEDDED_MARKDOWN='+js_json(markdown)+';</script>\n<script>\n'+(assets/'site.js').read_text(encoding='utf-8')+'\n</script>')
html = html.replace('<script src="../assets/deck.js"></script>', '<script>\n'+(assets/'deck.js').read_text(encoding='utf-8')+'\n</script>')
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(html, encoding='utf-8')
print(output)
