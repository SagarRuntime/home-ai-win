"""
Run: python find_llama_check.py <venv_path>
Finds all files in Open WebUI that reference llama-server
"""
import sys
import pathlib

venv = pathlib.Path(sys.argv[1])
base = venv / 'Lib' / 'site-packages' / 'open_webui'

for f in base.rglob('*.py'):
    try:
        c = f.read_text(encoding='utf-8', errors='ignore')
        if 'llama-server' in c:
            for i, line in enumerate(c.splitlines(), 1):
                if 'llama-server' in line:
                    print(f"{f.relative_to(base)}:{i}: {line.strip()}")
    except Exception as e:
        pass
