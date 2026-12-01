"""
Patches Open WebUI managed.py to replace hardcoded /tmp with a Windows-safe temp dir.
Usage: python patch_tmp.py <venv_path> <tmp_dir>
"""
import sys
import pathlib

venv  = pathlib.Path(sys.argv[1])
tmpdir = pathlib.Path(sys.argv[2])
tmpdir.mkdir(parents=True, exist_ok=True)

managed = venv / 'Lib' / 'site-packages' / 'open_webui' / 'utils' / 'machines' / 'managed.py'

if not managed.exists():
    print("managed.py not found - skipping patch")
    sys.exit(0)

c = managed.read_text(encoding='utf-8')
old = "mkdtemp(prefix='open-webui-', dir='/tmp')"
new = "mkdtemp(prefix='open-webui-', dir=r'{}')".format(str(tmpdir))

if str(tmpdir) in c:
    print("Already patched - OK")
    sys.exit(0)

if old not in c:
    print("Pattern not found - not needed in this version")
    sys.exit(0)

managed.write_text(c.replace(old, new), encoding='utf-8')
print("Patched OK ->", str(tmpdir))
