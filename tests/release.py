"""Package tracked runtime files only. Run from a clean checkout or a reviewed index."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
files = subprocess.check_output(['git', 'ls-files', '--', 'SKILL.md', 'agents', 'assets',
                                 'references', 'scripts'], cwd=root, text=True).splitlines()
for full in (False, True):
    path = out/('vv-semicircle-travel-Lakesong.zip' if full else 'vv-semicircle-travel.zip')
    with ZipFile(path, 'x', compression=ZIP_DEFLATED) as archive:
        for name in files:
            if not full and 'lakesong' in name:
                continue
            data = (root/name).read_bytes()
            if not full and name == 'SKILL.md':
                data = re.sub(r'## 复用配乐.*?(?=## 制作)', '', data.decode(), flags=re.S).encode()
                assert b'lakesong' not in data.lower()
            archive.writestr('vv-semicircle-travel/'+name, data)
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        for name in archive.namelist():
            if name.endswith('.md'):
                for link in re.findall(r'\]\(([^)]+)\)', archive.read(name).decode()):
                    if '://' not in link:
                        import posixpath
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(name), link)) in archive.namelist(), link
        print(len(archive.namelist()), hashlib.sha256(path.read_bytes()).hexdigest(), path.name)
