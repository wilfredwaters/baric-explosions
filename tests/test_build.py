"""The build refuses bad rows: a flow to an unknown place, an event with no link.

  python3 tests/test_build.py
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(edit):
    # Copy the repo's tools and data, break one file, build.
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        shutil.copytree(ROOT / 'tools', t / 'tools')
        shutil.copytree(ROOT / 'data', t / 'data')
        shutil.copytree(ROOT / 'media', t / 'media')
        edit(t / 'data')
        return subprocess.run([sys.executable, str(t / 'tools' / 'build.py')], capture_output=True, text=True)


def add_line(name, line):
    def edit(d):
        with open(d / name, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    return edit


ok = run(lambda d: None)
assert ok.returncode == 0, ok.stderr
assert '24 dead at least' in ok.stdout, ok.stdout

bad = run(add_line('flows.csv', 'yemen,krusik>atlantis,reported,yemen,"nowhere"'))
assert bad.returncode != 0 and 'bad legs' in bad.stderr, bad.stderr

nolink = run(add_line('events.csv', 'zz,2026-12-31,,history,baric,,,T,X,a source without a link'))
assert nolink.returncode != 0 and 'without a link' in nolink.stderr, nolink.stderr

print('build tests pass')
