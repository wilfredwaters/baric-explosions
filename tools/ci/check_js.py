"""Write each inline <script> of index.html to its own file, for `node --check`.

  python3 tools/ci/check_js.py OUT_DIR    (prints the files written)
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
html = (ROOT / 'index.html').read_text()
for n, body in enumerate(re.findall(r'<script>(.*?)</script>', html, re.S)):
    f = out / f'inline-{n}.js'
    f.write_text(body)
    print(f)
