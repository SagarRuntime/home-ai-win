"""
Run: python find_llama_check.py <venv_path>
Searches ALL file types in Open WebUI for llama-server references
"""
import sys
import pathlib

venv = pathlib.Path(sys.argv[1])
base = venv / 'Lib' / 'site-packages' / 'open_webui'

print(f"Searching in: {base}")
print(f"Exists: {base.exists()}")
print()

# Search all file types
extensions = ['*.py', '*.pyc', '*.pyd', '*.json', '*.yaml', '*.yml', '*.txt', '*.cfg', '*.ini']
found_any = False

for ext in extensions:
    for f in base.rglob(ext):
        try:
            # Try text first
            c = f.read_text(encoding='utf-8', errors='ignore')
            if 'llama-server' in c or 'llama_server' in c:
                found_any = True
                for i, line in enumerate(c.splitlines(), 1):
                    if 'llama-server' in line or 'llama_server' in line:
                        print(f"{f.relative_to(base)}:{i}: {line.strip()[:120]}")
        except Exception:
            pass

# Also check one level up (site-packages root)
base2 = venv / 'Lib' / 'site-packages'
for f in base2.glob('*.py'):
    try:
        c = f.read_text(encoding='utf-8', errors='ignore')
        if 'llama-server' in c or 'llama_server' in c:
            found_any = True
            for i, line in enumerate(c.splitlines(), 1):
                if 'llama-server' in line or 'llama_server' in line:
                    print(f"[site-packages] {f.name}:{i}: {line.strip()[:120]}")
    except Exception:
        pass

if not found_any:
    print("Nothing found in .py/.json files.")
    print()
    print("Listing top-level open_webui contents:")
    for f in sorted(base.iterdir()):
        print(f"  {f.name}")
