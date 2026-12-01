"""
Run: python find_llama_check.py <venv_path>
Shows full content of utils/machines/ files
"""
import sys
import pathlib

venv = pathlib.Path(sys.argv[1])
machines = venv / 'Lib' / 'site-packages' / 'open_webui' / 'utils' / 'machines'

print(f"=== Files in utils/machines/ ===")
for f in sorted(machines.iterdir()):
    print(f"  {f.name} ({f.stat().st_size} bytes)")

print()
for fname in ['local.py', '__init__.py', 'managed.py']:
    f = machines / fname
    if f.exists():
        print(f"=== {fname} ===")
        lines = f.read_text(encoding='utf-8', errors='ignore').splitlines()
        for i, line in enumerate(lines, 1):
            print(f"  {i:4d}: {line}")
        print()
