"""
Patches Open WebUI on Windows:
1. managed.py  - replaces hardcoded /tmp with a Windows-safe temp dir
2. llama-server - creates a dummy llama-server.exe in the first path Open WebUI checks
   so the binary-not-found check passes, then Ollama handles all actual inference

Usage: python patch_tmp.py <venv_path> <tmp_dir>
"""
import sys
import re
import os
import pathlib
import shutil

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

# ---- Patch 2: create dummy llama-server.exe in all checked paths ----
# Open WebUI checks these paths (from the error message):
ollama_install = pathlib.Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs' / 'Ollama'
dummy_paths = [
    ollama_install / 'llama-server.exe',
    ollama_install / 'lib' / 'ollama' / 'llama-server.exe',
]

# Also find what paths Open WebUI checks by reading the source
machines_init = venv / 'Lib' / 'site-packages' / 'open_webui' / 'utils' / 'machines' / '__init__.py'
local_py      = venv / 'Lib' / 'site-packages' / 'open_webui' / 'utils' / 'machines' / 'local.py'

for src_file in [machines_init, local_py]:
    if src_file.exists():
        c = src_file.read_text(encoding='utf-8', errors='ignore')
        if 'llama-server' in c:
            print(f"[patch2] Found llama-server reference in {src_file.name}")
            # Try to neutralise the raise
            new_c = re.sub(
                r'raise\s+\w+\(.*llama-server binary not found.*\)',
                'print("[patch2] llama-server check skipped - using Ollama backend")',
                c
            )
            if new_c != c:
                src_file.write_text(new_c, encoding='utf-8')
                print(f"[patch2] Patched raise in {src_file.name} - OK")
            else:
                print(f"[patch2] Could not patch raise in {src_file.name} - will use dummy exe")

# Create a dummy llama-server.exe (a valid Windows batch renamed as .exe won't work,
# but a minimal PE stub will pass the os.path.exists() check)
# Simplest: copy python.exe as llama-server.exe - it exists, passes the check,
# and Open WebUI won't actually call it since Ollama handles inference
python_exe = venv / 'Scripts' / 'python.exe'
placed = False
for dest in dummy_paths:
    if not dest.exists():
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(python_exe), str(dest))
            print(f"[patch2] Placed dummy llama-server.exe at {dest}")
            placed = True
            break
        except Exception as e:
            print(f"[patch2] Could not place at {dest}: {e}")
    else:
        print(f"[patch2] llama-server.exe already exists at {dest} - OK")
        placed = True
        break

if not placed:
    print("[patch2] WARNING: Could not place dummy llama-server.exe - may still fail")

print("All patches done.")
