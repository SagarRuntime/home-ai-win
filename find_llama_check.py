"""
Run: python find_llama_check.py <venv_path>
Deep search for llama-server in open_webui - including __pycache__ pyc decompile
"""
import sys
import pathlib
import dis
import marshal
import struct

venv = pathlib.Path(sys.argv[1])
base = venv / 'Lib' / 'site-packages' / 'open_webui'

print(f"Searching in: {base}")
print()

# 1. Search all .py files recursively (all subdirs)
print("=== .py files ===")
found_py = False
for f in base.rglob('*.py'):
    try:
        c = f.read_bytes()
        if b'llama' in c.lower() or b'llama-server' in c.lower():
            found_py = True
            text = c.decode('utf-8', errors='ignore')
            for i, line in enumerate(text.splitlines(), 1):
                if 'llama' in line.lower():
                    print(f"  {f.relative_to(base)}:{i}: {line.strip()[:120]}")
    except Exception as e:
        pass

if not found_py:
    print("  Nothing found in .py files")

# 2. Search __pycache__ .pyc files (raw bytes)
print()
print("=== .pyc files (raw bytes search) ===")
found_pyc = False
for f in base.rglob('*.pyc'):
    try:
        c = f.read_bytes()
        if b'llama' in c:
            found_pyc = True
            # find approximate location
            idx = c.find(b'llama')
            snippet = c[max(0,idx-20):idx+60]
            print(f"  {f.relative_to(base)}: ...{snippet}...")
    except Exception:
        pass

if not found_pyc:
    print("  Nothing found in .pyc files")

# 3. Check __init__.py content directly
print()
print("=== __init__.py first 100 lines ===")
init = base / '__init__.py'
if init.exists():
    lines = init.read_text(encoding='utf-8', errors='ignore').splitlines()
    for i, line in enumerate(lines[:100], 1):
        print(f"  {i}: {line}")
