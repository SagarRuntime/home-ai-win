"""
Patches Open WebUI on Windows:
1. managed.py  - replaces hardcoded /tmp with a Windows-safe temp dir
2. llama-server check - neutralises the RuntimeError so startup continues
   and uses Ollama backend instead

Usage: python patch_tmp.py <venv_path> <tmp_dir>
"""
import sys
import re
import pathlib

venv   = pathlib.Path(sys.argv[1])
tmpdir = pathlib.Path(sys.argv[2])
tmpdir.mkdir(parents=True, exist_ok=True)

# ---- Patch 1: managed.py /tmp ----
managed = venv / 'Lib' / 'site-packages' / 'open_webui' / 'utils' / 'machines' / 'managed.py'
if managed.exists():
    c   = managed.read_text(encoding='utf-8')
    old = "mkdtemp(prefix='open-webui-', dir='/tmp')"
    new = "mkdtemp(prefix='open-webui-', dir=r'{}')".format(str(tmpdir))
    if str(tmpdir) in c:
        print("[patch1] managed.py already patched - OK")
    elif old in c:
        managed.write_text(c.replace(old, new), encoding='utf-8')
        print("[patch1] managed.py patched OK ->", str(tmpdir))
    else:
        print("[patch1] managed.py pattern not found - not needed in this version")
else:
    print("[patch1] managed.py not found - skipping")

# ---- Patch 2: llama-server binary check ----
ollama_dir = venv / 'Lib' / 'site-packages' / 'open_webui'
search     = 'llama-server binary not found'
patched2   = False

for pyfile in ollama_dir.rglob('*.py'):
    try:
        c = pyfile.read_text(encoding='utf-8')
    except Exception:
        continue
    if search not in c:
        continue
    print(f"[patch2] Found llama-server check in: {pyfile.name}")
    if 'skipped - using Ollama backend' in c:
        print(f"[patch2] Already patched - OK")
        patched2 = True
        break
    new_c = re.sub(
        r'raise\s+\w+\(.*llama-server binary not found.*\)',
        'print("[patch2] llama-server check skipped - using Ollama backend")',
        c
    )
    if new_c != c:
        pyfile.write_text(new_c, encoding='utf-8')
        print(f"[patch2] Patched {pyfile.name} - OK")
        patched2 = True
        break

if not patched2:
    print("[patch2] llama-server check not found - not needed in this version")

print("All patches done.")
